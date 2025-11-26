#!/usr/bin/env python3
"""
ZPM Registry Client - комуникация с централен registry.

Поддържа:
- Изтегляне на пакети от registry
- Търсене на пакети
- Публикуване на пакети
- Mirror/fallback механизъм
- Protocol version negotiation
- Кеширане на metadata
"""
from __future__ import annotations

import json
import hashlib
import tarfile
import tempfile
import shutil
import os
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from urllib.parse import urljoin, urlparse
import time

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    requests = None

from .semver import Semver, parse_version, VersionRangeSet
from .signing import Signature, SigningSystem, TrustStore


# Protocol version за ZPM registry API
ZPM_PROTOCOL_VERSION = "1"
ZPM_CLIENT_VERSION = "2.0.0"

# Timeout настройки
DEFAULT_TIMEOUT = 30
DOWNLOAD_TIMEOUT = 120


@dataclass
class RegistryConfig:
    """Конфигурация за registry."""
    primary_url: str = "https://registry.zhar.bg"
    mirrors: List[str] = field(default_factory=lambda: [
        "https://mirror.vi-lab.eu/zpm",
    ])
    fallback_local: Optional[str] = None  # file://./registry
    cache_ttl_seconds: int = 3600  # 1 час
    verify_ssl: bool = True
    timeout: int = DEFAULT_TIMEOUT
    max_retries: int = 3
    retry_delay: float = 1.0
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RegistryConfig:
        """Създаване от dictionary."""
        return cls(
            primary_url=data.get("primary", data.get("primary_url", "https://registry.zhar.bg")),
            mirrors=data.get("mirrors", []),
            fallback_local=data.get("fallback", data.get("fallback_local")),
            cache_ttl_seconds=data.get("cache_ttl_seconds", 3600),
            verify_ssl=data.get("verify_ssl", True),
            timeout=data.get("timeout", DEFAULT_TIMEOUT),
            max_retries=data.get("max_retries", 3),
            retry_delay=data.get("retry_delay", 1.0),
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертиране към dictionary."""
        return {
            "primary": self.primary_url,
            "mirrors": self.mirrors,
            "fallback": self.fallback_local,
            "cache_ttl_seconds": self.cache_ttl_seconds,
            "verify_ssl": self.verify_ssl,
            "timeout": self.timeout,
            "max_retries": self.max_retries,
            "retry_delay": self.retry_delay,
        }
    
    def get_all_urls(self) -> List[str]:
        """Връща всички URL-и в реда за опитване."""
        urls = [self.primary_url]
        urls.extend(self.mirrors)
        if self.fallback_local:
            urls.append(self.fallback_local)
        return urls


@dataclass
class RegistryCompatibility:
    """Информация за съвместимост с registry."""
    protocol_version: str
    min_client_version: str
    recommended_client_version: str
    features: List[str] = field(default_factory=list)
    deprecated_features: List[str] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RegistryCompatibility:
        """Създаване от dictionary."""
        return cls(
            protocol_version=data.get("protocol_version", "1"),
            min_client_version=data.get("min_client_version", "1.0.0"),
            recommended_client_version=data.get("recommended_client_version", "2.0.0"),
            features=data.get("features", []),
            deprecated_features=data.get("deprecated_features", []),
        )


@dataclass
class PackageInfo:
    """Информация за пакет от registry."""
    name: str
    version: str
    description: str = ""
    authors: List[str] = field(default_factory=list)
    license: str = "MIT"
    repository: str = ""
    dependencies: Dict[str, str] = field(default_factory=dict)
    hash: Optional[str] = None
    signature: Optional[Dict[str, Any]] = None
    published: Optional[str] = None
    download_url: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PackageInfo:
        """Създаване от dictionary."""
        return cls(
            name=data.get("name", ""),
            version=data.get("version", ""),
            description=data.get("description", ""),
            authors=data.get("authors", []),
            license=data.get("license", "MIT"),
            repository=data.get("repository", ""),
            dependencies=data.get("dependencies", {}),
            hash=data.get("hash"),
            signature=data.get("signature"),
            published=data.get("published"),
            download_url=data.get("download_url"),
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертиране към dictionary."""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "authors": self.authors,
            "license": self.license,
            "repository": self.repository,
            "dependencies": self.dependencies,
            "hash": self.hash,
            "signature": self.signature,
            "published": self.published,
            "download_url": self.download_url,
        }


@dataclass
class CachedData:
    """Кеширани данни с timestamp."""
    data: Any
    cached_at: datetime
    ttl_seconds: int
    
    def is_valid(self) -> bool:
        """Проверка дали кешът е валиден."""
        return datetime.utcnow() - self.cached_at < timedelta(seconds=self.ttl_seconds)


class RegistryError(Exception):
    """Грешка при комуникация с registry."""
    pass


class PackageNotFoundError(RegistryError):
    """Пакетът не е намерен."""
    pass


class VersionNotFoundError(RegistryError):
    """Версията не е намерена."""
    pass


class CompatibilityError(RegistryError):
    """Грешка при съвместимост."""
    pass


class SignatureVerificationError(RegistryError):
    """Грешка при верификация на подпис."""
    pass


class RegistryClient:
    """
    Клиент за ZPM registry.
    
    Поддържа:
    - Автоматично failover между primary, mirrors и fallback
    - Protocol version negotiation
    - Кеширане на metadata
    - Верификация на подписи
    """
    
    def __init__(
        self,
        config: Optional[RegistryConfig] = None,
        cache_dir: Optional[Path] = None,
        signing_system: Optional[SigningSystem] = None,
        trust_store: Optional[TrustStore] = None,
    ):
        """Инициализация на registry клиент."""
        if not REQUESTS_AVAILABLE:
            raise ImportError(
                "requests library is required for registry client. "
                "Install with: pip install requests"
            )
        
        self.config = config or RegistryConfig()
        self.cache_dir = cache_dir or Path.home() / ".zpm" / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.signing_system = signing_system
        self.trust_store = trust_store
        
        # In-memory cache
        self._cache: Dict[str, CachedData] = {}
        
        # Session за HTTP requests
        self._session = requests.Session()
        self._session.headers.update({
            "User-Agent": f"ZPM-Client/{ZPM_CLIENT_VERSION}",
            "X-ZPM-Protocol-Version": ZPM_PROTOCOL_VERSION,
            "Accept": "application/json",
        })
        
        # Compatibility info (lazy loaded)
        self._compatibility: Optional[RegistryCompatibility] = None
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Tuple[requests.Response, str]:
        """
        Изпращане на HTTP заявка с failover.
        
        Returns:
            Tuple от (response, използван_url)
        """
        kwargs.setdefault("timeout", self.config.timeout)
        kwargs.setdefault("verify", self.config.verify_ssl)
        
        last_error = None
        urls = self.config.get_all_urls()
        
        for url in urls:
            # Пропускане на локални URL-и за HTTP заявки
            if url.startswith("file://"):
                continue
            
            full_url = urljoin(url.rstrip("/") + "/", endpoint.lstrip("/"))
            
            for attempt in range(self.config.max_retries):
                try:
                    response = self._session.request(method, full_url, **kwargs)
                    
                    # Проверка на protocol version
                    server_protocol = response.headers.get("X-ZPM-Protocol-Version")
                    if server_protocol and server_protocol != ZPM_PROTOCOL_VERSION:
                        # Предупреждение за несъвпадение на версии
                        print(f"⚠️  Предупреждение: Protocol version mismatch "
                              f"(client: {ZPM_PROTOCOL_VERSION}, server: {server_protocol})")
                    
                    return response, url
                    
                except requests.RequestException as e:
                    last_error = e
                    if attempt < self.config.max_retries - 1:
                        time.sleep(self.config.retry_delay * (attempt + 1))
        
        raise RegistryError(f"Не може да се свърже с registry: {last_error}")
    
    def _get_cached(self, key: str) -> Optional[Any]:
        """Извличане от cache."""
        if key in self._cache:
            cached = self._cache[key]
            if cached.is_valid():
                return cached.data
            else:
                del self._cache[key]
        
        # Проверка на disk cache
        cache_file = self.cache_dir / f"{hashlib.md5(key.encode()).hexdigest()}.json"
        if cache_file.exists():
            try:
                with open(cache_file, "r") as f:
                    data = json.load(f)
                
                cached_at = datetime.fromisoformat(data["cached_at"])
                ttl = data.get("ttl_seconds", self.config.cache_ttl_seconds)
                
                if datetime.utcnow() - cached_at < timedelta(seconds=ttl):
                    self._cache[key] = CachedData(
                        data=data["data"],
                        cached_at=cached_at,
                        ttl_seconds=ttl,
                    )
                    return data["data"]
            except (json.JSONDecodeError, KeyError, ValueError):
                cache_file.unlink(missing_ok=True)
        
        return None
    
    def _set_cached(self, key: str, data: Any, ttl_seconds: Optional[int] = None) -> None:
        """Записване в cache."""
        ttl = ttl_seconds or self.config.cache_ttl_seconds
        cached_at = datetime.utcnow()
        
        # In-memory cache
        self._cache[key] = CachedData(
            data=data,
            cached_at=cached_at,
            ttl_seconds=ttl,
        )
        
        # Disk cache
        cache_file = self.cache_dir / f"{hashlib.md5(key.encode()).hexdigest()}.json"
        try:
            with open(cache_file, "w") as f:
                json.dump({
                    "data": data,
                    "cached_at": cached_at.isoformat(),
                    "ttl_seconds": ttl,
                }, f)
        except IOError:
            pass  # Игнориране на грешки при запис в cache
    
    def get_compatibility(self, force_refresh: bool = False) -> RegistryCompatibility:
        """
        Получаване на compatibility информация от registry.
        """
        if self._compatibility and not force_refresh:
            return self._compatibility
        
        cache_key = "compatibility"
        if not force_refresh:
            cached = self._get_cached(cache_key)
            if cached:
                self._compatibility = RegistryCompatibility.from_dict(cached)
                return self._compatibility
        
        try:
            response, _ = self._make_request("GET", "/api/compatibility")
            
            if response.status_code == 200:
                data = response.json()
                self._set_cached(cache_key, data, ttl_seconds=86400)  # 24 часа
                self._compatibility = RegistryCompatibility.from_dict(data)
            else:
                # Default compatibility
                self._compatibility = RegistryCompatibility(
                    protocol_version="1",
                    min_client_version="1.0.0",
                    recommended_client_version="2.0.0",
                )
        except RegistryError:
            # Default compatibility при грешка
            self._compatibility = RegistryCompatibility(
                protocol_version="1",
                min_client_version="1.0.0",
                recommended_client_version="2.0.0",
            )
        
        return self._compatibility
    
    def check_compatibility(self) -> bool:
        """
        Проверка на съвместимост с registry.
        
        Returns:
            True ако клиентът е съвместим
        """
        compat = self.get_compatibility()
        client_version = parse_version(ZPM_CLIENT_VERSION)
        min_version = parse_version(compat.min_client_version)
        
        if client_version < min_version:
            raise CompatibilityError(
                f"ZPM клиентът ({ZPM_CLIENT_VERSION}) е твърде стар. "
                f"Минимална версия: {compat.min_client_version}"
            )
        
        recommended = parse_version(compat.recommended_client_version)
        if client_version < recommended:
            print(f"⚠️  Препоръчителна версия на ZPM: {compat.recommended_client_version}")
        
        return True
    
    def health_check(self) -> bool:
        """
        Проверка на health на registry.
        
        Returns:
            True ако registry-то е достъпно
        """
        try:
            response, _ = self._make_request("GET", "/api/health")
            return response.status_code == 200
        except RegistryError:
            return False
    
    def list_packages(self) -> List[str]:
        """
        Списък на всички пакети в registry.
        
        Returns:
            Списък от имена на пакети
        """
        cache_key = "packages_list"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        response, _ = self._make_request("GET", "/api/packages")
        
        if response.status_code != 200:
            raise RegistryError(f"Грешка при извличане на пакети: {response.text}")
        
        data = response.json()
        packages = data.get("packages", [])
        
        self._set_cached(cache_key, packages)
        return packages
    
    def search(self, query: str) -> List[Dict[str, Any]]:
        """
        Търсене на пакети.
        
        Args:
            query: Текст за търсене
        
        Returns:
            Списък от резултати
        """
        response, _ = self._make_request("GET", f"/api/search?q={query}")
        
        if response.status_code != 200:
            raise RegistryError(f"Грешка при търсене: {response.text}")
        
        data = response.json()
        return data.get("results", [])
    
    def get_package_info(self, name: str) -> Dict[str, Any]:
        """
        Получаване на информация за пакет.
        
        Args:
            name: Име на пакета
        
        Returns:
            Информация за пакета
        """
        cache_key = f"package:{name}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        response, _ = self._make_request("GET", f"/api/packages/{name}")
        
        if response.status_code == 404:
            raise PackageNotFoundError(f"Пакетът '{name}' не е намерен")
        
        if response.status_code != 200:
            raise RegistryError(f"Грешка при извличане на пакет: {response.text}")
        
        data = response.json()
        package_info = data.get("package", {})
        
        self._set_cached(cache_key, package_info)
        return package_info
    
    def get_package_versions(self, name: str) -> List[str]:
        """
        Получаване на всички версии на пакет.
        
        Args:
            name: Име на пакета
        
        Returns:
            Списък от версии
        """
        cache_key = f"versions:{name}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        response, _ = self._make_request("GET", f"/api/packages/{name}/versions")
        
        if response.status_code == 404:
            raise PackageNotFoundError(f"Пакетът '{name}' не е намерен")
        
        if response.status_code != 200:
            raise RegistryError(f"Грешка при извличане на версии: {response.text}")
        
        data = response.json()
        versions = data.get("versions", [])
        
        self._set_cached(cache_key, versions)
        return versions
    
    def get_version_info(self, name: str, version: str) -> PackageInfo:
        """
        Получаване на информация за конкретна версия.
        
        Args:
            name: Име на пакета
            version: Версия
        
        Returns:
            Информация за версията
        """
        cache_key = f"version:{name}:{version}"
        cached = self._get_cached(cache_key)
        if cached:
            return PackageInfo.from_dict(cached)
        
        response, _ = self._make_request("GET", f"/api/packages/{name}/{version}")
        
        if response.status_code == 404:
            raise VersionNotFoundError(f"Версия '{version}' на '{name}' не е намерена")
        
        if response.status_code != 200:
            raise RegistryError(f"Грешка при извличане на версия: {response.text}")
        
        data = response.json()
        version_info = data.get("version", {})
        version_info["name"] = name
        version_info["version"] = version
        
        self._set_cached(cache_key, version_info)
        return PackageInfo.from_dict(version_info)
    
    def find_matching_version(
        self,
        name: str,
        version_range: str
    ) -> Optional[PackageInfo]:
        """
        Намиране на версия, съответстваща на range.
        
        Args:
            name: Име на пакета
            version_range: Version range (напр. "^1.0.0", ">=2.0.0")
        
        Returns:
            Информация за най-новата съответстваща версия или None
        """
        versions = self.get_package_versions(name)
        range_set = VersionRangeSet.parse(version_range)
        
        # Сортиране по версия (най-нова първо)
        parsed_versions = []
        for v in versions:
            try:
                parsed_versions.append((parse_version(v), v))
            except ValueError:
                continue
        
        parsed_versions.sort(key=lambda x: x[0], reverse=True)
        
        # Намиране на първата съответстваща версия
        for semver, version_str in parsed_versions:
            if range_set.satisfies(semver):
                return self.get_version_info(name, version_str)
        
        return None
    
    def download_package(
        self,
        name: str,
        version: str,
        dest_dir: Path,
        verify_signature: bool = True,
    ) -> Path:
        """
        Изтегляне на пакет от registry.
        
        Args:
            name: Име на пакета
            version: Версия
            dest_dir: Директория за запазване
            verify_signature: Дали да се верифицира подписът
        
        Returns:
            Път до изтеглената директория
        """
        # Получаване на информация за пакета
        pkg_info = self.get_version_info(name, version)
        
        # Изтегляне
        response, _ = self._make_request(
            "GET",
            f"/api/packages/{name}/{version}/download",
            timeout=DOWNLOAD_TIMEOUT,
            stream=True,
        )
        
        if response.status_code == 404:
            raise VersionNotFoundError(f"Версия '{version}' на '{name}' не е намерена")
        
        if response.status_code != 200:
            raise RegistryError(f"Грешка при изтегляне: {response.text}")
        
        # Създаване на временен файл
        dest_dir.mkdir(parents=True, exist_ok=True)
        package_dir = dest_dir / f"{name}-{version}"
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".tar.gz") as tmp_file:
            for chunk in response.iter_content(chunk_size=8192):
                tmp_file.write(chunk)
            tmp_path = Path(tmp_file.name)
        
        try:
            # Проверка на content type
            content_type = response.headers.get("Content-Type", "")
            
            if "application/gzip" in content_type or "application/x-tar" in content_type:
                # Разопаковане на tarball
                with tarfile.open(tmp_path, "r:gz") as tar:
                    tar.extractall(dest_dir)
            else:
                # Сурово съдържание (стар формат)
                package_dir.mkdir(parents=True, exist_ok=True)
                package_file = package_dir / f"{name}.zhar"
                shutil.move(str(tmp_path), str(package_file))
            
            # Верификация на hash
            if pkg_info.hash:
                actual_hash = self._calculate_hash(package_dir)
                if actual_hash != pkg_info.hash:
                    shutil.rmtree(package_dir, ignore_errors=True)
                    raise RegistryError(
                        f"Hash mismatch за {name}@{version}: "
                        f"очаквано {pkg_info.hash}, получено {actual_hash}"
                    )
            
            # Верификация на подпис
            if verify_signature and pkg_info.signature and self.signing_system:
                signature = Signature.from_dict(pkg_info.signature)
                
                # Проверка на trust store
                if self.trust_store and not self.trust_store.is_trusted(signature.public_key):
                    print(f"⚠️  Предупреждение: Подписът на {name}@{version} "
                          "не е от доверен ключ")
                
                if not self.signing_system.verify_package(package_dir, signature):
                    shutil.rmtree(package_dir, ignore_errors=True)
                    raise SignatureVerificationError(
                        f"Невалиден подпис за {name}@{version}"
                    )
            
            return package_dir
            
        finally:
            # Изтриване на временния файл
            tmp_path.unlink(missing_ok=True)
    
    def publish_package(
        self,
        name: str,
        version: str,
        source_dir: Path,
        description: str = "",
        authors: Optional[List[str]] = None,
        license: str = "MIT",
        repository: str = "",
        dependencies: Optional[Dict[str, str]] = None,
        sign: bool = True,
    ) -> bool:
        """
        Публикуване на пакет в registry.
        
        Args:
            name: Име на пакета
            version: Версия
            source_dir: Директория с кода
            description: Описание
            authors: Автори
            license: Лиценз
            repository: URL на repository
            dependencies: Зависимости
            sign: Дали да се подпише пакетът
        
        Returns:
            True при успех
        """
        # Подготовка на данни
        data = {
            "name": name,
            "version": version,
            "description": description,
            "authors": authors or [],
            "license": license,
            "repository": repository,
            "dependencies": dependencies or {},
        }
        
        # Четене на код
        code_files = []
        for file_path in source_dir.rglob("*.zhar"):
            with open(file_path, "r", encoding="utf-8") as f:
                code_files.append({
                    "path": str(file_path.relative_to(source_dir)),
                    "content": f.read(),
                })
        
        if len(code_files) == 1:
            data["code"] = code_files[0]["content"]
        else:
            data["files"] = code_files
        
        # Подписване
        if sign and self.signing_system:
            try:
                signature = self.signing_system.sign_package(source_dir)
                data["signature"] = signature.to_dict()
            except Exception as e:
                print(f"⚠️  Предупреждение: Не може да се подпише пакетът: {e}")
        
        # Публикуване
        response, _ = self._make_request(
            "POST",
            "/api/publish",
            json=data,
        )
        
        if response.status_code == 400:
            error = response.json().get("error", "Невалидни данни")
            raise RegistryError(f"Грешка при публикуване: {error}")
        
        if response.status_code == 403:
            error = response.json().get("error", "Отказан достъп")
            raise RegistryError(f"Отказан достъп: {error}")
        
        if response.status_code != 200:
            raise RegistryError(f"Грешка при публикуване: {response.text}")
        
        # Инвалидиране на cache
        self._invalidate_cache(name)
        
        return True
    
    def _calculate_hash(self, path: Path) -> str:
        """Изчисляване на SHA256 hash на директория."""
        sha256 = hashlib.sha256()
        
        for file_path in sorted(path.rglob("*")):
            if file_path.is_file():
                with open(file_path, "rb") as f:
                    sha256.update(f.read())
        
        return sha256.hexdigest()
    
    def _invalidate_cache(self, package_name: str) -> None:
        """Инвалидиране на cache за пакет."""
        keys_to_remove = [
            f"package:{package_name}",
            f"versions:{package_name}",
            "packages_list",
        ]
        
        for key in list(self._cache.keys()):
            if key.startswith(f"version:{package_name}:"):
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            self._cache.pop(key, None)
            cache_file = self.cache_dir / f"{hashlib.md5(key.encode()).hexdigest()}.json"
            cache_file.unlink(missing_ok=True)
    
    def clear_cache(self) -> None:
        """Изчистване на целия cache."""
        self._cache.clear()
        
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink(missing_ok=True)


def create_registry_client(
    manifest: Optional[Dict[str, Any]] = None,
    config: Optional[RegistryConfig] = None,
) -> RegistryClient:
    """
    Създаване на registry клиент от manifest или config.
    
    Args:
        manifest: zpm.toml manifest данни
        config: RegistryConfig обект
    
    Returns:
        Конфигуриран RegistryClient
    """
    if config is None and manifest:
        # Извличане на config от manifest
        zpm_config = manifest.get("zpm", {})
        mirrors_config = zpm_config.get("mirrors", {})
        sources_config = manifest.get("zpm.sources", {})
        
        registry_url = "https://registry.zhar.bg"
        mirrors = []
        fallback = None
        
        # Проверка за registry source
        if "registry" in sources_config:
            registry_source = sources_config["registry"]
            if isinstance(registry_source, dict):
                registry_url = registry_source.get("url", registry_url)
        
        # Mirrors от config
        if mirrors_config:
            if "primary" in mirrors_config:
                registry_url = mirrors_config["primary"]
            if "mirror1" in mirrors_config:
                mirrors.append(mirrors_config["mirror1"])
            if "fallback" in mirrors_config:
                fallback = mirrors_config["fallback"]
        
        config = RegistryConfig(
            primary_url=registry_url,
            mirrors=mirrors,
            fallback_local=fallback,
        )
    
    return RegistryClient(config=config)

