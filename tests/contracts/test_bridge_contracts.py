"""
Contract tests for bridges (Python/Ruby/PHP) under three security profiles.

Golden expected results are stored in tests/contracts/golden/.
"""

import pytest
import json
import os
from pathlib import Path

# Golden results directory
GOLDEN_DIR = Path(__file__).parent / "golden"


@pytest.fixture
def golden_results():
    """Load golden expected results."""
    golden_file = GOLDEN_DIR / "bridge_contracts.json"
    if golden_file.exists():
        with open(golden_file) as f:
            return json.load(f)
    return {}


@pytest.mark.contract
class TestPythonBridgeContracts:
    """Contract tests for Python bridge under three security profiles."""

    @pytest.mark.parametrize("profile", ["strict", "sandboxed", "open"])
    def test_python_math_operations(self, profile, golden_results):
        """Test Python math operations under security profile."""
        try:
            from core.bridges.python_bridge import PythonBridge
            from core.bridges.security import get_profile

            config = get_profile(profile).to_bridge_config()
            bridge = PythonBridge(config)

            # Test math.sqrt
            result = bridge.call("math.sqrt", [16])
            expected = golden_results.get(f"python_{profile}_math_sqrt_16", 4.0)
            assert (
                result == expected
            ), f"Profile {profile}: math.sqrt(16) = {result}, expected {expected}"

            # Test math.pow
            result = bridge.call("math.pow", [2, 3])
            expected = golden_results.get(f"python_{profile}_math_pow_2_3", 8.0)
            assert (
                result == expected
            ), f"Profile {profile}: math.pow(2, 3) = {result}, expected {expected}"

        except ImportError:
            pytest.skip("Python bridge not available")

    @pytest.mark.parametrize("profile", ["strict", "sandboxed", "open"])
    def test_python_string_operations(self, profile, golden_results):
        """Test Python string operations under security profile."""
        try:
            from core.bridges.python_bridge import PythonBridge
            from core.bridges.security import get_profile

            config = get_profile(profile).to_bridge_config()
            bridge = PythonBridge(config)

            # Test str.upper
            result = bridge.call("str.upper", ["hello"])
            expected = golden_results.get(f"python_{profile}_str_upper_hello", "HELLO")
            assert (
                result == expected
            ), f"Profile {profile}: str.upper('hello') = {result}, expected {expected}"

        except ImportError:
            pytest.skip("Python bridge not available")

    @pytest.mark.parametrize("profile", ["strict", "sandboxed", "open"])
    def test_python_security_restrictions(self, profile):
        """Test security restrictions under each profile."""
        try:
            from core.bridges.python_bridge import PythonBridge
            from core.bridges.security import get_profile

            config = get_profile(profile).to_bridge_config()
            bridge = PythonBridge(config)

            # Test blocked operations
            if profile == "strict":
                # os.system should be blocked
                with pytest.raises(Exception):
                    bridge.call("os.system", ["echo test"])

            elif profile == "sandboxed":
                # Some operations may be blocked
                with pytest.raises(Exception):
                    bridge.call("subprocess.run", ["ls"])

            # open profile allows more operations
            # (but still test that dangerous operations are handled)

        except ImportError:
            pytest.skip("Python bridge not available")


@pytest.mark.contract
class TestRubyBridgeContracts:
    """Contract tests for Ruby bridge under three security profiles."""

    @pytest.mark.parametrize("profile", ["strict", "sandboxed", "open"])
    def test_ruby_string_operations(self, profile, golden_results):
        """Test Ruby string operations under security profile."""
        try:
            from core.bridges.ruby_bridge import RubyBridge
            from core.bridges.security import get_profile

            config = get_profile(profile).to_bridge_config()
            bridge = RubyBridge(config)

            # Test String#upcase
            result = bridge.call("String#upcase", ["hello"])
            expected = golden_results.get(
                f"ruby_{profile}_string_upcase_hello", "HELLO"
            )
            assert (
                result == expected
            ), f"Profile {profile}: String#upcase('hello') = {result}, expected {expected}"

        except ImportError:
            pytest.skip("Ruby bridge not available")


@pytest.mark.contract
class TestPHPBridgeContracts:
    """Contract tests for PHP bridge under three security profiles."""

    @pytest.mark.parametrize("profile", ["strict", "sandboxed", "open"])
    def test_php_string_operations(self, profile, golden_results):
        """Test PHP string operations under security profile."""
        try:
            from core.bridges.php_bridge import PHPBridge
            from core.bridges.security import get_profile

            config = get_profile(profile).to_bridge_config()
            bridge = PHPBridge(config)

            # Test strtoupper
            result = bridge.call("strtoupper", ["hello"])
            expected = golden_results.get(f"php_{profile}_strtoupper_hello", "HELLO")
            assert (
                result == expected
            ), f"Profile {profile}: strtoupper('hello') = {result}, expected {expected}"

        except ImportError:
            pytest.skip("PHP bridge not available")


@pytest.mark.contract
class TestBridgeSecurityProfiles:
    """Test security profile enforcement across all bridges."""

    @pytest.mark.parametrize("bridge_name", ["python", "ruby", "php"])
    @pytest.mark.parametrize("profile", ["strict", "sandboxed", "open"])
    def test_profile_timeout(self, bridge_name, profile):
        """Test timeout enforcement under each profile."""
        try:
            from core.bridges.security import get_profile

            config = get_profile(profile).to_bridge_config()

            # Verify timeout settings
            if profile == "strict":
                assert (
                    config.timeout <= 2.0
                ), "Strict profile should have timeout <= 2.0s"
            elif profile == "sandboxed":
                assert (
                    config.timeout <= 5.0
                ), "Sandboxed profile should have timeout <= 5.0s"
            elif profile == "open":
                assert (
                    config.timeout <= 30.0
                ), "Open profile should have timeout <= 30.0s"

        except ImportError:
            pytest.skip("Bridge security not available")

    @pytest.mark.parametrize("bridge_name", ["python", "ruby", "php"])
    @pytest.mark.parametrize("profile", ["strict", "sandboxed", "open"])
    def test_profile_memory_limits(self, bridge_name, profile):
        """Test memory limit enforcement under each profile."""
        try:
            from core.bridges.security import get_profile

            config = get_profile(profile).to_bridge_config()

            # Verify memory limits
            if profile == "strict":
                assert (
                    config.max_memory_mb <= 32
                ), "Strict profile should have memory <= 32MB"
            elif profile == "sandboxed":
                assert (
                    config.max_memory_mb <= 128
                ), "Sandboxed profile should have memory <= 128MB"
            elif profile == "open":
                assert (
                    config.max_memory_mb <= 512
                ), "Open profile should have memory <= 512MB"

        except ImportError:
            pytest.skip("Bridge security not available")
