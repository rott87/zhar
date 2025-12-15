#!/usr/bin/env python3
"""
Smoke tests за Playground v3 контейнер.

Тества:
- HTTP health check
- Run API с sample код
- Fmt API
- Errors handling
"""

import pytest
import requests
import time
from typing import Dict, Any


# Playground URL (може да се override с environment variable)
PLAYGROUND_URL = "http://localhost:1001"
PLAYGROUND_TIMEOUT = 5  # секунди


def wait_for_playground(url: str, timeout: int = 30) -> bool:
    """Изчаква playground да стане достъпен."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(f"{url}/api/status", timeout=2)
            if response.status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    return False


@pytest.fixture(scope="module")
def playground_available():
    """Проверява дали playground е достъпен."""
    if not wait_for_playground(PLAYGROUND_URL, timeout=PLAYGROUND_TIMEOUT):
        pytest.skip(f"Playground не е достъпен на {PLAYGROUND_URL}")


class TestPlaygroundHealth:
    """Health check тестове."""

    def test_health_endpoint(self, playground_available):
        """Тест на /api/status endpoint."""
        response = requests.get(f"{PLAYGROUND_URL}/api/status", timeout=5)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["status"] == "online", f"Expected 'online', got '{data.get('status')}'"
        assert "version" in data, "Missing 'version' in response"
        assert "features" in data, "Missing 'features' in response"

    def test_root_endpoint(self, playground_available):
        """Тест на root endpoint (HTML)."""
        response = requests.get(f"{PLAYGROUND_URL}/", timeout=5)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert "text/html" in response.headers.get("Content-Type", ""), "Expected HTML content"


class TestPlaygroundRun:
    """Run API тестове."""

    def test_run_hello_world(self, playground_available):
        """Тест на run API с Hello World."""
        code = 'печат("Здравей, свят!")'
        
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            json={"code": code},
            timeout=10
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["success"] is True, f"Expected success=True, got {data.get('success')}"
        assert "Здравей, свят!" in data.get("output", ""), "Expected output to contain greeting"

    def test_run_math(self, playground_available):
        """Тест на run API с математика."""
        code = """
нека a = 10
нека b = 5
печат(a + b)
"""
        
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            json={"code": code},
            timeout=10
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "15" in data.get("output", ""), "Expected output to contain '15'"

    def test_run_with_error(self, playground_available):
        """Тест на run API с синтактична грешка."""
        code = "нека x = "  # Непълна команда
        
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            json={"code": code},
            timeout=10
        )
        
        assert response.status_code == 200
        data = response.json()
        # Може да е success=False или да има error
        assert "error" in data or data.get("success") is False, "Expected error for invalid code"


class TestPlaygroundFormat:
    """Format API тестове."""

    def test_format_basic(self, playground_available):
        """Тест на format API."""
        code = "нека x=10\nпечат(x)"
        
        response = requests.post(
            f"{PLAYGROUND_URL}/api/fmt",
            json={"code": code},
            timeout=10
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True, f"Expected success=True, got {data.get('success')}"
        assert "formatted" in data, "Missing 'formatted' in response"
        assert len(data["formatted"]) > 0, "Formatted code should not be empty"


class TestPlaygroundErrors:
    """Error handling тестове."""

    def test_invalid_json(self, playground_available):
        """Тест на invalid JSON request."""
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            data="invalid json",
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        # Може да е 400 или 500, но не трябва да crash-ва
        assert response.status_code in [400, 500], f"Expected 400 or 500, got {response.status_code}"

    def test_missing_code(self, playground_available):
        """Тест на missing code parameter."""
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            json={},
            timeout=5
        )
        
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        data = response.json()
        assert "error" in data or "No code provided" in str(data), "Expected error message"


class TestPlaygroundZPMDemo:
    """ZPM package demo тестове."""

    def test_zpm_import_example(self, playground_available):
        """Тест на ZPM import пример."""
        # Минимален пример за импорт на модул
        code = """
# ZPM package demo - импорт на модул
импортирай мат от std

нека резултат = мат.абсолютна_стойност(-5)
печат("Абсолютна стойност: " + резултат)
"""
        
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            json={"code": code},
            timeout=10
        )
        
        assert response.status_code == 200
        data = response.json()
        # Може да работи или да има error (зависи от поддръжката на imports)
        # Важното е че не crash-ва
        assert "error" in data or data.get("success") is not None

    def test_zpm_package_structure(self, playground_available):
        """Тест на ZPM package структура."""
        # Пример за package структура
        code = """
# ZPM package demo - package структура
# zpm.toml:
# [package]
# name = "my-package"
# version = "1.0.0"

функция здравей() {
    печат("Здравей от ZPM пакет!")
}

здравей()
"""
        
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            json={"code": code},
            timeout=10
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is not None, "Should return success status"


@pytest.mark.parametrize("endpoint", [
    "/api/status",
    "/api/examples",
])
def test_get_endpoints(playground_available, endpoint):
    """Тест на GET endpoints."""
    response = requests.get(f"{PLAYGROUND_URL}{endpoint}", timeout=5)
    assert response.status_code == 200, f"Endpoint {endpoint} should return 200"


if __name__ == "__main__":
    # Позволява ръчно изпълнение
    print("🧪 Running Playground smoke tests...")
    print(f"📍 Playground URL: {PLAYGROUND_URL}")
    print()
    
    # Проверка на health
    try:
        response = requests.get(f"{PLAYGROUND_URL}/api/status", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Status: {response.json().get('status')}")
            print(f"   Version: {response.json().get('version')}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
    
    # Тест на run
    try:
        response = requests.post(
            f"{PLAYGROUND_URL}/api/run",
            json={"code": 'печат("Тест")'},
            timeout=10
        )
        if response.status_code == 200 and response.json().get("success"):
            print("✅ Run API test passed")
        else:
            print(f"❌ Run API test failed: {response.json()}")
    except Exception as e:
        print(f"❌ Run API test failed: {e}")
    
    print()
    print("За пълни тестове изпълни: pytest tests/playground/test_playground_smoke.py -v")

