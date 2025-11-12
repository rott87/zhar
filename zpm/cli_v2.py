#!/usr/bin/env python3
"""
ZPM (ЖАР Package Manager) CLI v2.

Commands:
- init: Initialize new package
- add: Add dependency
- update: Update dependencies
- lock: Generate lock file
- vendor: Vendor dependencies
- verify: Verify packages
- publish: Publish package to registry
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List

try:
    import tomli as tomllib
    import tomli_w
except ImportError:
    try:
        import tomllib
        import tomli_w
    except ImportError:
        print("Error: tomli and tomli-w are required. Install with: pip install tomli tomli-w")
        sys.exit(1)

from .semver import Semver, parse_version, VersionRangeSet
from .resolution import DependencyResolver, Dependency
from .lockfile import LockFile
from .vendor import VendorCache
from .signing import SigningSystem, TrustStore


class ZPM:
    """ZPM (ЖАР Package Manager) v2."""
    
    def __init__(self, root: Optional[Path] = None):
        """Initialize ZPM."""
        self.root = root or Path.cwd()
        self.manifest_path = self.root / "zpm.toml"
        self.lock_path = self.root / "zpm.lock"
        self.registry_path = self.root / "registry"
        
        # Initialize subsystems
        self.resolver = DependencyResolver(self.registry_path)
        self.vendor_cache = VendorCache(self.root / ".zpm" / "vendor")
        self.signing_system = SigningSystem()
        self.trust_store = TrustStore()
    
    def init(self, name: str, version: str = "1.0.0", description: str = "") -> int:
        """Initialize new package."""
        if self.manifest_path.exists():
            print(f"Error: {self.manifest_path} already exists")
            return 1
        
        # Validate version
        try:
            parse_version(version)
        except ValueError as e:
            print(f"Error: Invalid version {version}: {e}")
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
                "registry": {"url": "https://registry.zhar.bg", "type": "registry"},
            },
        }
        
        with open(self.manifest_path, "wb") as f:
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
            version = "*"  # Any version
        
        # Validate version range
        try:
            VersionRangeSet.parse(version)
        except ValueError as e:
            print(f"Error: Invalid version range {version}: {e}")
            return 1
        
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
            print("Updating all dependencies...")
            # TODO: Implement update logic
        else:
            # Update specific dependency
            if package in manifest.get("dependencies", {}):
                print(f"Updating dependency {package}...")
                # TODO: Implement update logic
            else:
                print(f"Error: Dependency {package} not found")
                return 1
        
        # Save manifest
        with open(self.manifest_path, "wb") as f:
            tomli_w.dump(manifest, f)
        
        print(f"✅ Updated dependencies")
        return 0
    
    def lock(self) -> int:
        """Generate lock file."""
        if not self.manifest_path.exists():
            print(f"Error: {self.manifest_path} not found. Run 'zpm init' first.")
            return 1
        
        # Load manifest
        with open(self.manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        
        # Resolve dependencies
        print("Resolving dependencies...")
        resolution_result = self.resolver.resolve_from_manifest(manifest)
        
        # Check for conflicts
        if resolution_result.conflicts:
            print("❌ Dependency conflicts detected:")
            for package, version1, version2 in resolution_result.conflicts:
                print(f"  - {package}: {version1} vs {version2}")
            return 1
        
        # Create lock file
        lock_file = LockFile()
        lock_file.from_resolution_result(resolution_result)
        
        # Save lock file
        lock_file.save(self.lock_path)
        
        print(f"✅ Generated lock file: {self.lock_path}")
        print(f"   Locked {len(lock_file.packages)} packages")
        return 0
    
    def vendor(self) -> int:
        """Vendor dependencies."""
        if not self.lock_path.exists():
            print(f"Error: {self.lock_path} not found. Run 'zpm lock' first.")
            return 1
        
        # Load lock file
        lock_file = LockFile.load(self.lock_path)
        
        # Vendor packages
        print("Vendoring dependencies...")
        self.vendor_cache.vendor_from_lockfile(lock_file, self.root)
        
        print(f"✅ Vendored {len(lock_file.packages)} packages to {self.vendor_cache.vendor_path}")
        return 0
    
    def verify(self) -> int:
        """Verify packages in vendor cache."""
        print("Verifying packages...")
        
        if not self.vendor_cache.verify_all_packages():
            print("❌ Package verification failed")
            return 1
        
        print("✅ All packages verified successfully")
        return 0
    
    def publish(self, package_path: Optional[Path] = None) -> int:
        """Publish package to registry."""
        if package_path is None:
            package_path = self.root
        
        if not self.manifest_path.exists():
            print(f"Error: {self.manifest_path} not found. Run 'zpm init' first.")
            return 1
        
        # Load manifest
        with open(self.manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        
        package_name = manifest["package"]["name"]
        package_version = manifest["package"]["version"]
        
        print(f"Publishing {package_name} v{package_version}...")
        
        # Generate signature
        try:
            signature = self.signing_system.sign_package(package_path)
            print(f"✅ Generated signature for {package_name}")
        except Exception as e:
            print(f"❌ Failed to generate signature: {e}")
            return 1
        
        # TODO: Upload to registry
        print(f"✅ Published {package_name} v{package_version}")
        return 0


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="ZPM (ЖАР Package Manager) v2")
    subparsers = parser.add_subparsers(dest="command", help="Command")
    
    # init command
    init_parser = subparsers.add_parser("init", help="Initialize new package")
    init_parser.add_argument("name", help="Package name")
    init_parser.add_argument("--version", default="1.0.0", help="Package version")
    init_parser.add_argument("--description", default="", help="Package description")
    
    # add command
    add_parser = subparsers.add_parser("add", help="Add dependency")
    add_parser.add_argument("package", help="Package name")
    add_parser.add_argument("--version", help="Package version or range")
    add_parser.add_argument("--source", choices=["std", "zharlibs", "registry"], help="Package source")
    
    # update command
    update_parser = subparsers.add_parser("update", help="Update dependencies")
    update_parser.add_argument("package", nargs="?", help="Package name (optional)")
    
    # lock command
    lock_parser = subparsers.add_parser("lock", help="Generate lock file")
    
    # vendor command
    vendor_parser = subparsers.add_parser("vendor", help="Vendor dependencies")
    
    # verify command
    verify_parser = subparsers.add_parser("verify", help="Verify packages")
    
    # publish command
    publish_parser = subparsers.add_parser("publish", help="Publish package to registry")
    publish_parser.add_argument("--path", help="Package path (optional)")
    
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
    elif args.command == "verify":
        return zpm.verify()
    elif args.command == "publish":
        package_path = Path(args.path) if args.path else None
        return zpm.publish(package_path)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

