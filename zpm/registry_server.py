#!/usr/bin/env python3
"""
ZPM Registry Server with signing and verification support.

Provides:
- Package publishing with signing
- Package download with verification
- Package search
- Package metadata
- Signature verification
- Trust store management
- Protocol version negotiation
- Compatibility information
"""
from __future__ import annotations

import json
import hashlib
import shutil
import tarfile
import tempfile
import io
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from functools import wraps

try:
    from flask import Flask, request, jsonify, send_file, Response, make_response
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    Flask = None
    jsonify = None
    send_file = None
    CORS = None
    Response = None
    make_response = None

from .signing import SigningSystem, TrustStore, Signature
from .semver import parse_version
from .resolution import Package, Dependency
from .semver_validation import SemverValidator, validate_version
from .registry_auth import AuthManager, require_auth, AuthError
from .registry_audit import AuditLogger, AuditEventType, AuditLogLevel


# Protocol and server version
ZPM_PROTOCOL_VERSION = "1"
ZPM_SERVER_VERSION = "2.1.0"
MIN_CLIENT_VERSION = "1.0.0"
RECOMMENDED_CLIENT_VERSION = "2.0.0"


if FLASK_AVAILABLE:
    app = Flask(__name__)
    CORS(app)
    
    # Registry storage
    REGISTRY_DIR = Path("registry")
    REGISTRY_DIR.mkdir(exist_ok=True)
    
    PACKAGES_DIR = REGISTRY_DIR / "packages"
    PACKAGES_DIR.mkdir(exist_ok=True)
    
    INDEX_FILE = REGISTRY_DIR / "index.json"
    COMPATIBILITY_FILE = REGISTRY_DIR / "compatibility.json"
    
    # Initialize signing system and trust store
    signing_system = SigningSystem()
    trust_store = TrustStore()
    semver_validator = SemverValidator()
    
    # Initialize auth and audit
    auth_manager = AuthManager(auth_dir=REGISTRY_DIR / "auth")
    audit_logger = AuditLogger(audit_dir=REGISTRY_DIR / "audit")
    
    # Store in app context
    app.auth_manager = auth_manager
    app.audit_logger = audit_logger
    
    
    def add_protocol_headers(response):
        """Add ZPM protocol headers to response."""
        response.headers["X-ZPM-Protocol-Version"] = ZPM_PROTOCOL_VERSION
        response.headers["X-ZPM-Server-Version"] = ZPM_SERVER_VERSION
        return response
    
    
    @app.after_request
    def after_request(response):
        """Add protocol headers to all responses."""
        return add_protocol_headers(response)
    
    
    def load_index() -> Dict[str, Any]:
        """Load registry index."""
        if INDEX_FILE.exists():
            with open(INDEX_FILE, "r") as f:
                return json.load(f)
        return {
            "registry_version": "1.0.0",
            "registry_name": "zpm-registry",
            "description": "Official ZPM Registry for ЖАР packages",
            "last_updated": datetime.utcnow().isoformat() + "Z",
            "packages": {},
            "statistics": {
                "total_packages": 0,
                "total_downloads": 0,
            },
        }
    
    
    def save_index(index: Dict[str, Any]) -> None:
        """Save registry index."""
        index["last_updated"] = datetime.utcnow().isoformat() + "Z"
        index["statistics"]["total_packages"] = len(index.get("packages", {}))
        with open(INDEX_FILE, "w") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
    
    
    def calculate_package_hash(package_path: Path) -> str:
        """Calculate SHA256 hash of package."""
        sha256 = hashlib.sha256()
        
        for file_path in sorted(package_path.rglob("*")):
            if file_path.is_file():
                with open(file_path, "rb") as f:
                    sha256.update(f.read())
        
        return sha256.hexdigest()
    
    
    def create_package_tarball(package_dir: Path) -> bytes:
        """Create tarball from package directory."""
        buffer = io.BytesIO()
        
        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            for file_path in package_dir.rglob("*"):
                if file_path.is_file():
                    arcname = file_path.relative_to(package_dir.parent)
                    tar.add(file_path, arcname=str(arcname))
        
        buffer.seek(0)
        return buffer.getvalue()
    
    
    @app.route("/api/health", methods=["GET"])
    def health():
        """Health check endpoint."""
        index = load_index()
        return jsonify({
            "status": "ok",
            "version": ZPM_SERVER_VERSION,
            "protocol_version": ZPM_PROTOCOL_VERSION,
            "packages_count": len(index.get("packages", {})),
            "auth_enabled": True,
            "audit_enabled": True,
        })
    
    @app.route("/api/auth/login", methods=["POST"])
    def login():
        """Login endpoint - returns JWT token."""
        data = request.json
        username = data.get("username")
        password = data.get("password")
        
        if not username or not password:
            return jsonify({"success": False, "error": "Missing username or password"}), 400
        
        user = auth_manager.authenticate_password(username, password)
        if not user:
            audit_logger.log_unauthorized_access(
                resource="login",
                ip_address=request.remote_addr,
            )
            return jsonify({"success": False, "error": "Invalid credentials"}), 401
        
        token = auth_manager.generate_jwt_token(user)
        audit_logger.log_user_login(username, method="password")
        
        return jsonify({
            "success": True,
            "token": token,
            "user": {
                "username": user.username,
                "email": user.email,
                "permissions": user.permissions,
            },
        })
    
    @app.route("/api/auth/register", methods=["POST"])
    def register():
        """Register new user."""
        data = request.json
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")
        public_key = data.get("public_key")
        
        if not username or not email or not password:
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        try:
            user = auth_manager.create_user(
                username=username,
                email=email,
                password=password,
                public_key=public_key,
            )
            audit_logger.log(
                event_type=AuditEventType.USER_CREATED,
                level=AuditLogLevel.INFO,
                message=f"User {username} created",
                user=username,
            )
            return jsonify({
                "success": True,
                "message": "User created",
                "api_key": user.api_key,
            })
        except AuthError as e:
            return jsonify({"success": False, "error": str(e)}), 400
    
    
    @app.route("/api/compatibility", methods=["GET"])
    def compatibility():
        """Compatibility information endpoint."""
        # Load or create compatibility info
        if COMPATIBILITY_FILE.exists():
            with open(COMPATIBILITY_FILE, "r") as f:
                compat = json.load(f)
        else:
            compat = {
                "protocol_version": ZPM_PROTOCOL_VERSION,
                "min_client_version": MIN_CLIENT_VERSION,
                "recommended_client_version": RECOMMENDED_CLIENT_VERSION,
                "features": [
                    "package_signing",
                    "hash_verification",
                    "version_ranges",
                    "tarball_download",
                    "search",
                    "trust_store",
                ],
                "deprecated_features": [],
                "api_endpoints": [
                    "/api/health",
                    "/api/compatibility",
                    "/api/packages",
                    "/api/packages/<name>",
                    "/api/packages/<name>/versions",
                    "/api/packages/<name>/<version>",
                    "/api/packages/<name>/<version>/download",
                    "/api/publish",
                    "/api/search",
                    "/api/trust/keys",
                ],
            }
            
            # Save for future use
            with open(COMPATIBILITY_FILE, "w") as f:
                json.dump(compat, f, indent=2)
        
        return jsonify(compat)
    
    
    @app.route("/api/packages", methods=["GET"])
    def list_packages():
        """List all packages."""
        index = load_index()
        packages = list(index.get("packages", {}).keys())
        return jsonify({"success": True, "packages": packages})
    
    
    @app.route("/api/packages/<name>", methods=["GET"])
    def get_package(name: str):
        """Get package metadata."""
        index = load_index()
        packages = index.get("packages", {})
        
        if name not in packages:
            return jsonify({"success": False, "error": "Package not found"}), 404
        
        return jsonify({"success": True, "package": packages[name]})
    
    
    @app.route("/api/packages/<name>/versions", methods=["GET"])
    def list_versions(name: str):
        """List package versions."""
        index = load_index()
        packages = index.get("packages", {})
        
        if name not in packages:
            return jsonify({"success": False, "error": "Package not found"}), 404
        
        versions = list(packages[name].get("versions", {}).keys())
        return jsonify({"success": True, "versions": versions})
    
    
    @app.route("/api/packages/<name>/<version>", methods=["GET"])
    def get_version(name: str, version: str):
        """Get specific package version."""
        index = load_index()
        packages = index.get("packages", {})
        
        if name not in packages:
            return jsonify({"success": False, "error": "Package not found"}), 404
        
        versions = packages[name].get("versions", {})
        if version not in versions:
            return jsonify({"success": False, "error": "Version not found"}), 404
        
        return jsonify({"success": True, "version": versions[version]})
    
    
    @app.route("/api/packages/<name>/<version>/download", methods=["GET"])
    def download_package(name: str, version: str):
        """Download package as tarball."""
        package_dir = PACKAGES_DIR / name / version
        
        if not package_dir.exists():
            return jsonify({"success": False, "error": "Package not found"}), 404
        
        # Check for tarball format preference
        accept = request.headers.get("Accept", "")
        prefer_tarball = "application/gzip" in accept or "application/x-tar" in accept
        
        # Update download count
        index = load_index()
        if name in index.get("packages", {}):
            if "downloads" not in index["packages"][name]:
                index["packages"][name]["downloads"] = 0
            index["packages"][name]["downloads"] += 1
            index["statistics"]["total_downloads"] = index["statistics"].get("total_downloads", 0) + 1
            save_index(index)
        
        # Log download (optional auth - get user from header if available)
        user = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header:
            if auth_header.startswith("Bearer "):
                try:
                    user_obj = auth_manager.verify_jwt_token(auth_header[7:])
                    if user_obj:
                        user = user_obj.username
                except:
                    pass
            elif auth_header.startswith("ApiKey "):
                user_obj = auth_manager.authenticate_api_key(auth_header[7:])
                if user_obj:
                    user = user_obj.username
        
        audit_logger.log_package_downloaded(
            package_name=name,
            package_version=version,
            user=user,
        )
        
        if prefer_tarball:
            # Return as tarball
            tarball_data = create_package_tarball(package_dir)
            response = make_response(tarball_data)
            response.headers["Content-Type"] = "application/gzip"
            response.headers["Content-Disposition"] = f"attachment; filename={name}-{version}.tar.gz"
            return response
        else:
            # Return single file (legacy support)
            package_file = package_dir / f"{name}-{version}.zhar"
            if package_file.exists():
                return send_file(str(package_file), as_attachment=True)
            
            # Try to find any .zhar file
            zhar_files = list(package_dir.glob("*.zhar"))
            if zhar_files:
                return send_file(str(zhar_files[0]), as_attachment=True)
            
            # Fallback to tarball
            tarball_data = create_package_tarball(package_dir)
            response = make_response(tarball_data)
            response.headers["Content-Type"] = "application/gzip"
            response.headers["Content-Disposition"] = f"attachment; filename={name}-{version}.tar.gz"
            return response
    
    
    @app.route("/api/publish", methods=["POST"])
    @require_auth(permission="publish")
    def publish_package(user):
        """Publish package to registry with signing and validation."""
        data = request.json
        name = data.get("name")
        version = data.get("version")
        code = data.get("code")
        files = data.get("files")  # Multiple files support
        signature_data = data.get("signature")
        
        if not name or not version:
            return jsonify({"success": False, "error": "Missing required fields: name, version"}), 400
        
        if not code and not files:
            return jsonify({"success": False, "error": "Missing code or files"}), 400
        
        # Validate package name
        if not name.replace("-", "").replace("_", "").isalnum():
            return jsonify({
                "success": False,
                "error": "Invalid package name. Use only alphanumeric, hyphens, underscores."
            }), 400
        
        # Validate version with full semver validation
        validation_result = validate_version(version)
        if not validation_result.is_valid:
            return jsonify({
                "success": False,
                "error": f"Invalid version: {'; '.join(validation_result.errors)}"
            }), 400
        
        # Check if version already exists
        index = load_index()
        if name in index.get("packages", {}):
            existing_versions = index["packages"][name].get("versions", {})
            if version in existing_versions:
                return jsonify({
                    "success": False,
                    "error": f"Version {version} already exists for package {name}"
                }), 409
            
            # Validate version bump
            latest = index["packages"][name].get("latest_version")
            if latest:
                try:
                    latest_ver = parse_version(latest)
                    new_ver = parse_version(version)
                    if new_ver <= latest_ver and not new_ver.prerelease:
                        # Allow prerelease versions to be lower
                        pass  # Warning only, not error
                except ValueError:
                    pass
        
        # Save package
        package_dir = PACKAGES_DIR / name / version
        package_dir.mkdir(parents=True, exist_ok=True)
        
        if files:
            # Multiple files
            for file_info in files:
                file_path = package_dir / file_info["path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(file_info["content"])
        else:
            # Single code file
            package_file = package_dir / f"{name}.zhar"
            with open(package_file, "w", encoding="utf-8") as f:
                f.write(code)
        
        # Calculate hash
        package_hash = calculate_package_hash(package_dir)
        
        # Verify signature if provided
        signature_verified = False
        if signature_data:
            try:
                signature = Signature.from_dict(signature_data)
                
                # Check if public key is trusted
                key_trusted = trust_store.is_trusted(signature.public_key)
                
                # Verify signature
                signature_valid = signing_system.verify_package(package_dir, signature)
                
                if not signature_valid:
                    # Clean up and reject
                    shutil.rmtree(package_dir, ignore_errors=True)
                    audit_logger.log_signature_failed(
                        package_name=name,
                        package_version=version,
                        reason="Signature verification failed",
                        user=user.username,
                    )
                    return jsonify({
                        "success": False,
                        "error": "Signature verification failed"
                    }), 403
                
                signature_verified = True
                
                if not key_trusted:
                    # Signature valid but key not in trust store - warn but allow
                    audit_logger.log_untrusted_key(
                        package_name=name,
                        package_version=version,
                        public_key=signature.public_key,
                        user=user.username,
                    )
                else:
                    audit_logger.log_signature_verified(
                        package_name=name,
                        package_version=version,
                        public_key=signature.public_key,
                        user=user.username,
                    )
                    
            except Exception as e:
                shutil.rmtree(package_dir, ignore_errors=True)
                return jsonify({
                    "success": False,
                    "error": f"Signature processing error: {str(e)}"
                }), 400
        
        # Update index
        if name not in index["packages"]:
            index["packages"][name] = {
                "name": name,
                "official": False,
                "latest_version": version,
                "versions": {},
                "downloads": 0,
                "created_at": datetime.utcnow().isoformat() + "Z",
            }
        
        index["packages"][name]["versions"][version] = {
            "version": version,
            "description": data.get("description", ""),
            "authors": data.get("authors", []),
            "license": data.get("license", "MIT"),
            "repository": data.get("repository", ""),
            "homepage": data.get("homepage", ""),
            "keywords": data.get("keywords", []),
            "source": "registry",
            "path": str(package_dir.relative_to(REGISTRY_DIR)),
            "dependencies": data.get("dependencies", {}),
            "dev_dependencies": data.get("dev_dependencies", {}),
            "published": datetime.utcnow().isoformat() + "Z",
            "hash": package_hash,
            "signature": signature_data,
            "signature_verified": signature_verified,
            "zhar_version": data.get("zhar_version", ">=3.0.0"),
        }
        
        # Update latest version (only for non-prerelease)
        try:
            new_ver = parse_version(version)
            if not new_ver.prerelease:
                current_latest = parse_version(index["packages"][name]["latest_version"])
                if new_ver > current_latest:
                    index["packages"][name]["latest_version"] = version
        except ValueError:
            pass
        
        save_index(index)
        
        # Log package publication
        audit_logger.log_package_published(
            package_name=name,
            package_version=version,
            user=user.username,
            signature_verified=signature_verified,
            metadata={"hash": package_hash},
        )
        
        # Return success with warnings if any
        response_data = {
            "success": True,
            "message": "Package published successfully",
            "hash": package_hash,
            "signature_verified": signature_verified,
        }
        
        if validation_result.warnings:
            response_data["warnings"] = validation_result.warnings
        
        return jsonify(response_data)
    
    
    @app.route("/api/search", methods=["GET"])
    def search_packages():
        """Search packages."""
        query = request.args.get("q", "")
        
        if not query:
            return jsonify({"success": False, "error": "No query provided"}), 400
        
        index = load_index()
        packages = index.get("packages", {})
        
        # Simple search (case-insensitive)
        results = [
            {
                "name": name,
                "description": pkg.get("versions", {}).get(pkg.get("latest_version", ""), {}).get("description", ""),
                "latest_version": pkg.get("latest_version", ""),
            }
            for name, pkg in packages.items()
            if query.lower() in name.lower()
        ]
        
        return jsonify({"success": True, "results": results})
    
    
    @app.route("/api/trust/keys", methods=["GET"])
    def list_trusted_keys():
        """List trusted keys."""
        keys = trust_store.get_trusted_keys()
        return jsonify({"success": True, "keys": keys})
    
    
    @app.route("/api/trust/keys", methods=["POST"])
    @require_auth(permission="admin")
    def add_trusted_key(user):
        """Add trusted key."""
        data = request.json
        key_id = data.get("key_id")
        public_key = data.get("public_key")
        source = data.get("source", "manual")
        
        if not key_id or not public_key:
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        trust_store.add_trusted_key(key_id, public_key, source)
        audit_logger.log(
            event_type=AuditEventType.TRUST_KEY_ADDED,
            level=AuditLogLevel.INFO,
            message=f"Trust key {key_id} added by {user.username}",
            user=user.username,
            metadata={"key_id": key_id, "source": source},
        )
        return jsonify({"success": True, "message": "Key added to trust store"})
    
    
    @app.route("/api/trust/keys/<key_id>", methods=["DELETE"])
    @require_auth(permission="admin")
    def remove_trusted_key(key_id: str, user):
        """Remove trusted key."""
        trust_store.remove_trusted_key(key_id)
        audit_logger.log(
            event_type=AuditEventType.TRUST_KEY_REMOVED,
            level=AuditLogLevel.INFO,
            message=f"Trust key {key_id} removed by {user.username}",
            user=user.username,
            metadata={"key_id": key_id},
        )
        return jsonify({"success": True, "message": "Key removed from trust store"})
    
    
    def run_server(host: str = "0.0.0.0", port: int = 8081, debug: bool = False):
        """Run registry server."""
        app.run(host=host, port=port, debug=debug)
    
    
    if __name__ == "__main__":
        run_server(debug=True)
else:
    # Fallback if Flask is not available
    def run_server(*args, **kwargs):
        """Fallback server runner."""
        print("Error: Flask is required for registry server. Install with: pip install flask flask-cors")
        sys.exit(1)

