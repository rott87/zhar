#!/usr/bin/env python3
"""
ZPM Security Policies - политики за сигурност на пакети.

Поддържа:
- Политики за подписи (enforce/warn/none)
- Политики за trust store
- Key rotation правила
- Package quarantine
- Audit logging
- Vulnerability checks
"""
from __future__ import annotations

import json
import hashlib
import os
from pathlib import Path
from typing import Dict, Any, Optional, List, Set, Callable
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
import logging

from .signing import Signature, SigningSystem, TrustStore


# Настройка на logging
logger = logging.getLogger("zpm.security")


class SignaturePolicy(Enum):
    """Политика за подписи."""
    ENFORCE = "enforce"     # Изисква валиден подпис
    WARN = "warn"           # Предупреждава за липсващ/невалиден подпис
    NONE = "none"           # Не проверява подписи


class TrustLevel(Enum):
    """Ниво на доверие за ключове."""
    ULTIMATE = "ultimate"   # Пълно доверие (напр. официален registry)
    FULL = "full"           # Пълно доверие от потребител
    MARGINAL = "marginal"   # Частично доверие
    UNKNOWN = "unknown"     # Неизвестен ключ
    NEVER = "never"         # Никога не се доверявай


class QuarantineReason(Enum):
    """Причина за карантина на пакет."""
    SIGNATURE_INVALID = "signature_invalid"
    HASH_MISMATCH = "hash_mismatch"
    UNTRUSTED_KEY = "untrusted_key"
    VULNERABILITY = "vulnerability"
    SUSPICIOUS_CODE = "suspicious_code"
    USER_REPORTED = "user_reported"


@dataclass
class AuditLogEntry:
    """Запис в audit log."""
    timestamp: str
    action: str
    package_name: Optional[str] = None
    package_version: Optional[str] = None
    key_id: Optional[str] = None
    result: str = "success"
    details: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертиране към dictionary."""
        return {
            "timestamp": self.timestamp,
            "action": self.action,
            "package_name": self.package_name,
            "package_version": self.package_version,
            "key_id": self.key_id,
            "result": self.result,
            "details": self.details,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> AuditLogEntry:
        """Създаване от dictionary."""
        return cls(
            timestamp=data["timestamp"],
            action=data["action"],
            package_name=data.get("package_name"),
            package_version=data.get("package_version"),
            key_id=data.get("key_id"),
            result=data.get("result", "success"),
            details=data.get("details"),
        )


@dataclass
class QuarantinedPackage:
    """Информация за пакет в карантина."""
    name: str
    version: str
    reason: str
    quarantined_at: str
    details: Optional[str] = None
    released_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертиране към dictionary."""
        return {
            "name": self.name,
            "version": self.version,
            "reason": self.reason,
            "quarantined_at": self.quarantined_at,
            "details": self.details,
            "released_at": self.released_at,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> QuarantinedPackage:
        """Създаване от dictionary."""
        return cls(
            name=data["name"],
            version=data["version"],
            reason=data["reason"],
            quarantined_at=data["quarantined_at"],
            details=data.get("details"),
            released_at=data.get("released_at"),
        )


@dataclass
class KeyInfo:
    """Информация за ключ в trust store."""
    key_id: str
    public_key: str
    trust_level: str
    added_at: str
    source: str = "manual"
    owner: Optional[str] = None
    expires_at: Optional[str] = None
    revoked: bool = False
    revoked_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертиране към dictionary."""
        return {
            "key_id": self.key_id,
            "public_key": self.public_key,
            "trust_level": self.trust_level,
            "added_at": self.added_at,
            "source": self.source,
            "owner": self.owner,
            "expires_at": self.expires_at,
            "revoked": self.revoked,
            "revoked_at": self.revoked_at,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> KeyInfo:
        """Създаване от dictionary."""
        return cls(
            key_id=data["key_id"],
            public_key=data["public_key"],
            trust_level=data.get("trust_level", "unknown"),
            added_at=data.get("added_at", datetime.utcnow().isoformat() + "Z"),
            source=data.get("source", "manual"),
            owner=data.get("owner"),
            expires_at=data.get("expires_at"),
            revoked=data.get("revoked", False),
            revoked_at=data.get("revoked_at"),
        )
    
    def is_valid(self) -> bool:
        """Проверка дали ключът е валиден."""
        if self.revoked:
            return False
        
        if self.expires_at:
            expires = datetime.fromisoformat(self.expires_at.rstrip("Z"))
            if datetime.utcnow() > expires:
                return False
        
        return True


@dataclass
class SecurityPolicyConfig:
    """Конфигурация на security политики."""
    signature_policy: SignaturePolicy = SignaturePolicy.WARN
    require_hash_verification: bool = True
    allow_untrusted_keys: bool = True
    quarantine_on_failure: bool = False
    audit_logging_enabled: bool = True
    max_key_age_days: Optional[int] = 365
    auto_revoke_expired_keys: bool = True
    suspicious_patterns: List[str] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SecurityPolicyConfig:
        """Създаване от dictionary."""
        sig_policy = data.get("signature_policy", "warn")
        if isinstance(sig_policy, str):
            sig_policy = SignaturePolicy(sig_policy)
        
        return cls(
            signature_policy=sig_policy,
            require_hash_verification=data.get("require_hash_verification", True),
            allow_untrusted_keys=data.get("allow_untrusted_keys", True),
            quarantine_on_failure=data.get("quarantine_on_failure", False),
            audit_logging_enabled=data.get("audit_logging_enabled", True),
            max_key_age_days=data.get("max_key_age_days", 365),
            auto_revoke_expired_keys=data.get("auto_revoke_expired_keys", True),
            suspicious_patterns=data.get("suspicious_patterns", []),
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертиране към dictionary."""
        return {
            "signature_policy": self.signature_policy.value,
            "require_hash_verification": self.require_hash_verification,
            "allow_untrusted_keys": self.allow_untrusted_keys,
            "quarantine_on_failure": self.quarantine_on_failure,
            "audit_logging_enabled": self.audit_logging_enabled,
            "max_key_age_days": self.max_key_age_days,
            "auto_revoke_expired_keys": self.auto_revoke_expired_keys,
            "suspicious_patterns": self.suspicious_patterns,
        }


class SecurityPolicyError(Exception):
    """Грешка в security политика."""
    pass


class SignaturePolicyViolation(SecurityPolicyError):
    """Нарушение на политика за подписи."""
    pass


class TrustPolicyViolation(SecurityPolicyError):
    """Нарушение на политика за trust."""
    pass


class SecurityManager:
    """
    Мениджър за security политики в ZPM.
    
    Управлява:
    - Политики за подписи
    - Trust store с разширена функционалност
    - Карантина на пакети
    - Audit logging
    """
    
    def __init__(
        self,
        config: Optional[SecurityPolicyConfig] = None,
        security_dir: Optional[Path] = None,
        signing_system: Optional[SigningSystem] = None,
    ):
        """Инициализация на security manager."""
        self.config = config or SecurityPolicyConfig()
        self.security_dir = security_dir or Path.home() / ".zpm" / "security"
        self.security_dir.mkdir(parents=True, exist_ok=True)
        
        self.signing_system = signing_system
        
        # Paths
        self.trust_store_path = self.security_dir / "trust_store.json"
        self.quarantine_path = self.security_dir / "quarantine.json"
        self.audit_log_path = self.security_dir / "audit.log"
        self.config_path = self.security_dir / "policy.json"
        
        # Data stores
        self.trusted_keys: Dict[str, KeyInfo] = {}
        self.quarantined_packages: Dict[str, QuarantinedPackage] = {}
        
        # Load existing data
        self._load_trust_store()
        self._load_quarantine()
        self._load_config()
    
    def _load_trust_store(self) -> None:
        """Зареждане на trust store."""
        if self.trust_store_path.exists():
            try:
                with open(self.trust_store_path, "r") as f:
                    data = json.load(f)
                
                for key_id, key_data in data.get("keys", {}).items():
                    self.trusted_keys[key_id] = KeyInfo.from_dict(key_data)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Грешка при зареждане на trust store: {e}")
    
    def _save_trust_store(self) -> None:
        """Запазване на trust store."""
        data = {
            "version": "1",
            "updated_at": datetime.utcnow().isoformat() + "Z",
            "keys": {
                key_id: key_info.to_dict()
                for key_id, key_info in self.trusted_keys.items()
            },
        }
        
        with open(self.trust_store_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def _load_quarantine(self) -> None:
        """Зареждане на quarantine list."""
        if self.quarantine_path.exists():
            try:
                with open(self.quarantine_path, "r") as f:
                    data = json.load(f)
                
                for pkg_key, pkg_data in data.get("packages", {}).items():
                    self.quarantined_packages[pkg_key] = QuarantinedPackage.from_dict(pkg_data)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Грешка при зареждане на quarantine: {e}")
    
    def _save_quarantine(self) -> None:
        """Запазване на quarantine list."""
        data = {
            "version": "1",
            "updated_at": datetime.utcnow().isoformat() + "Z",
            "packages": {
                pkg_key: pkg_info.to_dict()
                for pkg_key, pkg_info in self.quarantined_packages.items()
            },
        }
        
        with open(self.quarantine_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def _load_config(self) -> None:
        """Зареждане на config."""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r") as f:
                    data = json.load(f)
                
                self.config = SecurityPolicyConfig.from_dict(data)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Грешка при зареждане на config: {e}")
    
    def save_config(self) -> None:
        """Запазване на config."""
        with open(self.config_path, "w") as f:
            json.dump(self.config.to_dict(), f, indent=2)
    
    def _log_audit(
        self,
        action: str,
        package_name: Optional[str] = None,
        package_version: Optional[str] = None,
        key_id: Optional[str] = None,
        result: str = "success",
        details: Optional[str] = None,
    ) -> None:
        """Записване в audit log."""
        if not self.config.audit_logging_enabled:
            return
        
        entry = AuditLogEntry(
            timestamp=datetime.utcnow().isoformat() + "Z",
            action=action,
            package_name=package_name,
            package_version=package_version,
            key_id=key_id,
            result=result,
            details=details,
        )
        
        # Append to file
        with open(self.audit_log_path, "a") as f:
            f.write(json.dumps(entry.to_dict()) + "\n")
        
        # Log to logger
        log_msg = f"[{action}] {result}"
        if package_name:
            log_msg += f" - {package_name}"
            if package_version:
                log_msg += f"@{package_version}"
        if details:
            log_msg += f": {details}"
        
        if result == "success":
            logger.info(log_msg)
        elif result == "warning":
            logger.warning(log_msg)
        else:
            logger.error(log_msg)
    
    # ==================== Trust Store Management ====================
    
    def add_trusted_key(
        self,
        key_id: str,
        public_key: str,
        trust_level: TrustLevel = TrustLevel.FULL,
        source: str = "manual",
        owner: Optional[str] = None,
        expires_in_days: Optional[int] = None,
    ) -> None:
        """
        Добавяне на доверен ключ.
        
        Args:
            key_id: Идентификатор на ключа
            public_key: Base64-encoded публичен ключ
            trust_level: Ниво на доверие
            source: Източник на ключа
            owner: Собственик на ключа
            expires_in_days: Срок на валидност в дни
        """
        expires_at = None
        if expires_in_days:
            expires = datetime.utcnow() + timedelta(days=expires_in_days)
            expires_at = expires.isoformat() + "Z"
        
        key_info = KeyInfo(
            key_id=key_id,
            public_key=public_key,
            trust_level=trust_level.value,
            added_at=datetime.utcnow().isoformat() + "Z",
            source=source,
            owner=owner,
            expires_at=expires_at,
        )
        
        self.trusted_keys[key_id] = key_info
        self._save_trust_store()
        
        self._log_audit(
            action="key_added",
            key_id=key_id,
            details=f"Trust level: {trust_level.value}, Source: {source}",
        )
    
    def remove_trusted_key(self, key_id: str) -> bool:
        """
        Премахване на доверен ключ.
        
        Args:
            key_id: Идентификатор на ключа
        
        Returns:
            True ако ключът е премахнат
        """
        if key_id in self.trusted_keys:
            del self.trusted_keys[key_id]
            self._save_trust_store()
            
            self._log_audit(
                action="key_removed",
                key_id=key_id,
            )
            return True
        
        return False
    
    def revoke_key(self, key_id: str, reason: Optional[str] = None) -> bool:
        """
        Revoke на ключ (маркиране като невалиден).
        
        Args:
            key_id: Идентификатор на ключа
            reason: Причина за revoke
        
        Returns:
            True ако ключът е revoked
        """
        if key_id in self.trusted_keys:
            self.trusted_keys[key_id].revoked = True
            self.trusted_keys[key_id].revoked_at = datetime.utcnow().isoformat() + "Z"
            self._save_trust_store()
            
            self._log_audit(
                action="key_revoked",
                key_id=key_id,
                details=reason,
            )
            return True
        
        return False
    
    def get_key_trust_level(self, public_key: str) -> TrustLevel:
        """
        Получаване на trust level за публичен ключ.
        
        Args:
            public_key: Base64-encoded публичен ключ
        
        Returns:
            Trust level
        """
        for key_info in self.trusted_keys.values():
            if key_info.public_key == public_key:
                if not key_info.is_valid():
                    return TrustLevel.NEVER
                return TrustLevel(key_info.trust_level)
        
        return TrustLevel.UNKNOWN
    
    def cleanup_expired_keys(self) -> int:
        """
        Почистване/revoke на изтекли ключове.
        
        Returns:
            Брой обработени ключове
        """
        if not self.config.auto_revoke_expired_keys:
            return 0
        
        count = 0
        now = datetime.utcnow()
        
        for key_id, key_info in self.trusted_keys.items():
            if key_info.expires_at and not key_info.revoked:
                expires = datetime.fromisoformat(key_info.expires_at.rstrip("Z"))
                if now > expires:
                    self.revoke_key(key_id, "Автоматичен revoke - изтекъл")
                    count += 1
        
        return count
    
    # ==================== Signature Verification ====================
    
    def verify_package_signature(
        self,
        package_path: Path,
        signature: Signature,
        package_name: Optional[str] = None,
        package_version: Optional[str] = None,
    ) -> bool:
        """
        Верификация на подпис на пакет според политиката.
        
        Args:
            package_path: Път до пакета
            signature: Обект Signature
            package_name: Име на пакета (за логове)
            package_version: Версия (за логове)
        
        Returns:
            True ако верификацията е успешна
        
        Raises:
            SignaturePolicyViolation: При нарушение на политиката
        """
        if self.config.signature_policy == SignaturePolicy.NONE:
            return True
        
        if not self.signing_system:
            if self.config.signature_policy == SignaturePolicy.ENFORCE:
                self._log_audit(
                    action="signature_verify",
                    package_name=package_name,
                    package_version=package_version,
                    result="error",
                    details="Signing system не е наличен",
                )
                raise SignaturePolicyViolation(
                    "Signing system не е конфигуриран, но политиката изисква подписи"
                )
            return True
        
        # Проверка на trust level
        trust_level = self.get_key_trust_level(signature.public_key)
        
        if trust_level == TrustLevel.NEVER:
            self._log_audit(
                action="signature_verify",
                package_name=package_name,
                package_version=package_version,
                result="error",
                details="Ключът е revoked или маркиран като недоверен",
            )
            
            if self.config.signature_policy == SignaturePolicy.ENFORCE:
                raise SignaturePolicyViolation(
                    "Пакетът е подписан с недоверен ключ"
                )
            return False
        
        if trust_level == TrustLevel.UNKNOWN and not self.config.allow_untrusted_keys:
            self._log_audit(
                action="signature_verify",
                package_name=package_name,
                package_version=package_version,
                result="error",
                details="Непознат ключ и политиката не позволява такива",
            )
            
            if self.config.signature_policy == SignaturePolicy.ENFORCE:
                raise SignaturePolicyViolation(
                    "Пакетът е подписан с непознат ключ"
                )
            return False
        
        # Верификация на самия подпис
        try:
            is_valid = self.signing_system.verify_package(package_path, signature)
        except Exception as e:
            self._log_audit(
                action="signature_verify",
                package_name=package_name,
                package_version=package_version,
                result="error",
                details=str(e),
            )
            
            if self.config.signature_policy == SignaturePolicy.ENFORCE:
                raise SignaturePolicyViolation(f"Грешка при верификация: {e}")
            return False
        
        if not is_valid:
            self._log_audit(
                action="signature_verify",
                package_name=package_name,
                package_version=package_version,
                result="error",
                details="Невалиден подпис",
            )
            
            if self.config.quarantine_on_failure:
                self.quarantine_package(
                    package_name or "unknown",
                    package_version or "unknown",
                    QuarantineReason.SIGNATURE_INVALID,
                    "Подписът не може да бъде верифициран",
                )
            
            if self.config.signature_policy == SignaturePolicy.ENFORCE:
                raise SignaturePolicyViolation("Невалиден подпис на пакета")
            
            print(f"⚠️  Предупреждение: Невалиден подпис за {package_name}@{package_version}")
            return False
        
        self._log_audit(
            action="signature_verify",
            package_name=package_name,
            package_version=package_version,
            result="success",
            details=f"Trust level: {trust_level.value}",
        )
        
        return True
    
    def check_package_allowed(
        self,
        package_name: str,
        package_version: str,
        signature: Optional[Signature] = None,
    ) -> bool:
        """
        Проверка дали пакет е позволен според политиките.
        
        Args:
            package_name: Име на пакета
            package_version: Версия
            signature: Подпис (ако има)
        
        Returns:
            True ако пакетът е позволен
        """
        # Проверка за карантина
        pkg_key = f"{package_name}@{package_version}"
        if pkg_key in self.quarantined_packages:
            quarantine_info = self.quarantined_packages[pkg_key]
            if not quarantine_info.released_at:
                self._log_audit(
                    action="package_check",
                    package_name=package_name,
                    package_version=package_version,
                    result="blocked",
                    details=f"Пакетът е в карантина: {quarantine_info.reason}",
                )
                return False
        
        # Проверка за подпис
        if self.config.signature_policy == SignaturePolicy.ENFORCE:
            if not signature:
                self._log_audit(
                    action="package_check",
                    package_name=package_name,
                    package_version=package_version,
                    result="blocked",
                    details="Липсва подпис, но политиката изисква такъв",
                )
                return False
        
        return True
    
    # ==================== Quarantine Management ====================
    
    def quarantine_package(
        self,
        package_name: str,
        package_version: str,
        reason: QuarantineReason,
        details: Optional[str] = None,
    ) -> None:
        """
        Поставяне на пакет в карантина.
        
        Args:
            package_name: Име на пакета
            package_version: Версия
            reason: Причина
            details: Допълнителни детайли
        """
        pkg_key = f"{package_name}@{package_version}"
        
        quarantine_info = QuarantinedPackage(
            name=package_name,
            version=package_version,
            reason=reason.value,
            quarantined_at=datetime.utcnow().isoformat() + "Z",
            details=details,
        )
        
        self.quarantined_packages[pkg_key] = quarantine_info
        self._save_quarantine()
        
        self._log_audit(
            action="package_quarantined",
            package_name=package_name,
            package_version=package_version,
            result="warning",
            details=f"Причина: {reason.value}. {details or ''}",
        )
    
    def release_from_quarantine(
        self,
        package_name: str,
        package_version: str,
    ) -> bool:
        """
        Освобождаване на пакет от карантина.
        
        Args:
            package_name: Име на пакета
            package_version: Версия
        
        Returns:
            True ако пакетът е освободен
        """
        pkg_key = f"{package_name}@{package_version}"
        
        if pkg_key in self.quarantined_packages:
            self.quarantined_packages[pkg_key].released_at = \
                datetime.utcnow().isoformat() + "Z"
            self._save_quarantine()
            
            self._log_audit(
                action="package_released",
                package_name=package_name,
                package_version=package_version,
            )
            return True
        
        return False
    
    def is_quarantined(self, package_name: str, package_version: str) -> bool:
        """
        Проверка дали пакет е в карантина.
        
        Args:
            package_name: Име на пакета
            package_version: Версия
        
        Returns:
            True ако е в карантина
        """
        pkg_key = f"{package_name}@{package_version}"
        
        if pkg_key in self.quarantined_packages:
            quarantine_info = self.quarantined_packages[pkg_key]
            return quarantine_info.released_at is None
        
        return False
    
    def get_quarantined_packages(self) -> List[QuarantinedPackage]:
        """
        Списък на пакети в карантина.
        
        Returns:
            Списък от QuarantinedPackage
        """
        return [
            pkg for pkg in self.quarantined_packages.values()
            if pkg.released_at is None
        ]
    
    # ==================== Audit Log ====================
    
    def get_audit_log(
        self,
        limit: int = 100,
        package_name: Optional[str] = None,
        action: Optional[str] = None,
    ) -> List[AuditLogEntry]:
        """
        Извличане на записи от audit log.
        
        Args:
            limit: Максимален брой записи
            package_name: Филтър по име на пакет
            action: Филтър по действие
        
        Returns:
            Списък от AuditLogEntry
        """
        entries = []
        
        if not self.audit_log_path.exists():
            return entries
        
        with open(self.audit_log_path, "r") as f:
            for line in f:
                if not line.strip():
                    continue
                
                try:
                    data = json.loads(line)
                    entry = AuditLogEntry.from_dict(data)
                    
                    # Филтриране
                    if package_name and entry.package_name != package_name:
                        continue
                    if action and entry.action != action:
                        continue
                    
                    entries.append(entry)
                except json.JSONDecodeError:
                    continue
        
        # Връщане на последните записи
        return entries[-limit:]
    
    def clear_audit_log(self) -> None:
        """Изчистване на audit log."""
        if self.audit_log_path.exists():
            self.audit_log_path.unlink()
        
        self._log_audit(
            action="audit_log_cleared",
            details="Audit log изчистен",
        )
    
    # ==================== Code Analysis ====================
    
    def check_suspicious_patterns(
        self,
        code: str,
        package_name: Optional[str] = None,
    ) -> List[str]:
        """
        Проверка за съмнителни паттерни в код.
        
        Args:
            code: Код за проверка
            package_name: Име на пакета
        
        Returns:
            Списък от намерени съмнителни паттерни
        """
        found_patterns = []
        
        # Вградени опасни паттерни
        dangerous_patterns = [
            ("eval", "Използване на eval()"),
            ("exec", "Използване на exec()"),
            ("__import__", "Динамичен import"),
            ("subprocess", "Изпълнение на subprocess"),
            ("os.system", "Изпълнение на shell команда"),
            ("open(", "Достъп до файлова система"),
        ]
        
        # Добавяне на потребителски паттерни
        for pattern in self.config.suspicious_patterns:
            dangerous_patterns.append((pattern, f"Потребителски паттерн: {pattern}"))
        
        for pattern, description in dangerous_patterns:
            if pattern in code:
                found_patterns.append(description)
        
        if found_patterns and package_name:
            self._log_audit(
                action="suspicious_code",
                package_name=package_name,
                result="warning",
                details=f"Намерени {len(found_patterns)} съмнителни паттерна",
            )
        
        return found_patterns


def create_security_manager(
    manifest: Optional[Dict[str, Any]] = None,
    config: Optional[SecurityPolicyConfig] = None,
) -> SecurityManager:
    """
    Създаване на security manager от manifest или config.
    
    Args:
        manifest: zpm.toml manifest данни
        config: SecurityPolicyConfig обект
    
    Returns:
        Конфигуриран SecurityManager
    """
    if config is None and manifest:
        # Извличане на config от manifest
        zpm_config = manifest.get("zpm", {})
        security_config = manifest.get("zpm.security", {})
        
        # Определяне на signature policy
        signatures_enabled = zpm_config.get("signatures_enabled", True)
        if not signatures_enabled:
            sig_policy = SignaturePolicy.NONE
        elif security_config.get("enforce_signatures", False):
            sig_policy = SignaturePolicy.ENFORCE
        else:
            sig_policy = SignaturePolicy.WARN
        
        config = SecurityPolicyConfig(
            signature_policy=sig_policy,
            require_hash_verification=zpm_config.get("hashes_enabled", True),
            allow_untrusted_keys=security_config.get("allow_untrusted_keys", True),
            quarantine_on_failure=security_config.get("quarantine_on_failure", False),
            audit_logging_enabled=security_config.get("audit_logging", True),
        )
    
    return SecurityManager(config=config)

