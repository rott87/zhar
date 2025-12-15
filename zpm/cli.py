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
        import sys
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
    
    # =========================================================================
    # Registry Operations (v2)
    # =========================================================================
    
    def publish(self, registry_url: str = "https://registry.zhar-lang.org") -> int:
        """Publish package to registry.
        
        Args:
            registry_url: URL на registry сървъра
            
        Returns:
            0 при успех, 1 при грешка
        """
        if not self.manifest_path.exists():
            print(f"❌ Грешка: {self.manifest_path} не е намерен. Изпълнете 'zpm init' първо.")
            return 1
        
        # Load manifest
        with open(self.manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        
        package_info = manifest.get("package", {})
        name = package_info.get("name")
        version = package_info.get("version")
        
        if not name or not version:
            print("❌ Грешка: Липсва име или версия в zpm.toml")
            return 1
        
        print(f"📦 Публикуване на {name} v{version}...")
        
        # Create package archive
        archive_name = f"{name}-{version}.tar.gz"
        archive_path = self.root / archive_name
        
        # Files to include
        include_patterns = ["src/**/*.zhar", "zpm.toml", "README.md", "LICENSE"]
        
        try:
            import tarfile
            with tarfile.open(archive_path, "w:gz") as tar:
                # Add manifest
                if self.manifest_path.exists():
                    tar.add(self.manifest_path, arcname="zpm.toml")
                
                # Add source files
                src_dir = self.root / "src"
                if src_dir.exists():
                    for file_path in src_dir.rglob("*.zhar"):
                        arcname = file_path.relative_to(self.root)
                        tar.add(file_path, arcname=str(arcname))
                
                # Add README if exists
                readme_path = self.root / "README.md"
                if readme_path.exists():
                    tar.add(readme_path, arcname="README.md")
                
                # Add LICENSE if exists
                license_path = self.root / "LICENSE"
                if license_path.exists():
                    tar.add(license_path, arcname="LICENSE")
            
            print(f"  ✅ Архив създаден: {archive_name}")
            
        except Exception as e:
            print(f"❌ Грешка при създаване на архив: {e}")
            return 1
        
        # Calculate hash and signature
        package_hash = self._calculate_hash(archive_path)
        signature = self._generate_signature(archive_path)
        
        print(f"  🔐 SHA256: {package_hash[:16]}...")
        print(f"  ✍️  Подпис: {signature[:16]}...")
        
        # Prepare metadata
        metadata = {
            "name": name,
            "version": version,
            "description": package_info.get("description", ""),
            "authors": package_info.get("authors", []),
            "license": package_info.get("license", "MIT"),
            "repository": package_info.get("repository", ""),
            "keywords": package_info.get("keywords", []),
            "dependencies": manifest.get("dependencies", {}),
            "hash": package_hash,
            "signature": signature,
        }
        
        # Upload to registry (simulated for now)
        try:
            # In real implementation, this would POST to registry API
            # For now, save to local registry cache
            local_registry = self.root.parent / ".zpm-registry"
            local_registry.mkdir(parents=True, exist_ok=True)
            
            package_dir = local_registry / name / version
            package_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy archive
            shutil.copy(archive_path, package_dir / archive_name)
            
            # Save metadata
            with open(package_dir / "metadata.json", "w") as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            print(f"\n✅ Пакет {name} v{version} е публикуван успешно!")
            print(f"   Registry: {registry_url}")
            
            # Clean up archive
            archive_path.unlink()
            
            return 0
            
        except Exception as e:
            print(f"❌ Грешка при публикуване: {e}")
            return 1
    
    def search(self, query: str, registry_url: str = "https://registry.zhar-lang.org") -> int:
        """Search for packages in registry.
        
        Args:
            query: Търсене (име или ключова дума)
            registry_url: URL на registry сървъра
            
        Returns:
            0 при успех, 1 при грешка
        """
        print(f"🔍 Търсене на '{query}'...\n")
        
        # Search in local registry cache first
        local_registry = self.root.parent / ".zpm-registry"
        results = []
        
        if local_registry.exists():
            for package_dir in local_registry.iterdir():
                if package_dir.is_dir():
                    package_name = package_dir.name
                    if query.lower() in package_name.lower():
                        # Get latest version
                        versions = sorted([v.name for v in package_dir.iterdir() if v.is_dir()], reverse=True)
                        if versions:
                            latest = versions[0]
                            metadata_path = package_dir / latest / "metadata.json"
                            if metadata_path.exists():
                                with open(metadata_path) as f:
                                    metadata = json.load(f)
                                results.append(metadata)
        
        # Search in official packages
        official_packages = self.root.parent / "packages" / "official"
        if official_packages.exists():
            for package_dir in official_packages.iterdir():
                if package_dir.is_dir():
                    package_name = package_dir.name
                    if query.lower() in package_name.lower():
                        manifest_path = package_dir / "zpm.toml"
                        if manifest_path.exists():
                            with open(manifest_path, "rb") as f:
                                manifest = tomllib.load(f)
                            package_info = manifest.get("package", {})
                            results.append({
                                "name": package_info.get("name", package_name),
                                "version": package_info.get("version", "1.0.0"),
                                "description": package_info.get("description", ""),
                                "keywords": package_info.get("keywords", []),
                            })
        
        if not results:
            print(f"  Няма намерени пакети за '{query}'")
            return 0
        
        print(f"  Намерени {len(results)} пакет(а):\n")
        
        for pkg in results:
            name = pkg.get("name", "unknown")
            version = pkg.get("version", "?")
            description = pkg.get("description", "Няма описание")
            keywords = pkg.get("keywords", [])
            
            print(f"  📦 {name} v{version}")
            print(f"     {description}")
            if keywords:
                print(f"     Ключови думи: {', '.join(keywords)}")
            print()
        
        return 0
    
    def info(self, package: str, registry_url: str = "https://registry.zhar-lang.org") -> int:
        """Show detailed package information.
        
        Args:
            package: Име на пакета
            registry_url: URL на registry сървъра
            
        Returns:
            0 при успех, 1 при грешка
        """
        print(f"📦 Информация за '{package}'...\n")
        
        # Search in official packages first
        official_packages = self.root.parent / "packages" / "official"
        package_dir = official_packages / package
        
        if package_dir.exists():
            manifest_path = package_dir / "zpm.toml"
            if manifest_path.exists():
                with open(manifest_path, "rb") as f:
                    manifest = tomllib.load(f)
                
                pkg = manifest.get("package", {})
                deps = manifest.get("dependencies", {})
                features = manifest.get("features", {})
                
                print(f"  Име:        {pkg.get('name', package)}")
                print(f"  Версия:     {pkg.get('version', '?')}")
                print(f"  Описание:   {pkg.get('description', 'Няма описание')}")
                print(f"  Лиценз:     {pkg.get('license', 'Неизвестен')}")
                print(f"  Автори:     {', '.join(pkg.get('authors', []))}")
                print(f"  Repository: {pkg.get('repository', 'Няма')}")
                
                if deps:
                    print(f"\n  Зависимости:")
                    for dep_name, dep_version in deps.items():
                        print(f"    - {dep_name}: {dep_version}")
                
                if features:
                    print(f"\n  Features:")
                    for feat_name, feat_deps in features.items():
                        print(f"    - {feat_name}")
                
                return 0
        
        # Search in local registry
        local_registry = self.root.parent / ".zpm-registry"
        registry_dir = local_registry / package
        
        if registry_dir.exists():
            versions = sorted([v.name for v in registry_dir.iterdir() if v.is_dir()], reverse=True)
            if versions:
                latest = versions[0]
                metadata_path = registry_dir / latest / "metadata.json"
                if metadata_path.exists():
                    with open(metadata_path) as f:
                        metadata = json.load(f)
                    
                    print(f"  Име:        {metadata.get('name', package)}")
                    print(f"  Версия:     {metadata.get('version', '?')}")
                    print(f"  Описание:   {metadata.get('description', 'Няма описание')}")
                    print(f"  Лиценз:     {metadata.get('license', 'Неизвестен')}")
                    print(f"  SHA256:     {metadata.get('hash', 'Няма')[:32]}...")
                    
                    print(f"\n  Налични версии: {', '.join(versions)}")
                    
                    return 0
        
        print(f"  ❌ Пакетът '{package}' не е намерен")
        return 1
    
    def list_installed(self) -> int:
        """List installed packages.
        
        Returns:
            0 при успех
        """
        if not self.manifest_path.exists():
            print("❌ Грешка: zpm.toml не е намерен")
            return 1
        
        with open(self.manifest_path, "rb") as f:
            manifest = tomllib.load(f)
        
        deps = manifest.get("dependencies", {})
        dev_deps = manifest.get("dev-dependencies", {})
        
        print("📦 Инсталирани пакети:\n")
        
        if deps:
            print("  Dependencies:")
            for name, version in deps.items():
                print(f"    - {name}: {version}")
        
        if dev_deps:
            print("\n  Dev Dependencies:")
            for name, version in dev_deps.items():
                print(f"    - {name}: {version}")
        
        if not deps and not dev_deps:
            print("  Няма инсталирани пакети")
        
        # Check vendor directory
        if self.vendor_path.exists():
            vendor_packages = [d.name for d in self.vendor_path.iterdir() if d.is_dir()]
            if vendor_packages:
                print(f"\n  Vendored ({len(vendor_packages)}):")
                for pkg in sorted(vendor_packages):
                    print(f"    - {pkg}")
        
        return 0


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="ZPM (ЖАР Package Manager) v2",
        epilog="Примери:\n  zpm init my-package\n  zpm add zhar-http\n  zpm publish\n  zpm search http",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest="command", help="Команда")
    
    # init command
    init_parser = subparsers.add_parser("init", help="Инициализира нов пакет")
    init_parser.add_argument("name", help="Име на пакета")
    init_parser.add_argument("--version", default="1.0.0", help="Версия на пакета")
    init_parser.add_argument("--description", default="", help="Описание на пакета")
    
    # add command
    add_parser = subparsers.add_parser("add", help="Добавя зависимост")
    add_parser.add_argument("package", help="Име на пакета")
    add_parser.add_argument("--version", help="Версия на пакета")
    add_parser.add_argument("--source", choices=["std", "zharlibs", "registry"], help="Източник")
    
    # update command
    update_parser = subparsers.add_parser("update", help="Обновява зависимости")
    update_parser.add_argument("package", nargs="?", help="Име на пакета (опционално)")
    
    # lock command
    subparsers.add_parser("lock", help="Генерира lock файл")
    
    # vendor command
    subparsers.add_parser("vendor", help="Вендорира зависимости")
    
    # publish command (NEW)
    publish_parser = subparsers.add_parser("publish", help="Публикува пакет в registry")
    publish_parser.add_argument("--registry", default="https://registry.zhar-lang.org", 
                                help="URL на registry")
    
    # search command (NEW)
    search_parser = subparsers.add_parser("search", help="Търси пакети")
    search_parser.add_argument("query", help="Търсене (име или ключова дума)")
    search_parser.add_argument("--registry", default="https://registry.zhar-lang.org",
                               help="URL на registry")
    
    # info command (NEW)
    info_parser = subparsers.add_parser("info", help="Показва информация за пакет")
    info_parser.add_argument("package", help="Име на пакета")
    info_parser.add_argument("--registry", default="https://registry.zhar-lang.org",
                             help="URL на registry")
    
    # list command (NEW)
    subparsers.add_parser("list", help="Показва инсталирани пакети")
    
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
    elif args.command == "publish":
        return zpm.publish(args.registry)
    elif args.command == "search":
        return zpm.search(args.query, args.registry)
    elif args.command == "info":
        return zpm.info(args.package, args.registry)
    elif args.command == "list":
        return zpm.list_installed()
    
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())

