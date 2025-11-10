"""
API contracts for std/math module (doc-tests).

Tests API contracts for std/math module to ensure compatibility.
"""
import pytest
from typing import Any, Dict


@pytest.mark.contract
class TestStdMathAPI:
    """API contract tests for std/math module."""
    
    def test_sqrt_api(self):
        """
        Test sqrt API contract.
        
        API: sqrt(x: float) -> float
        - Input: non-negative float
        - Output: square root of input
        - Error: ValueError if input < 0
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.sqrt(16.0)
            assert result == 4.0, f"Expected 4.0, got {result}"
            
            # Test error case
            try:
                math.sqrt(-1.0)
                pytest.fail("Expected ValueError for negative input")
            except ValueError:
                pass
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_sqrt_vector_api(self):
        """
        Test sqrt_vector API contract.
        
        API: sqrt_vector(values: List[float]) -> List[float]
        - Input: list of non-negative floats
        - Output: list of square roots
        - Error: ValueError if any input < 0
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.sqrt_vector([16.0, 25.0, 36.0])
            assert result == [4.0, 5.0, 6.0], f"Expected [4.0, 5.0, 6.0], got {result}"
            
            # Test error case
            try:
                math.sqrt_vector([16.0, -1.0, 36.0])
                pytest.fail("Expected ValueError for negative input")
            except ValueError:
                pass
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_sin_api(self):
        """
        Test sin API contract.
        
        API: sin(x: float) -> float
        - Input: float (angle in radians)
        - Output: sine of input
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.sin(0.0)
            assert abs(result) < 1e-10, f"Expected ~0.0, got {result}"
            
            result = math.sin(3.141592653589793 / 2)  # π/2
            assert abs(result - 1.0) < 1e-10, f"Expected ~1.0, got {result}"
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_cos_api(self):
        """
        Test cos API contract.
        
        API: cos(x: float) -> float
        - Input: float (angle in radians)
        - Output: cosine of input
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.cos(0.0)
            assert abs(result - 1.0) < 1e-10, f"Expected ~1.0, got {result}"
            
            result = math.cos(3.141592653589793 / 2)  # π/2
            assert abs(result) < 1e-10, f"Expected ~0.0, got {result}"
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_tan_api(self):
        """
        Test tan API contract.
        
        API: tan(x: float) -> float
        - Input: float (angle in radians)
        - Output: tangent of input
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.tan(0.0)
            assert abs(result) < 1e-10, f"Expected ~0.0, got {result}"
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_sum_api(self):
        """
        Test sum API contract.
        
        API: sum(values: List[float]) -> float
        - Input: list of floats
        - Output: sum of all values
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.sum([1.0, 2.0, 3.0, 4.0])
            assert result == 10.0, f"Expected 10.0, got {result}"
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_min_api(self):
        """
        Test min API contract.
        
        API: min(values: List[float]) -> Optional[float]
        - Input: list of floats
        - Output: minimum value or None if empty
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.min([3.0, 1.0, 4.0, 2.0])
            assert result == 1.0, f"Expected 1.0, got {result}"
            
            # Test empty input
            result = math.min([])
            assert result is None, f"Expected None, got {result}"
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_max_api(self):
        """
        Test max API contract.
        
        API: max(values: List[float]) -> Optional[float]
        - Input: list of floats
        - Output: maximum value or None if empty
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            
            # Test valid input
            result = math.max([3.0, 1.0, 4.0, 2.0])
            assert result == 4.0, f"Expected 4.0, got {result}"
            
            # Test empty input
            result = math.max([])
            assert result is None, f"Expected None, got {result}"
        except ImportError:
            pytest.skip("zhar_core not available")


@pytest.mark.contract
class TestStdMathAPIDocTests:
    """Doc-tests for std/math API."""
    
    def test_sqrt_doc_example(self):
        """
        Doc-test example for sqrt.
        
        Example:
            >>> import zhar_core
            >>> math = zhar_core.MathBuiltins()
            >>> math.sqrt(16.0)
            4.0
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            result = math.sqrt(16.0)
            assert result == 4.0
        except ImportError:
            pytest.skip("zhar_core not available")
    
    def test_sum_doc_example(self):
        """
        Doc-test example for sum.
        
        Example:
            >>> import zhar_core
            >>> math = zhar_core.MathBuiltins()
            >>> math.sum([1.0, 2.0, 3.0])
            6.0
        """
        try:
            import zhar_core
            math = zhar_core.MathBuiltins()
            result = math.sum([1.0, 2.0, 3.0])
            assert result == 6.0
        except ImportError:
            pytest.skip("zhar_core not available")

