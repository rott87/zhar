#!/usr/bin/env python3
"""
Тестове за ZPM Registry Client.
"""
import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from zpm.registry_client import (
    RegistryClient,
    RegistryConfig,
    RegistryCompatibility,
    PackageInfo,
    RegistryError,
    PackageNotFoundError,
    VersionNotFoundError,
    create_registry_client,
)


class TestRegistryConfig:
    """Тестове за RegistryConfig."""
    
    def test_default_config(self):
        """Тест за default config."""
        config = RegistryConfig()
        
        assert config.primary_url == "https://registry.zhar.bg"
        assert "https://mirror.vi-lab.eu/zpm" in config.mirrors
        assert config.cache_ttl_seconds == 3600
        assert config.verify_ssl is True
    
    def test_from_dict(self):
        """Тест за създаване от dictionary."""
        data = {
            "primary": "https://custom.registry.com",
            "mirrors": ["https://mirror1.com", "https://mirror2.com"],
            "fallback": "file://./local",
            "timeout": 60,
        }
        
        config = RegistryConfig.from_dict(data)
        
        assert config.primary_url == "https://custom.registry.com"
        assert len(config.mirrors) == 2
        assert config.fallback_local == "file://./local"
        assert config.timeout == 60
    
    def test_to_dict(self):
        """Тест за конвертиране към dictionary."""
        config = RegistryConfig(
            primary_url="https://test.com",
            mirrors=["https://mirror.com"],
        )
        
        data = config.to_dict()
        
        assert data["primary"] == "https://test.com"
        assert data["mirrors"] == ["https://mirror.com"]
    
    def test_get_all_urls(self):
        """Тест за get_all_urls."""
        config = RegistryConfig(
            primary_url="https://primary.com",
            mirrors=["https://mirror1.com", "https://mirror2.com"],
            fallback_local="file://./local",
        )
        
        urls = config.get_all_urls()
        
        assert urls[0] == "https://primary.com"
        assert urls[1] == "https://mirror1.com"
        assert urls[2] == "https://mirror2.com"
        assert urls[3] == "file://./local"


class TestRegistryCompatibility:
    """Тестове за RegistryCompatibility."""
    
    def test_from_dict(self):
        """Тест за създаване от dictionary."""
        data = {
            "protocol_version": "2",
            "min_client_version": "2.0.0",
            "recommended_client_version": "3.0.0",
            "features": ["signing", "tarball"],
            "deprecated_features": ["legacy_format"],
        }
        
        compat = RegistryCompatibility.from_dict(data)
        
        assert compat.protocol_version == "2"
        assert compat.min_client_version == "2.0.0"
        assert compat.recommended_client_version == "3.0.0"
        assert "signing" in compat.features
        assert "legacy_format" in compat.deprecated_features


class TestPackageInfo:
    """Тестове за PackageInfo."""
    
    def test_from_dict(self):
        """Тест за създаване от dictionary."""
        data = {
            "name": "test-package",
            "version": "1.2.3",
            "description": "Test description",
            "authors": ["Author 1", "Author 2"],
            "license": "MIT",
            "dependencies": {"dep1": "^1.0.0"},
            "hash": "abc123",
        }
        
        info = PackageInfo.from_dict(data)
        
        assert info.name == "test-package"
        assert info.version == "1.2.3"
        assert info.description == "Test description"
        assert len(info.authors) == 2
        assert info.license == "MIT"
        assert "dep1" in info.dependencies
        assert info.hash == "abc123"
    
    def test_to_dict(self):
        """Тест за конвертиране към dictionary."""
        info = PackageInfo(
            name="my-package",
            version="2.0.0",
            description="My package",
            authors=["Me"],
            license="Apache-2.0",
        )
        
        data = info.to_dict()
        
        assert data["name"] == "my-package"
        assert data["version"] == "2.0.0"
        assert data["license"] == "Apache-2.0"


class TestRegistryClient:
    """Тестове за RegistryClient."""
    
    @pytest.fixture
    def mock_requests(self):
        """Mock за requests модула."""
        with patch("zpm.registry_client.requests") as mock:
            # Mock Session
            mock_session = MagicMock()
            mock.Session.return_value = mock_session
            yield mock, mock_session
    
    def test_health_check_success(self, mock_requests):
        """Тест за успешен health check."""
        mock, mock_session = mock_requests
        
        # Setup response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_session.request.return_value = mock_response
        
        client = RegistryClient()
        result = client.health_check()
        
        assert result is True
    
    def test_health_check_failure(self, mock_requests):
        """Тест за неуспешен health check."""
        mock, mock_session = mock_requests
        
        # Setup response
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_session.request.return_value = mock_response
        
        client = RegistryClient()
        result = client.health_check()
        
        assert result is False


class TestCreateRegistryClient:
    """Тестове за create_registry_client."""
    
    def test_create_with_manifest(self):
        """Тест за създаване от manifest."""
        manifest = {
            "zpm.sources": {
                "registry": {"url": "https://custom.registry.com"},
            },
            "zpm.mirrors": {
                "primary": "https://custom.registry.com",
                "mirror1": "https://custom.mirror.com",
            },
        }
        
        # Should not raise
        with patch("zpm.registry_client.requests"):
            client = create_registry_client(manifest)
            assert client is not None
    
    def test_create_with_config(self):
        """Тест за създаване с config."""
        config = RegistryConfig(primary_url="https://test.com")
        
        with patch("zpm.registry_client.requests"):
            client = create_registry_client(config=config)
            assert client.config.primary_url == "https://test.com"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

