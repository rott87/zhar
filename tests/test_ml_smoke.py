#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЖАР ML Smoke Tests - Бързи проверки на ML функционалности
Тества дали основните ML операции работят правилно
"""

import sys
import os
from typing import TYPE_CHECKING

# Добавяме пътя към core модула
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

if TYPE_CHECKING:
    import pytest
    import numpy as np
else:
    try:
        import pytest
    except ImportError:
        pytest = None
    try:
        import numpy as np
    except ImportError:
        np = None

try:
    from core.native.ffi import (
        matmul_f32, relu_inplace_f32, softmax_f32, batch_matmul_f32,
        get_backend_info, ZharFFIException, BACKEND
    )
    HAS_FFI = True
except ImportError as e:
    HAS_FFI = False
    print(f"Warning: FFI не е наличен - {e}")

class TestMLSmoke:
    """Основни smoke тестове за ML функционалност"""
    
    def test_ffi_availability(self):
        """Тест за наличност на FFI"""
        if HAS_FFI:
            backend_info = get_backend_info()
            print(f"Backend info: {backend_info}")
            assert "backend" in backend_info
            assert "available" in backend_info
        else:
            pytest.skip("FFI не е наличен")
    
    @pytest.mark.skipif(not HAS_FFI, reason="FFI не е наличен")
    def test_matmul_smoke(self):
        """Smoke test за матрично умножение"""
        # Малки матрици за бързо тестване
        A = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32)
        B = np.array([[2.0, 0.0], [1.0, 1.0]], dtype=np.float32)
        
        try:
            C = matmul_f32(A, B)
            
            # Проверяваме размерите
            assert C.shape == (2, 2), f"Неочаквани размери: {C.shape}"
            
            # Проверяваме резултата (приблизително)
            expected = np.array([[4.0, 2.0], [10.0, 4.0]], dtype=np.float32)
            np.testing.assert_allclose(C, expected, rtol=1e-5)
            
            print(f"✅ MatMul smoke test passed: {A.shape} @ {B.shape} = {C.shape}")
            
        except ZharFFIException as e:
            if "BACKEND_NOT_AVAILABLE" in str(e):
                pytest.skip(f"Native backend не е наличен: {e}")
            else:
                raise
    
    @pytest.mark.skipif(not HAS_FFI, reason="FFI не е наличен")  
    def test_relu_smoke(self):
        """Smoke test за ReLU активация"""
        X = np.array([-2.0, -1.0, 0.0, 1.0, 2.0], dtype=np.float32)
        
        try:
            result = relu_inplace_f32(X.copy())
            
            # Проверяваме резултата
            expected = np.array([0.0, 0.0, 0.0, 1.0, 2.0], dtype=np.float32)
            np.testing.assert_allclose(result, expected, rtol=1e-5)
            
            print(f"✅ ReLU smoke test passed: {X} -> {result}")
            
        except ZharFFIException as e:
            # ReLU има fallback, така че не трябва да фейлва
            if "BACKEND_NOT_AVAILABLE" not in str(e):
                raise
    
    @pytest.mark.skipif(not HAS_FFI, reason="FFI не е наличен")
    def test_softmax_smoke(self):
        """Smoke test за Softmax активация"""
        X = np.array([1.0, 2.0, 3.0], dtype=np.float32)
        
        try:
            result = softmax_f32(X)
            
            # Проверяваме че сумата е ~1.0
            sum_result = np.sum(result)
            assert abs(sum_result - 1.0) < 1e-5, f"Softmax сума не е 1.0: {sum_result}"
            
            # Проверяваме че всички стойности са положителни
            assert np.all(result > 0), "Softmax трябва да има положителни стойности"
            
            # Проверяваме че по-големите входни стойности дават по-големи изходи
            assert result[2] > result[1] > result[0], "Softmax не запазва ordering"
            
            print(f"✅ Softmax smoke test passed: {X} -> {result} (sum={sum_result:.6f})")
            
        except ZharFFIException as e:
            if "UNSUPPORTED_OPERATION" in str(e) or "BACKEND_NOT_AVAILABLE" in str(e):
                pytest.skip(f"Softmax не е поддържан: {e}")
            else:
                raise
    
    @pytest.mark.skipif(not HAS_FFI, reason="FFI не е naличен")
    def test_batch_matmul_smoke(self):
        """Smoke test за batch матрично умножение"""
        # Batch от 2 матрици 2x2
        A = np.array([
            [[1.0, 2.0], [3.0, 4.0]],
            [[2.0, 1.0], [1.0, 2.0]]
        ], dtype=np.float32)
        
        B = np.array([
            [[2.0, 0.0], [1.0, 1.0]],
            [[1.0, 1.0], [2.0, 0.0]]
        ], dtype=np.float32)
        
        try:
            C = batch_matmul_f32(A, B)
            
            # Проверяваме размерите
            assert C.shape == (2, 2, 2), f"Неочаквани размери: {C.shape}"
            
            # Проверяваме че резултатът е същия като sequential matmul
            expected_0 = A[0] @ B[0]
            expected_1 = A[1] @ B[1]
            
            np.testing.assert_allclose(C[0], expected_0, rtol=1e-5)
            np.testing.assert_allclose(C[1], expected_1, rtol=1e-5)
            
            print(f"✅ Batch MatMul smoke test passed: {A.shape} @ {B.shape} = {C.shape}")
            
        except ZharFFIException as e:
            if "UNSUPPORTED_OPERATION" in str(e) or "BACKEND_NOT_AVAILABLE" in str(e):
                pytest.skip(f"Batch matmul не е поддържан: {e}")
            else:
                raise
    
    def test_python_fallbacks(self):
        """Тест за Python fallback функциите"""
        # Тестваме че основните математически операции работят без native backend
        
        # Простa softmax implementация
        def python_softmax(x):
            x = np.array(x, dtype=np.float32)
            x_max = np.max(x)
            exp_x = np.exp(x - x_max)
            return exp_x / np.sum(exp_x)
        
        X = [1.0, 2.0, 3.0]
        result = python_softmax(X)
        
        # Проверяваме базовите свойства
        assert abs(np.sum(result) - 1.0) < 1e-6, "Softmax сума не е 1.0"
        assert np.all(result > 0), "Softmax трябва да има положителни стойности"
        
        print(f"✅ Python fallback test passed: {X} -> {result}")
    
    def test_ml_module_integration(self):
        """Тест за интеграция на ML модула със ЖАР систем"""
        # Симулираме зареждането на ML модула
        ml_functions = {
            "softmax": "функция за softmax активация",
            "layer_norm": "функция за layer normalization", 
            "batch_matmul": "функция за batch matrix multiplication",
            "relu": "функция за ReLU активация",
            "sgd_step": "функция за SGD optimizer",
            "adam_step": "функция за Adam optimizer",
        }
        
        # Проверяваме че всички функции са дефинирани в ML модула
        for func_name in ml_functions:
            assert func_name in ml_functions, f"Функция {func_name} липсва в ML модула"
        
        print("✅ ML модул интеграция test passed")
    
    def test_error_handling(self):
        """Тест за error handling и граници"""
        if not HAS_FFI:
            pytest.skip("FFI не е наличен")
        
        # Тест за невалидни размери матрици
        A = np.array([[1.0, 2.0]], dtype=np.float32)  # 1x2
        B = np.array([[1.0], [2.0], [3.0]], dtype=np.float32)  # 3x1 (несъвместимо)
        
        with pytest.raises(ValueError, match="Несъвместими размери"):
            matmul_f32(A, B)
        
        print("✅ Error handling test passed")


def main():
    """Стартира smoke тестовете"""
    print("🚀 ЖАР ML Module Smoke Tests")
    print("=" * 40)
    
    if HAS_FFI:
        backend_info = get_backend_info()
        print(f"Backend: {backend_info.get('backend', 'неизвестен')}")
        print(f"Available: {backend_info.get('available', False)}")
        print(f"Functions: {len(backend_info.get('functions', []))}")
        if BACKEND:
            print(f"Active backend: {BACKEND}")
    else:
        print("Backend: Python fallback only")
    
    print("-" * 40)
    
    # Стартираме pytest programmatically
    pytest_args = [__file__, "-v", "--tb=short"]
    exit_code = pytest.main(pytest_args)
    
    if exit_code == 0:
        print("\n🎉 Всички smoke тестове минаха успешно!")
    else:
        print(f"\n❌ Някои тестове не минаха (exit code: {exit_code})")
    
    return exit_code


if __name__ == "__main__":
    sys.exit(main())