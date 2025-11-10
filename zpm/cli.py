#!/usr/bin/env python3
"""
ZPM (ЖАР Package Manager) CLI v1.

Commands:
- init: Initialize new package
- add: Add dependency
- update: Update dependencies
- lock: Generate lock file
- vendor: Vendor dependencies
"""
from __future__ import annotations

import argparse
import json
import hashlib
import base64
import os
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, List
try:
    import tomli as tomllib
    import tomli_w
except ImportError:
    # Fallback for Python < 3.11
    try:
        import tomli as tomllib
        import tomli_w
    except ImportError:
        print("Error: tomli and tomli-w are required. Install with: pip install tomli tomli-w")
        sys.exit(1)


class ZPM:
    """ZPM (ЖАР Package Manager) v1."""
    
    def __init__(self, root: Optional[Path] = None):
        """Initialize ZPM."""
        self.root = root or Path.cwd()
        self.manifest_path = self.root / "zpm.toml"
        self.lock_path = self.root / "zpm.lock"
        self.vendor_path = self.root / ".zpm" / "vendor"
        self.metadata_path = self.vendor_path / "metadata.json"
        self.signatures_path = self.vendor_path / "signatures.sig"
        self.hashes_path = self.vendor_path / "hashes.sha256"
        
        # Ensure vendor directory exists
        self.vendor_path.mkdir(parents=True, exist_ok=True)
    
    def init(self, name: str, version: str = "1.0.0", description: str = "") -> int:
        """Initialize new package."""
        if self.manifest_path.exists():
            print(f"Error: {self.manifest_path} already exists")
            return 1
        
        manifest = {
            "package": {
                "name": name,
                "version": version,
                "description": description,
                "authors": [],
                "license": "MIT",
                "repository": "",
            },
            "dependencies": {},
            "dev-dependencies": {},
            "build-dependencies": {},
            "zpm": {
                "vendor_cache": ".zpm/vendor",
                "lock_file": "zpm.lock",
                "signatures_enabled": True,
                "hashes_enabled": True,
            },
            "zpm.sources": {
                "std": {"path": "std", "type": "std"},
                "zharlibs": {"path": "zharlibs", "type": "vendor"},
            },
        }
        
        with open(self.manifest_path, "w") as f:
            tomli_w.dump(manifest, f)
        
        print(f"✅ Initialized package {name} v{version}")
        return 0
    
    def add(self, package: str, version: Optional[str] = None, source: Optional[str] = None) -> int:
        """Add dependency."""
        if not self.manifest_path.exists():
            print(f"Error: {self.manifest_path} not found. Run 'zpm init' first.")
            return 1
        
        # Load manifest
        with open(self.manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        
        # Determine source
        if source is None:
            # Check if package is in std/
            std_path = self.root / "std" / package
            if std_path.exists():
                source = "std"
            else:
                # Check if package is in zharlibs/
                zharlibs_path = self.root / "zharlibs" / package
                if zharlibs_path.exists():
                    source = "zharlibs"
                else:
                    source = "registry"
        
        # Add dependency
        if "dependencies" not in manifest:
            manifest["dependencies"] = {}
        
        if version is None:
            version = "1.0.0"
        
        if source == "std" or source == "zharlibs":
            manifest["dependencies"][package] = {
                "version": version,
                "source": source,
            }
        else:
            manifest["dependencies"][package] = version
        
        # Save manifest
        with open(self.manifest_path, "wb") as f:
            tomli_w.dump(manifest, f)
        
        print(f"✅ Added dependency {package} {version} from {source}")
        return 0
    
    def update(self, package: Optional[str] = None) -> int:
        """Update dependencies."""
        if not self.manifest_path.exists():
            print(f"Error: {self.manifest_path} not found. Run 'zpm init' first.")
            return 1
        
        # Load manifest
        with open(self.manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        
        # Update dependencies
        if package is None:
            # Update all dependencies
            for dep_name, dep_spec in manifest.get("dependencies", {}).items():
                self._update_dependency(manifest, dep_name, dep_spec)
        else:
            # Update specific dependency
            if package in manifest.get("dependencies", {}):
                self._update_dependency(manifest, package, manifest["dependencies"][package])
            else:
                print(f"Error: Dependency {package} not found")
                return 1
        
        # Save manifest
        with open(self.manifest_path, "wb") as f:
            tomli_w.dump(manifest, f)
        
        print(f"✅ Updated dependencies")
        return 0
    
    def _update_dependency(self, manifest: Dict[str, Any], name: str, spec: Dict[str, Any]):
        """Update single dependency."""
        # Placeholder: In real implementation, this would check for updates
        pass
    
    def lock(self) -> int:
        """Generate lock file."""
        if not self.manifest_path.exists():
            print(f"Error: {self.manifest_path} not found. Run 'zpm init' first.")
            return 1
        
        # Load manifest
        with open(self.manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        
        # Generate lock file
        lock_data = {
            "version": 1,
            "packages": {},
        }
        
        # Resolve dependencies
        for dep_name, dep_spec in manifest.get("dependencies", {}).items():
            if isinstance(dep_spec, str):
                version = dep_spec
                source = "registry"
            else:
                version = dep_spec.get("version", "1.0.0")
                source = dep_spec.get("source", "registry")
            
            # Resolve package
            resolved = self._resolve_package(dep_name, version, source)
            if resolved:
                lock_data["packages"][dep_name] = resolved
        
        # Save lock file
        with open(self.lock_path, "w") as f:
            json.dump(lock_data, f, indent=2)
        
        print(f"✅ Generated lock file: {self.lock_path}")
        return 0
    
    def _resolve_package(self, name: str, version: str, source: str) -> Optional[Dict[str, Any]]:
        """Resolve package."""
        if source == "std":
            # Resolve from std/
            std_path = self.root / "std" / name
            if std_path.exists():
                return {
                    "name": name,
                    "version": version,
                    "source": "std",
                    "path": str(std_path.relative_to(self.root)),
                }
        elif source == "zharlibs":
            # Resolve from zharlibs/
            zharlibs_path = self.root / "zharlibs" / name
            if zharlibs_path.exists():
                return {
                    "name": name,
                    "version": version,
                    "source": "zharlibs",
                    "path": str(zharlibs_path.relative_to(self.root)),
                }
        else:
            # Resolve from registry
            # Placeholder: In real implementation, this would fetch from registry
            return {
                "name": name,
                "version": version,
                "source": "registry",
                "url": f"https://registry.zhar.bg/{name}/{version}",
            }
        return None
    
    def vendor(self) -> int:
        """Vendor dependencies."""
        if not self.lock_path.exists():
            print(f"Error: {self.lock_path} not found. Run 'zpm lock' first.")
            return 1
        
        # Load lock file
        with open(self.lock_path, "r") as f:
            lock_data = json.load(f)
        
        # Vendor packages
        metadata = {
            "packages": {},
            "signatures": {},
            "hashes": {},
        }
        
        for name, pkg_info in lock_data.get("packages", {}).items():
            # Copy package to vendor cache
            vendor_pkg_path = self.vendor_path / f"{name}-{pkg_info['version']}"
            vendor_pkg_path.mkdir(parents=True, exist_ok=True)
            
            # Copy package files
            if pkg_info["source"] == "std":
                src_path = self.root / pkg_info["path"]
                if src_path.exists():
                    shutil.copytree(src_path, vendor_pkg_path, dirs_exist_ok=True)
            elif pkg_info["source"] == "zharlibs":
                src_path = self.root / pkg_info["path"]
                if src_path.exists():
                    shutil.copytree(src_path, vendor_pkg_path, dirs_exist_ok=True)
            
            # Calculate hash
            pkg_hash = self._calculate_hash(vendor_pkg_path)
            metadata["hashes"][name] = pkg_hash
            
            # Generate signature (placeholder)
            signature = self._generate_signature(vendor_pkg_path)
            metadata["signatures"][name] = signature
            
            # Store metadata
            metadata["packages"][name] = pkg_info
        
        # Save metadata
        with open(self.metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)
        
        # Save signatures
        with open(self.signatures_path, "w") as f:
            json.dump(metadata["signatures"], f, indent=2)
        
        # Save hashes
        with open(self.hashes_path, "w") as f:
            json.dump(metadata["hashes"], f, indent=2)
        
        print(f"✅ Vendored {len(metadata['packages'])} packages to {self.vendor_path}")
        return 0
    
    def _calculate_hash(self, path: Path) -> str:
        """Calculate SHA256 hash of package."""
        sha256 = hashlib.sha256()
        
        # Hash all files in package
        for file_path in sorted(path.rglob("*")):
            if file_path.is_file():
                with open(file_path, "rb") as f:
                    sha256.update(f.read())
        
        return sha256.hexdigest()
    
    def _generate_signature(self, path: Path) -> str:
        """Generate signature for package."""
        # Placeholder: In real implementation, this would use ed25519
        # For now, return base64-encoded hash
        hash_value = self._calculate_hash(path)
        return base64.b64encode(hash_value.encode()).decode()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="ZPM (ЖАР Package Manager) v1")
    subparsers = parser.add_subparsers(dest="command", help="Command")
    
    # init command
    init_parser = subparsers.add_parser("init", help="Initialize new package")
    init_parser.add_argument("name", help="Package name")
    init_parser.add_argument("--version", default="1.0.0", help="Package version")
    init_parser.add_argument("--description", default="", help="Package description")
    
    # add command
    add_parser = subparsers.add_parser("add", help="Add dependency")
    add_parser.add_argument("package", help="Package name")
    add_parser.add_argument("--version", help="Package version")
    add_parser.add_argument("--source", choices=["std", "zharlibs", "registry"], help="Package source")
    
    # update command
    update_parser = subparsers.add_parser("update", help="Update dependencies")
    update_parser.add_argument("package", nargs="?", help="Package name (optional)")
    
    # lock command
    lock_parser = subparsers.add_parser("lock", help="Generate lock file")
    
    # vendor command
    vendor_parser = subparsers.add_parser("vendor", help="Vendor dependencies")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    zpm = ZPM()
    
    if args.command == "init":
        return zpm.init(args.name, args.version, args.description)
    elif args.command == "add":
        return zpm.add(args.package, args.version, args.source)
    elif args.command == "update":
        return zpm.update(args.package)
    elif args.command == "lock":
        return zpm.lock()
    elif args.command == "vendor":
        return zpm.vendor()
    
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())

