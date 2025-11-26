#!/usr/bin/env python3
"""
ZPM (ЖАР Package Manager) CLI v3.

Commands:
- init: Initialize new package
- add: Add dependency
- update: Update dependencies
- lock: Generate lock file
- vendor: Vendor dependencies
- install: Install from registry
- publish: Publish to registry
- search: Search packages
- info: Package information
- verify: Verify package signatures
- keys: Manage trusted keys
"""
from __future__ import annotations

import argparse
import json
import hashlib
import base64
import os
import sys
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List

try:
    import tomli as tomllib
    import tomli_w
    TOML_AVAILABLE = True
except ImportError:
    TOML_AVAILABLE = False

from .semver import parse_version
from .semver_validation import validate_version, suggest_version_bump, SemverValidator
from .signing import SigningSystem, TrustStore, Signature
from .lockfile import LockFile, LockedPackage
from .vendor import VendorCache
from .resolution import DependencyResolver, Dependency, Package
from .registry_client import (
    RegistryClient, RegistryConfig, RegistryError,
    PackageNotFoundError, VersionNotFoundError,
    create_registry_client,
)
from .security_policies import (
    SecurityManager, SecurityPolicyConfig, SignaturePolicy,
    TrustLevel, create_security_manager,
)


class ZPMv3:
    """ZPM (ЖАР Package Manager) v3 с пълна registry и security поддръжка."""
    
    def __init__(self, root: Optional[Path] = None):
        """Initialize ZPM."""
        self.root = root or Path.cwd()
        self.manifest_path = self.root / "zpm.toml"
        self.lock_path = self.root / "zpm.lock"
        self.vendor_path = self.root / ".zpm" / "vendor"
        
        # Initialize subsystems
        self.signing_system: Optional[SigningSystem] = None
        self.trust_store: Optional[TrustStore] = None
        self.registry_client: Optional[RegistryClient] = None
        self.security_manager: Optional[SecurityManager] = None
        self.vendor_cache: Optional[VendorCache] = None
        
        self._init_subsystems()
    
    def _init_subsystems(self) -> None:
        """Initialize subsystems lazily."""
        try:
            self.signing_system = SigningSystem()
            self.trust_store = TrustStore()
        except ImportError:
            # Cryptography not available
            pass
        
        try:
            self.security_manager = SecurityManager(
                signing_system=self.signing_system
            )
        except Exception:
            pass
    
    def _load_manifest(self) -> Optional[Dict[str, Any]]:
        """Load manifest file."""
        if not TOML_AVAILABLE:
            print("⚠️  tomli/tomli-w не е инсталиран. Install: pip install tomli tomli-w")
            return None
        
        if not self.manifest_path.exists():
            return None
        
        with open(self.manifest_path, "rb") as f:
            return tomllib.load(f)
    
    def _save_manifest(self, manifest: Dict[str, Any]) -> None:
        """Save manifest file."""
        if not TOML_AVAILABLE:
            print("⚠️  tomli-w не е инсталиран")
            return
        
        with open(self.manifest_path, "wb") as f:
            tomli_w.dump(manifest, f)
    
    def _get_registry_client(self) -> RegistryClient:
        """Get or create registry client."""
        if self.registry_client is None:
            manifest = self._load_manifest()
            self.registry_client = create_registry_client(manifest)
        return self.registry_client
    
    def _get_vendor_cache(self) -> VendorCache:
        """Get or create vendor cache."""
        if self.vendor_cache is None:
            self.vendor_cache = VendorCache(
                vendor_path=self.vendor_path,
                signing_system=self.signing_system,
                trust_store=self.trust_store,
            )
        return self.vendor_cache
    
    # ==================== Commands ====================
    
    def init(
        self,
        name: str,
        version: str = "1.0.0",
        description: str = "",
    ) -> int:
        """Initialize new package."""
        if not TOML_AVAILABLE:
            print("❌ tomli/tomli-w не е инсталиран")
            return 1
        
        if self.manifest_path.exists():
            print(f"❌ {self.manifest_path} вече съществува")
            return 1
        
        # Validate version
        validation = validate_version(version)
        if not validation.is_valid:
            print(f"❌ Невалидна версия: {'; '.join(validation.errors)}")
            return 1
        
        for warning in validation.warnings:
            print(f"⚠️  {warning}")
        
        manifest = {
            "package": {
                "name": name,
                "version": version,
                "description": description,
                "authors": [],
                "license": "MIT",
                "repository": "",
                "keywords": [],
                "zhar_version": ">=3.0.0",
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
            "zpm.mirrors": {
                "primary": "https://registry.zhar.bg",
                "mirror1": "https://mirror.vi-lab.eu/zpm",
            },
            "zpm.security": {
                "signature_policy": "warn",
                "allow_untrusted_keys": True,
                "quarantine_on_failure": False,
                "audit_logging": True,
            },
        }
        
        self._save_manifest(manifest)
        
        # Create directories
        (self.root / "src").mkdir(exist_ok=True)
        self.vendor_path.mkdir(parents=True, exist_ok=True)
        
        print(f"✅ Инициализиран пакет {name} v{version}")
        print(f"   📁 Създадени: zpm.toml, src/, .zpm/")
        return 0
    
    def add(
        self,
        package: str,
        version: Optional[str] = None,
        source: Optional[str] = None,
        dev: bool = False,
    ) -> int:
        """Add dependency."""
        manifest = self._load_manifest()
        if manifest is None:
            print("❌ zpm.toml не е намерен. Изпълни 'zpm init' първо.")
            return 1
        
        # Determine source
        if source is None:
            # Check local sources first
            std_path = self.root / "std" / package
            if std_path.exists():
                source = "std"
            else:
                zharlibs_path = self.root / "zharlibs" / package
                if zharlibs_path.exists():
                    source = "zharlibs"
                else:
                    source = "registry"
        
        # Get version from registry if not specified
        if version is None and source == "registry":
            try:
                client = self._get_registry_client()
                pkg_info = client.get_package_info(package)
                version = pkg_info.get("latest_version", "1.0.0")
                print(f"📦 Намерена версия: {version}")
            except RegistryError as e:
                print(f"⚠️  Не може да се свърже с registry: {e}")
                version = "*"
        elif version is None:
            version = "*"
        
        # Validate version if specified
        if version != "*":
            validation = validate_version(version)
            if not validation.is_valid:
                print(f"❌ Невалидна версия: {'; '.join(validation.errors)}")
                return 1
        
        # Add to appropriate section
        dep_key = "dev-dependencies" if dev else "dependencies"
        if dep_key not in manifest:
            manifest[dep_key] = {}
        
        if source in ("std", "zharlibs"):
            manifest[dep_key][package] = {
                "version": version,
                "source": source,
            }
        else:
            manifest[dep_key][package] = version
        
        self._save_manifest(manifest)
        
        dev_str = " (dev)" if dev else ""
        print(f"✅ Добавена зависимост{dev_str}: {package} {version} от {source}")
        return 0
    
    def remove(self, package: str) -> int:
        """Remove dependency."""
        manifest = self._load_manifest()
        if manifest is None:
            print("❌ zpm.toml не е намерен")
            return 1
        
        removed = False
        for dep_key in ("dependencies", "dev-dependencies", "build-dependencies"):
            if dep_key in manifest and package in manifest[dep_key]:
                del manifest[dep_key][package]
                removed = True
                break
        
        if not removed:
            print(f"❌ Зависимостта '{package}' не е намерена")
            return 1
        
        self._save_manifest(manifest)
        print(f"✅ Премахната зависимост: {package}")
        return 0
    
    def install(self, package: Optional[str] = None, version: Optional[str] = None) -> int:
        """Install package from registry."""
        client = self._get_registry_client()
        
        if package:
            # Install specific package
            return self._install_package(client, package, version)
        else:
            # Install all dependencies from manifest
            return self._install_all_dependencies(client)
    
    def _install_package(
        self,
        client: RegistryClient,
        package: str,
        version: Optional[str],
    ) -> int:
        """Install specific package."""
        try:
            if version:
                pkg_info = client.get_version_info(package, version)
            else:
                pkg_info = client.find_matching_version(package, "*")
                if not pkg_info:
                    print(f"❌ Пакетът '{package}' не е намерен")
                    return 1
                version = pkg_info.version
            
            print(f"📥 Изтегляне на {package}@{version}...")
            
            # Download package
            dest_path = client.download_package(
                package,
                version,
                self.vendor_path,
                verify_signature=True,
            )
            
            print(f"✅ Инсталиран: {package}@{version}")
            print(f"   📁 Път: {dest_path}")
            
            # Add to manifest
            manifest = self._load_manifest()
            if manifest:
                if "dependencies" not in manifest:
                    manifest["dependencies"] = {}
                manifest["dependencies"][package] = version
                self._save_manifest(manifest)
            
            return 0
            
        except PackageNotFoundError:
            print(f"❌ Пакетът '{package}' не е намерен в registry")
            return 1
        except VersionNotFoundError:
            print(f"❌ Версията '{version}' не е намерена за '{package}'")
            return 1
        except RegistryError as e:
            print(f"❌ Грешка при инсталиране: {e}")
            return 1
    
    def _install_all_dependencies(self, client: RegistryClient) -> int:
        """Install all dependencies from manifest."""
        manifest = self._load_manifest()
        if manifest is None:
            print("❌ zpm.toml не е намерен")
            return 1
        
        all_deps = {}
        all_deps.update(manifest.get("dependencies", {}))
        all_deps.update(manifest.get("dev-dependencies", {}))
        
        if not all_deps:
            print("📦 Няма зависимости за инсталиране")
            return 0
        
        print(f"📥 Инсталиране на {len(all_deps)} зависимости...")
        
        failed = []
        for dep_name, dep_spec in all_deps.items():
            if isinstance(dep_spec, dict):
                version = dep_spec.get("version", "*")
                source = dep_spec.get("source", "registry")
            else:
                version = dep_spec
                source = "registry"
            
            if source != "registry":
                print(f"⏭️  Пропускане на {dep_name} (source: {source})")
                continue
            
            try:
                pkg_info = client.find_matching_version(dep_name, version)
                if pkg_info:
                    client.download_package(
                        dep_name,
                        pkg_info.version,
                        self.vendor_path,
                    )
                    print(f"✅ {dep_name}@{pkg_info.version}")
                else:
                    print(f"⚠️  {dep_name}: Не е намерена съвместима версия")
                    failed.append(dep_name)
            except RegistryError as e:
                print(f"❌ {dep_name}: {e}")
                failed.append(dep_name)
        
        if failed:
            print(f"\n⚠️  {len(failed)} пакета не бяха инсталирани")
            return 1
        
        print(f"\n✅ Всички зависимости са инсталирани")
        return 0
    
    def search(self, query: str) -> int:
        """Search packages in registry."""
        client = self._get_registry_client()
        
        try:
            print(f"🔍 Търсене за '{query}'...")
            results = client.search(query)
            
            if not results:
                print("📭 Няма намерени резултати")
                return 0
            
            print(f"\n📦 Намерени {len(results)} пакета:\n")
            
            for pkg in results:
                name = pkg.get("name", "")
                version = pkg.get("latest_version", "")
                description = pkg.get("description", "")[:60]
                
                print(f"  {name}@{version}")
                if description:
                    print(f"    {description}")
                print()
            
            return 0
            
        except RegistryError as e:
            print(f"❌ Грешка при търсене: {e}")
            return 1
    
    def info(self, package: str, version: Optional[str] = None) -> int:
        """Show package information."""
        client = self._get_registry_client()
        
        try:
            if version:
                pkg_info = client.get_version_info(package, version)
                print(f"\n📦 {package}@{version}\n")
            else:
                pkg_data = client.get_package_info(package)
                latest = pkg_data.get("latest_version", "")
                pkg_info = client.get_version_info(package, latest) if latest else None
                
                print(f"\n📦 {package}\n")
                print(f"  Последна версия: {latest}")
                
                versions = client.get_package_versions(package)
                if versions:
                    print(f"  Налични версии: {', '.join(versions[:10])}")
                    if len(versions) > 10:
                        print(f"    ... и още {len(versions) - 10}")
            
            if pkg_info:
                if pkg_info.description:
                    print(f"  Описание: {pkg_info.description}")
                if pkg_info.authors:
                    print(f"  Автори: {', '.join(pkg_info.authors)}")
                print(f"  Лиценз: {pkg_info.license}")
                if pkg_info.repository:
                    print(f"  Repository: {pkg_info.repository}")
                if pkg_info.dependencies:
                    print(f"  Зависимости: {len(pkg_info.dependencies)}")
                if pkg_info.hash:
                    print(f"  SHA256: {pkg_info.hash[:16]}...")
                if pkg_info.signature:
                    print(f"  Подписан: ✅")
            
            print()
            return 0
            
        except PackageNotFoundError:
            print(f"❌ Пакетът '{package}' не е намерен")
            return 1
        except RegistryError as e:
            print(f"❌ Грешка: {e}")
            return 1
    
    def publish(
        self,
        source_dir: Optional[Path] = None,
        sign: bool = True,
    ) -> int:
        """Publish package to registry."""
        manifest = self._load_manifest()
        if manifest is None:
            print("❌ zpm.toml не е намерен")
            return 1
        
        pkg_info = manifest.get("package", {})
        name = pkg_info.get("name")
        version = pkg_info.get("version")
        
        if not name or not version:
            print("❌ Липсва name или version в zpm.toml")
            return 1
        
        # Validate version
        validation = validate_version(version)
        if not validation.is_valid:
            print(f"❌ Невалидна версия: {'; '.join(validation.errors)}")
            return 1
        
        for warning in validation.warnings:
            print(f"⚠️  {warning}")
        
        source_dir = source_dir or self.root / "src"
        if not source_dir.exists():
            print(f"❌ Source директорията не съществува: {source_dir}")
            return 1
        
        print(f"📤 Публикуване на {name}@{version}...")
        
        client = self._get_registry_client()
        
        try:
            client.publish_package(
                name=name,
                version=version,
                source_dir=source_dir,
                description=pkg_info.get("description", ""),
                authors=pkg_info.get("authors", []),
                license=pkg_info.get("license", "MIT"),
                repository=pkg_info.get("repository", ""),
                dependencies=manifest.get("dependencies", {}),
                sign=sign,
            )
            
            print(f"✅ Публикувано успешно: {name}@{version}")
            return 0
            
        except RegistryError as e:
            print(f"❌ Грешка при публикуване: {e}")
            return 1
    
    def lock(self) -> int:
        """Generate lock file."""
        manifest = self._load_manifest()
        if manifest is None:
            print("❌ zpm.toml не е намерен")
            return 1
        
        print("🔒 Генериране на lock файл...")
        
        lock_file = LockFile()
        
        all_deps = {}
        all_deps.update(manifest.get("dependencies", {}))
        all_deps.update(manifest.get("dev-dependencies", {}))
        
        for dep_name, dep_spec in all_deps.items():
            if isinstance(dep_spec, str):
                version = dep_spec
                source = "registry"
            else:
                version = dep_spec.get("version", "*")
                source = dep_spec.get("source", "registry")
            
            # Resolve local packages
            if source in ("std", "zharlibs"):
                path = self.root / source / dep_name
                if path.exists():
                    locked = LockedPackage(
                        name=dep_name,
                        version=version if version != "*" else "local",
                        source=source,
                        path=str(path.relative_to(self.root)),
                    )
                    lock_file.packages[dep_name] = locked
            else:
                # Registry packages
                try:
                    client = self._get_registry_client()
                    pkg_info = client.find_matching_version(dep_name, version)
                    if pkg_info:
                        locked = LockedPackage(
                            name=dep_name,
                            version=pkg_info.version,
                            source="registry",
                            hash=pkg_info.hash,
                        )
                        lock_file.packages[dep_name] = locked
                except RegistryError:
                    # Fallback
                    locked = LockedPackage(
                        name=dep_name,
                        version=version if version != "*" else "unknown",
                        source="registry",
                    )
                    lock_file.packages[dep_name] = locked
        
        lock_file.save(self.lock_path)
        
        print(f"✅ Lock файл генериран: {self.lock_path}")
        print(f"   📦 Заключени {len(lock_file.packages)} пакета")
        return 0
    
    def vendor(self, verify: bool = False) -> int:
        """Vendor dependencies."""
        if not self.lock_path.exists():
            print("❌ zpm.lock не е намерен. Изпълни 'zpm lock' първо.")
            return 1
        
        print("📁 Vendor-ване на зависимости...")
        
        lock_file = LockFile.load(self.lock_path)
        vendor_cache = self._get_vendor_cache()
        
        vendor_cache.vendor_from_lockfile(lock_file, self.root)
        
        if verify:
            print("🔍 Верификация на пакети...")
            if vendor_cache.verify_all_packages():
                print("✅ Всички пакети са верифицирани")
            else:
                print("⚠️  Някои пакети не преминаха верификация")
                return 1
        
        print(f"✅ Vendor-нати {len(lock_file.packages)} пакета")
        return 0
    
    def verify(self, package: Optional[str] = None) -> int:
        """Verify package signatures."""
        vendor_cache = self._get_vendor_cache()
        
        if package:
            if vendor_cache.verify_package(package):
                print(f"✅ {package}: Верифициран")
                return 0
            else:
                print(f"❌ {package}: Верификацията е неуспешна")
                return 1
        else:
            if vendor_cache.verify_all_packages():
                print("✅ Всички пакети са верифицирани")
                return 0
            else:
                print("❌ Някои пакети не преминаха верификация")
                return 1
    
    def keys_list(self) -> int:
        """List trusted keys."""
        if not self.trust_store:
            print("❌ Trust store не е наличен")
            return 1
        
        keys = self.trust_store.get_trusted_keys()
        
        if not keys:
            print("📭 Няма доверени ключове")
            return 0
        
        print(f"\n🔑 Доверени ключове ({len(keys)}):\n")
        
        for key_id, key_info in keys.items():
            trusted = "✅" if key_info.get("trusted") else "❌"
            source = key_info.get("source", "unknown")
            print(f"  {trusted} {key_id}")
            print(f"     Source: {source}")
            print()
        
        return 0
    
    def keys_add(self, key_id: str, public_key: str, source: str = "manual") -> int:
        """Add trusted key."""
        if not self.trust_store:
            print("❌ Trust store не е наличен")
            return 1
        
        self.trust_store.add_trusted_key(key_id, public_key, source)
        print(f"✅ Добавен ключ: {key_id}")
        return 0
    
    def keys_remove(self, key_id: str) -> int:
        """Remove trusted key."""
        if not self.trust_store:
            print("❌ Trust store не е наличен")
            return 1
        
        self.trust_store.remove_trusted_key(key_id)
        print(f"✅ Премахнат ключ: {key_id}")
        return 0
    
    def bump(
        self,
        bump_type: Optional[str] = None,
        commit_messages: Optional[List[str]] = None,
    ) -> int:
        """Suggest or apply version bump."""
        manifest = self._load_manifest()
        if manifest is None:
            print("❌ zpm.toml не е намерен")
            return 1
        
        current_version = manifest.get("package", {}).get("version", "0.0.0")
        
        if bump_type:
            # Apply explicit bump
            current = parse_version(current_version)
            
            if bump_type == "major":
                new_version = f"{current.major + 1}.0.0"
            elif bump_type == "minor":
                new_version = f"{current.major}.{current.minor + 1}.0"
            elif bump_type == "patch":
                new_version = f"{current.major}.{current.minor}.{current.patch + 1}"
            else:
                print(f"❌ Невалиден тип: {bump_type}. Използвай: major, minor, patch")
                return 1
            
            manifest["package"]["version"] = new_version
            self._save_manifest(manifest)
            
            print(f"✅ Версията е обновена: {current_version} → {new_version}")
            return 0
        else:
            # Suggest bump based on changes
            suggestion = suggest_version_bump(
                current_version,
                commit_messages=commit_messages,
            )
            
            print(f"\n📊 Анализ на версия\n")
            print(f"  Текуща версия: {suggestion.current_version}")
            print(f"  Тип промяна: {suggestion.change_type.value}")
            print(f"  Препоръчана версия: {suggestion.suggested_version}")
            
            if suggestion.breaking_changes:
                print(f"\n  ⚠️  Breaking changes: {len(suggestion.breaking_changes)}")
            if suggestion.new_features:
                print(f"  ✨ Нови функции: {len(suggestion.new_features)}")
            if suggestion.bug_fixes:
                print(f"  🐛 Bug fixes: {len(suggestion.bug_fixes)}")
            
            print()
            return 0


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="ZPM (ЖАР Package Manager) v3",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примери:
  zpm init my-package              # Инициализиране на пакет
  zpm add lodash                   # Добавяне на зависимост
  zpm install                      # Инсталиране на всички зависимости
  zpm search http                  # Търсене на пакети
  zpm publish                      # Публикуване в registry
  zpm bump patch                   # Bump на версията
        """,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Команда")
    
    # init command
    init_parser = subparsers.add_parser("init", help="Инициализиране на нов пакет")
    init_parser.add_argument("name", help="Име на пакета")
    init_parser.add_argument("--version", "-v", default="1.0.0", help="Версия")
    init_parser.add_argument("--description", "-d", default="", help="Описание")
    
    # add command
    add_parser = subparsers.add_parser("add", help="Добавяне на зависимост")
    add_parser.add_argument("package", help="Име на пакета")
    add_parser.add_argument("--version", "-v", help="Версия")
    add_parser.add_argument(
        "--source", "-s",
        choices=["std", "zharlibs", "registry"],
        help="Източник",
    )
    add_parser.add_argument("--dev", "-D", action="store_true", help="Dev зависимост")
    
    # remove command
    remove_parser = subparsers.add_parser("remove", help="Премахване на зависимост")
    remove_parser.add_argument("package", help="Име на пакета")
    
    # install command
    install_parser = subparsers.add_parser("install", help="Инсталиране от registry")
    install_parser.add_argument("package", nargs="?", help="Име на пакета (опционално)")
    install_parser.add_argument("--version", "-v", help="Версия")
    
    # search command
    search_parser = subparsers.add_parser("search", help="Търсене на пакети")
    search_parser.add_argument("query", help="Текст за търсене")
    
    # info command
    info_parser = subparsers.add_parser("info", help="Информация за пакет")
    info_parser.add_argument("package", help="Име на пакета")
    info_parser.add_argument("--version", "-v", help="Версия")
    
    # publish command
    publish_parser = subparsers.add_parser("publish", help="Публикуване в registry")
    publish_parser.add_argument("--no-sign", action="store_true", help="Без подпис")
    
    # lock command
    subparsers.add_parser("lock", help="Генериране на lock файл")
    
    # vendor command
    vendor_parser = subparsers.add_parser("vendor", help="Vendor-ване на зависимости")
    vendor_parser.add_argument("--verify", action="store_true", help="Верификация")
    
    # verify command
    verify_parser = subparsers.add_parser("verify", help="Верификация на подписи")
    verify_parser.add_argument("package", nargs="?", help="Име на пакета")
    
    # keys command
    keys_parser = subparsers.add_parser("keys", help="Управление на ключове")
    keys_subparsers = keys_parser.add_subparsers(dest="keys_command")
    keys_subparsers.add_parser("list", help="Списък на ключове")
    keys_add = keys_subparsers.add_parser("add", help="Добавяне на ключ")
    keys_add.add_argument("key_id", help="ID на ключа")
    keys_add.add_argument("public_key", help="Публичен ключ (base64)")
    keys_remove = keys_subparsers.add_parser("remove", help="Премахване на ключ")
    keys_remove.add_argument("key_id", help="ID на ключа")
    
    # bump command
    bump_parser = subparsers.add_parser("bump", help="Bump на версия")
    bump_parser.add_argument(
        "type",
        nargs="?",
        choices=["major", "minor", "patch"],
        help="Тип на bump",
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    zpm = ZPMv3()
    
    try:
        if args.command == "init":
            return zpm.init(args.name, args.version, args.description)
        elif args.command == "add":
            return zpm.add(args.package, args.version, args.source, args.dev)
        elif args.command == "remove":
            return zpm.remove(args.package)
        elif args.command == "install":
            return zpm.install(args.package, getattr(args, "version", None))
        elif args.command == "search":
            return zpm.search(args.query)
        elif args.command == "info":
            return zpm.info(args.package, getattr(args, "version", None))
        elif args.command == "publish":
            return zpm.publish(sign=not args.no_sign)
        elif args.command == "lock":
            return zpm.lock()
        elif args.command == "vendor":
            return zpm.vendor(verify=args.verify)
        elif args.command == "verify":
            return zpm.verify(args.package)
        elif args.command == "keys":
            if args.keys_command == "list":
                return zpm.keys_list()
            elif args.keys_command == "add":
                return zpm.keys_add(args.key_id, args.public_key)
            elif args.keys_command == "remove":
                return zpm.keys_remove(args.key_id)
            else:
                keys_parser.print_help()
                return 1
        elif args.command == "bump":
            return zpm.bump(args.type)
        
    except KeyboardInterrupt:
        print("\n⚠️  Прекъснато от потребителя")
        return 130
    except Exception as e:
        print(f"❌ Грешка: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

