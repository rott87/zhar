#!/usr/bin/env python3
"""
Тестове за ZPM Security Policies.
"""
import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime, timedelta

from zpm.security_policies import (
    SecurityManager,
    SecurityPolicyConfig,
    SignaturePolicy,
    TrustLevel,
    QuarantineReason,
    KeyInfo,
    QuarantinedPackage,
    AuditLogEntry,
    create_security_manager,
)


class TestSignaturePolicy:
    """Тестове за SignaturePolicy enum."""
    
    def test_enum_values(self):
        """Тест за стойности на enum."""
        assert SignaturePolicy.ENFORCE.value == "enforce"
        assert SignaturePolicy.WARN.value == "warn"
        assert SignaturePolicy.NONE.value == "none"


class TestTrustLevel:
    """Тестове за TrustLevel enum."""
    
    def test_enum_values(self):
        """Тест за стойности на enum."""
        assert TrustLevel.ULTIMATE.value == "ultimate"
        assert TrustLevel.FULL.value == "full"
        assert TrustLevel.MARGINAL.value == "marginal"
        assert TrustLevel.UNKNOWN.value == "unknown"
        assert TrustLevel.NEVER.value == "never"


class TestSecurityPolicyConfig:
    """Тестове за SecurityPolicyConfig."""
    
    def test_default_config(self):
        """Тест за default config."""
        config = SecurityPolicyConfig()
        
        assert config.signature_policy == SignaturePolicy.WARN
        assert config.require_hash_verification is True
        assert config.allow_untrusted_keys is True
        assert config.quarantine_on_failure is False
        assert config.audit_logging_enabled is True
    
    def test_from_dict(self):
        """Тест за създаване от dictionary."""
        data = {
            "signature_policy": "enforce",
            "require_hash_verification": False,
            "allow_untrusted_keys": False,
            "quarantine_on_failure": True,
        }
        
        config = SecurityPolicyConfig.from_dict(data)
        
        assert config.signature_policy == SignaturePolicy.ENFORCE
        assert config.require_hash_verification is False
        assert config.allow_untrusted_keys is False
        assert config.quarantine_on_failure is True
    
    def test_to_dict(self):
        """Тест за конвертиране към dictionary."""
        config = SecurityPolicyConfig(
            signature_policy=SignaturePolicy.ENFORCE,
            require_hash_verification=True,
        )
        
        data = config.to_dict()
        
        assert data["signature_policy"] == "enforce"
        assert data["require_hash_verification"] is True


class TestKeyInfo:
    """Тестове за KeyInfo."""
    
    def test_from_dict(self):
        """Тест за създаване от dictionary."""
        data = {
            "key_id": "key-123",
            "public_key": "base64-encoded-key",
            "trust_level": "full",
            "added_at": "2024-01-01T00:00:00Z",
            "source": "registry",
            "owner": "John Doe",
        }
        
        key_info = KeyInfo.from_dict(data)
        
        assert key_info.key_id == "key-123"
        assert key_info.public_key == "base64-encoded-key"
        assert key_info.trust_level == "full"
        assert key_info.source == "registry"
        assert key_info.owner == "John Doe"
    
    def test_is_valid_not_revoked(self):
        """Тест за валиден (не revoked) ключ."""
        key_info = KeyInfo(
            key_id="key-1",
            public_key="key",
            trust_level="full",
            added_at="2024-01-01T00:00:00Z",
            revoked=False,
        )
        
        assert key_info.is_valid() is True
    
    def test_is_valid_revoked(self):
        """Тест за revoked ключ."""
        key_info = KeyInfo(
            key_id="key-1",
            public_key="key",
            trust_level="full",
            added_at="2024-01-01T00:00:00Z",
            revoked=True,
        )
        
        assert key_info.is_valid() is False
    
    def test_is_valid_expired(self):
        """Тест за изтекъл ключ."""
        yesterday = (datetime.utcnow() - timedelta(days=1)).isoformat() + "Z"
        
        key_info = KeyInfo(
            key_id="key-1",
            public_key="key",
            trust_level="full",
            added_at="2024-01-01T00:00:00Z",
            expires_at=yesterday,
        )
        
        assert key_info.is_valid() is False


class TestQuarantinedPackage:
    """Тестове за QuarantinedPackage."""
    
    def test_from_dict(self):
        """Тест за създаване от dictionary."""
        data = {
            "name": "bad-package",
            "version": "1.0.0",
            "reason": "signature_invalid",
            "quarantined_at": "2024-01-01T00:00:00Z",
            "details": "Invalid signature detected",
        }
        
        pkg = QuarantinedPackage.from_dict(data)
        
        assert pkg.name == "bad-package"
        assert pkg.version == "1.0.0"
        assert pkg.reason == "signature_invalid"
        assert pkg.details == "Invalid signature detected"
        assert pkg.released_at is None


class TestSecurityManager:
    """Тестове за SecurityManager."""
    
    @pytest.fixture
    def security_manager(self):
        """Създаване на SecurityManager с временна директория."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = SecurityPolicyConfig(
                signature_policy=SignaturePolicy.WARN,
                audit_logging_enabled=True,
            )
            manager = SecurityManager(
                config=config,
                security_dir=Path(tmpdir),
            )
            yield manager
    
    def test_add_trusted_key(self, security_manager):
        """Тест за добавяне на доверен ключ."""
        security_manager.add_trusted_key(
            key_id="test-key",
            public_key="base64-key",
            trust_level=TrustLevel.FULL,
            source="manual",
        )
        
        assert "test-key" in security_manager.trusted_keys
        key_info = security_manager.trusted_keys["test-key"]
        assert key_info.public_key == "base64-key"
        assert key_info.trust_level == "full"
    
    def test_remove_trusted_key(self, security_manager):
        """Тест за премахване на доверен ключ."""
        security_manager.add_trusted_key(
            key_id="key-to-remove",
            public_key="key",
            trust_level=TrustLevel.FULL,
        )
        
        result = security_manager.remove_trusted_key("key-to-remove")
        
        assert result is True
        assert "key-to-remove" not in security_manager.trusted_keys
    
    def test_revoke_key(self, security_manager):
        """Тест за revoke на ключ."""
        security_manager.add_trusted_key(
            key_id="key-to-revoke",
            public_key="key",
            trust_level=TrustLevel.FULL,
        )
        
        result = security_manager.revoke_key("key-to-revoke", "Compromised")
        
        assert result is True
        assert security_manager.trusted_keys["key-to-revoke"].revoked is True
    
    def test_get_key_trust_level_unknown(self, security_manager):
        """Тест за trust level на непознат ключ."""
        level = security_manager.get_key_trust_level("unknown-key")
        
        assert level == TrustLevel.UNKNOWN
    
    def test_get_key_trust_level_known(self, security_manager):
        """Тест за trust level на познат ключ."""
        security_manager.add_trusted_key(
            key_id="known-key",
            public_key="my-public-key",
            trust_level=TrustLevel.FULL,
        )
        
        level = security_manager.get_key_trust_level("my-public-key")
        
        assert level == TrustLevel.FULL
    
    def test_quarantine_package(self, security_manager):
        """Тест за поставяне в карантина."""
        security_manager.quarantine_package(
            package_name="bad-pkg",
            package_version="1.0.0",
            reason=QuarantineReason.SIGNATURE_INVALID,
            details="Test quarantine",
        )
        
        assert security_manager.is_quarantined("bad-pkg", "1.0.0") is True
    
    def test_release_from_quarantine(self, security_manager):
        """Тест за освобождаване от карантина."""
        security_manager.quarantine_package(
            package_name="pkg",
            package_version="1.0.0",
            reason=QuarantineReason.VULNERABILITY,
        )
        
        security_manager.release_from_quarantine("pkg", "1.0.0")
        
        assert security_manager.is_quarantined("pkg", "1.0.0") is False
    
    def test_check_package_allowed_quarantined(self, security_manager):
        """Тест за проверка на пакет в карантина."""
        security_manager.quarantine_package(
            package_name="blocked",
            package_version="1.0.0",
            reason=QuarantineReason.SUSPICIOUS_CODE,
        )
        
        allowed = security_manager.check_package_allowed("blocked", "1.0.0")
        
        assert allowed is False
    
    def test_check_suspicious_patterns(self, security_manager):
        """Тест за проверка на съмнителни паттерни."""
        code = """
        нека резултат = eval("2 + 2")
        import os
        os.system("rm -rf /")
        """
        
        patterns = security_manager.check_suspicious_patterns(code)
        
        assert len(patterns) > 0
        assert any("eval" in p for p in patterns)
        # os.system е в кода, ще намери "os.system"
        assert any("shell команда" in p.lower() or "os.system" in p.lower() for p in patterns)
    
    def test_audit_log(self, security_manager):
        """Тест за audit log."""
        security_manager.add_trusted_key(
            key_id="audit-test-key",
            public_key="key",
            trust_level=TrustLevel.FULL,
        )
        
        entries = security_manager.get_audit_log()
        
        assert len(entries) > 0
        assert any(e.action == "key_added" for e in entries)


class TestCreateSecurityManager:
    """Тестове за create_security_manager."""
    
    def test_create_from_manifest(self):
        """Тест за създаване от manifest."""
        manifest = {
            "zpm": {
                "signatures_enabled": True,
                "hashes_enabled": True,
            },
            "zpm.security": {
                "enforce_signatures": True,
                "allow_untrusted_keys": False,
            },
        }
        
        with tempfile.TemporaryDirectory():
            manager = create_security_manager(manifest)
            
            assert manager.config.signature_policy == SignaturePolicy.ENFORCE
            assert manager.config.allow_untrusted_keys is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

