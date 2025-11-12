#!/usr/bin/env python3
"""
Vendor cache system for ZPM packages.

Supports:
- Vendor cache management
- Package verification (hashes + signatures)
- Vendor cache metadata
- Package downloading and caching
"""
from __future__ import annotations

import json
import hashlib
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field, asdict
from datetime import datetime

from .semver import Semver, parse_version
from .signing import SigningSystem, TrustStore, Signature
from .resolution import Package, ResolutionResult
from .lockfile import LockFile, LockedPackage


@dataclass
class VendorMetadata:
    """Vendor cache metadata."""
    packages: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    hashes: Dict[str, str] = field(default_factory=dict)
    signatures: Dict[str, Signature] = field(default_factory=dict)
    generated_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "packages": self.packages,
            "hashes": self.hashes,
            "signatures": {
                name: sig.to_dict() if isinstance(sig, Signature) else sig
                for name, sig in self.signatures.items()
            },
            "generated_at": self.generated_at,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> VendorMetadata:
        """Create from dictionary."""
        signatures = {}
        for name, sig_data in data.get("signatures", {}).items():
            if isinstance(sig_data, dict):
                signatures[name] = Signature.from_dict(sig_data)
            else:
                signatures[name] = sig_data
        
        return cls(
            packages=data.get("packages", {}),
            hashes=data.get("hashes", {}),
            signatures=signatures,
            generated_at=data.get("generated_at"),
        )


class VendorCache:
    """Vendor cache system for ZPM packages."""
    
    def __init__(self, vendor_path: Optional[Path] = None, signing_system: Optional[SigningSystem] = None, trust_store: Optional[TrustStore] = None):
        """Initialize vendor cache."""
        self.vendor_path = vendor_path or Path.cwd() / ".zpm" / "vendor"
        self.vendor_path.mkdir(parents=True, exist_ok=True)
        
        self.metadata_path = self.vendor_path / "metadata.json"
        self.hashes_path = self.vendor_path / "hashes.sha256"
        self.signatures_path = self.vendor_path / "signatures.sig"
        
        self.signing_system = signing_system or SigningSystem()
        self.trust_store = trust_store or TrustStore()
        
        self.metadata = VendorMetadata()
        self.load_metadata()
    
    def load_metadata(self) -> None:
        """Load vendor cache metadata."""
        if self.metadata_path.exists():
            with open(self.metadata_path, "r") as f:
                data = json.load(f)
                self.metadata = VendorMetadata.from_dict(data)
        else:
            self.metadata = VendorMetadata()
    
    def save_metadata(self) -> None:
        """Save vendor cache metadata."""
        self.metadata.generated_at = datetime.utcnow().isoformat() + "Z"
        
        with open(self.metadata_path, "w") as f:
            json.dump(self.metadata.to_dict(), f, indent=2)
        
        # Save hashes
        with open(self.hashes_path, "w") as f:
            json.dump(self.metadata.hashes, f, indent=2)
        
        # Save signatures
        signatures_dict = {
            name: sig.to_dict() if isinstance(sig, Signature) else sig
            for name, sig in self.metadata.signatures.items()
        }
        with open(self.signatures_path, "w") as f:
            json.dump(signatures_dict, f, indent=2)
    
    def vendor_package(self, package: Package, source_path: Optional[Path] = None) -> bool:
        """Vendor package into cache."""
        # Create package directory
        package_dir = self.vendor_path / f"{package.name}-{package.version}"
        package_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy package files
        if source_path is not None:
            if source_path.is_dir():
                shutil.copytree(source_path, package_dir, dirs_exist_ok=True)
            else:
                shutil.copy2(source_path, package_dir)
        elif package.path is not None:
            source_path = Path(package.path)
            if source_path.exists():
                if source_path.is_dir():
                    shutil.copytree(source_path, package_dir, dirs_exist_ok=True)
                else:
                    shutil.copy2(source_path, package_dir)
        
        # Calculate hash
        package_hash = self._calculate_package_hash(package_dir)
        self.metadata.hashes[package.name] = package_hash
        
        # Generate signature
        try:
            signature = self.signing_system.sign_package(package_dir)
            self.metadata.signatures[package.name] = signature
        except Exception as e:
            # If signing fails, still vendor package (optional)
            print(f"Warning: Failed to sign package {package.name}: {e}")
        
        # Store package metadata
        self.metadata.packages[package.name] = {
            "name": package.name,
            "version": str(package.version),
            "source": package.source,
            "path": str(package_dir.relative_to(self.vendor_path)),
            "hash": package_hash,
        }
        
        # Save metadata
        self.save_metadata()
        
        return True
    
    def vendor_from_lockfile(self, lock_file: LockFile, root_path: Optional[Path] = None) -> bool:
        """Vendor packages from lock file."""
        if root_path is None:
            root_path = Path.cwd()
        
        for name, locked_pkg in lock_file.packages.items():
            # Create package object
            package = Package(
                name=locked_pkg.name,
                version=parse_version(locked_pkg.version),
                source=locked_pkg.source,
                path=locked_pkg.path,
                hash=locked_pkg.hash,
                signature=locked_pkg.signature,
            )
            
            # Determine source path
            source_path = None
            if locked_pkg.path is not None:
                source_path = root_path / locked_pkg.path
                if not source_path.exists():
                    print(f"Warning: Source path not found: {source_path}")
                    continue
            
            # Vendor package
            self.vendor_package(package, source_path)
        
        return True
    
    def verify_package(self, package_name: str) -> bool:
        """Verify package in vendor cache."""
        if package_name not in self.metadata.packages:
            return False
        
        package_info = self.metadata.packages[package_name]
        package_dir = self.vendor_path / package_info["path"]
        
        if not package_dir.exists():
            return False
        
        # Verify hash
        package_hash = self._calculate_package_hash(package_dir)
        if package_hash != package_info.get("hash"):
            print(f"Warning: Hash mismatch for package {package_name}")
            return False
        
        # Verify signature
        if package_name in self.metadata.signatures:
            signature = self.metadata.signatures[package_name]
            if isinstance(signature, dict):
                signature = Signature.from_dict(signature)
            
            # Check if public key is trusted
            if not self.trust_store.is_trusted(signature.public_key):
                print(f"Warning: Public key not trusted for package {package_name}")
                # Still verify signature (optional)
            
            # Verify signature
            if not self.signing_system.verify_package(package_dir, signature):
                print(f"Warning: Signature verification failed for package {package_name}")
                return False
        
        return True
    
    def verify_all_packages(self) -> bool:
        """Verify all packages in vendor cache."""
        all_verified = True
        
        for package_name in self.metadata.packages.keys():
            if not self.verify_package(package_name):
                all_verified = False
        
        return all_verified
    
    def get_package_path(self, package_name: str) -> Optional[Path]:
        """Get package path in vendor cache."""
        if package_name not in self.metadata.packages:
            return None
        
        package_info = self.metadata.packages[package_name]
        package_dir = self.vendor_path / package_info["path"]
        
        if package_dir.exists():
            return package_dir
        
        return None
    
    def _calculate_package_hash(self, package_path: Path) -> str:
        """Calculate SHA256 hash of package."""
        sha256 = hashlib.sha256()
        
        # Hash all files in package (sorted)
        for file_path in sorted(package_path.rglob("*")):
            if file_path.is_file():
                with open(file_path, "rb") as f:
                    sha256.update(f.read())
        
        return sha256.hexdigest()
    
    def clear_cache(self) -> None:
        """Clear vendor cache."""
        # Remove all packages
        for package_dir in self.vendor_path.iterdir():
            if package_dir.is_dir() and package_dir.name != ".zpm":
                shutil.rmtree(package_dir)
        
        # Clear metadata
        self.metadata = VendorMetadata()
        self.save_metadata()

