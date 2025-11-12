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
"""
from __future__ import annotations

import json
import hashlib
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

try:
    from flask import Flask, request, jsonify, send_file
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    Flask = None
    jsonify = None
    send_file = None
    CORS = None

from .signing import SigningSystem, TrustStore, Signature
from .semver import parse_version
from .resolution import Package, Dependency


if FLASK_AVAILABLE:
    app = Flask(__name__)
    CORS(app)
    
    # Registry storage
    REGISTRY_DIR = Path("registry")
    REGISTRY_DIR.mkdir(exist_ok=True)
    
    PACKAGES_DIR = REGISTRY_DIR / "packages"
    PACKAGES_DIR.mkdir(exist_ok=True)
    
    INDEX_FILE = REGISTRY_DIR / "index.json"
    
    # Initialize signing system and trust store
    signing_system = SigningSystem()
    trust_store = TrustStore()
    
    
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
        }
    
    
    def save_index(index: Dict[str, Any]) -> None:
        """Save registry index."""
        index["last_updated"] = datetime.utcnow().isoformat() + "Z"
        with open(INDEX_FILE, "w") as f:
            json.dump(index, f, indent=2)
    
    
    def calculate_package_hash(package_path: Path) -> str:
        """Calculate SHA256 hash of package."""
        sha256 = hashlib.sha256()
        
        for file_path in sorted(package_path.rglob("*")):
            if file_path.is_file():
                with open(file_path, "rb") as f:
                    sha256.update(f.read())
        
        return sha256.hexdigest()
    
    
    @app.route("/api/health", methods=["GET"])
    def health():
        """Health check endpoint."""
        return jsonify({"status": "ok", "version": "2.0.0"})
    
    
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
        """Download package."""
        package_dir = PACKAGES_DIR / name / version
        package_file = package_dir / f"{name}-{version}.zhar"
        
        if not package_file.exists():
            return jsonify({"success": False, "error": "Package file not found"}), 404
        
        return send_file(str(package_file), as_attachment=True)
    
    
    @app.route("/api/publish", methods=["POST"])
    def publish_package():
        """Publish package to registry with signing."""
        data = request.json
        name = data.get("name")
        version = data.get("version")
        code = data.get("code")
        signature_data = data.get("signature")
        
        if not name or not version or not code:
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        # Validate version
        try:
            parse_version(version)
        except ValueError as e:
            return jsonify({"success": False, "error": f"Invalid version: {e}"}), 400
        
        # Save package
        package_dir = PACKAGES_DIR / name / version
        package_dir.mkdir(parents=True, exist_ok=True)
        
        package_file = package_dir / f"{name}-{version}.zhar"
        with open(package_file, "w") as f:
            f.write(code)
        
        # Calculate hash
        package_hash = calculate_package_hash(package_dir)
        
        # Verify signature if provided
        if signature_data:
            signature = Signature.from_dict(signature_data)
            
            # Check if public key is trusted
            if not trust_store.is_trusted(signature.public_key):
                return jsonify({"success": False, "error": "Public key not trusted"}), 403
            
            # Verify signature
            if not signing_system.verify_package(package_dir, signature):
                return jsonify({"success": False, "error": "Signature verification failed"}), 403
        
        # Update index
        index = load_index()
        if name not in index["packages"]:
            index["packages"][name] = {
                "name": name,
                "official": False,
                "latest_version": version,
                "versions": {},
            }
        
        index["packages"][name]["versions"][version] = {
            "version": version,
            "description": data.get("description", ""),
            "authors": data.get("authors", []),
            "license": data.get("license", "MIT"),
            "repository": data.get("repository", ""),
            "source": "registry",
            "path": str(package_file.relative_to(REGISTRY_DIR)),
            "dependencies": data.get("dependencies", {}),
            "published": datetime.utcnow().isoformat() + "Z",
            "hash": package_hash,
            "signature": signature_data,
        }
        
        # Update latest version
        current_latest = parse_version(index["packages"][name]["latest_version"])
        new_version = parse_version(version)
        if new_version > current_latest:
            index["packages"][name]["latest_version"] = version
        
        save_index(index)
        
        return jsonify({"success": True, "message": "Package published", "hash": package_hash})
    
    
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
    def add_trusted_key():
        """Add trusted key."""
        data = request.json
        key_id = data.get("key_id")
        public_key = data.get("public_key")
        source = data.get("source", "manual")
        
        if not key_id or not public_key:
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        trust_store.add_trusted_key(key_id, public_key, source)
        return jsonify({"success": True, "message": "Key added to trust store"})
    
    
    @app.route("/api/trust/keys/<key_id>", methods=["DELETE"])
    def remove_trusted_key(key_id: str):
        """Remove trusted key."""
        trust_store.remove_trusted_key(key_id)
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

