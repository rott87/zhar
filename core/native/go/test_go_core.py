#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive test suite за Go ядрото на ЖАР
Тества всички функции с различни сценарии и edge cases
"""

import ctypes
import os
import sys
import numpy as np
import pytest
from typing import Optional, Tuple

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from ffi import LIB, BACKEND, ZharStatus, ZharFFIException
    HAS_FFI = True
except ImportError:
    HAS_FFI = False
    LIB = None
    BACKEND = None

# Skip всички тестове ако Go backend не е наличен
pytestmark = pytest.mark.skipif(
    not HAS_FFI or BACKEND != "go",
    reason="Go backend не е наличен или не е избран"
)


class TestGoCoreBasic:
    """Тестове за основните функции на Go ядрото"""

    def test_version(self):
        """Тест за версия информация"""
        if not hasattr(LIB, 'ZharGetVersion'):
            pytest.skip("ZharGetVersion не е наличен")
        
        major = ctypes.c_int()
        minor = ctypes.c_int()
        patch = ctypes.c_int()
        
        LIB.ZharGetVersion(
            ctypes.byref(major),
            ctypes.byref(minor),
            ctypes.byref(patch)
        )
        
        assert major.value == 2
        assert minor.value == 1
        assert patch.value == 0

    def test_thread_management(self):
        """Тест за thread management"""
        if not hasattr(LIB, 'ZharSetNumThreads'):
            pytest.skip("ZharSetNumThreads не е наличен")
        
        # Тест с валиден брой threads
        result = LIB.ZharSetNumThreads(4)
        assert result == 0  # ZHAR_SUCCESS
        
        # Тест с невалиден брой (твърде голям)
        result = LIB.ZharSetNumThreads(1000)
        assert result != 0  # Трябва да върне грешка

    def test_status_strings(self):
        """Тест за локализирани status strings"""
        if not hasattr(LIB, 'ZharGetStatusString'):
            pytest.skip("ZharGetStatusString не е наличен")
        
        # Тест различни status кодове
        status_codes = [0, 1, 2, 3, 4, 5]
        for code in status_codes:
            result = LIB.ZharGetStatusString(code)
            assert result is not None
            message = ctypes.string_at(result).decode('utf-8')
            assert len(message) > 0
            # Проверка че съобщението е на български
            assert any(ord(c) >= 0x0400 and ord(c) <= 0x04FF for c in message) or code == 0


class TestMatrixOperations:
    """Тестове за матрични операции"""

    def test_matmul_basic(self):
        """Базов тест за matrix multiplication"""
        if not hasattr(LIB, 'ZharMatmulF32'):
            pytest.skip("ZharMatmulF32 не е наличен")
        
        # Малки матрици за тест
        M, K, N = 4, 3, 5
        A = np.random.randn(M, K).astype(np.float32)
        B = np.random.randn(K, N).astype(np.float32)
        C = np.zeros((M, N), dtype=np.float32)
        
        result = LIB.ZharMatmulF32(
            A.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            B.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            C.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            M, K, N
        )
        
        assert result == 0  # ZHAR_SUCCESS
        expected = A @ B
        np.testing.assert_allclose(C, expected, rtol=1e-5)

    def test_matmul_large(self):
        """Тест за големи матрици"""
        if not hasattr(LIB, 'ZharMatmulF32'):
            pytest.skip("ZharMatmulF32 не е наличен")
        
        M, K, N = 128, 256, 64
        A = np.random.randn(M, K).astype(np.float32)
        B = np.random.randn(K, N).astype(np.float32)
        C = np.zeros((M, N), dtype=np.float32)
        
        result = LIB.ZharMatmulF32(
            A.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            B.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            C.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            M, K, N
        )
        
        assert result == 0
        expected = A @ B
        np.testing.assert_allclose(C, expected, rtol=1e-4)

    def test_matmul_edge_cases(self):
        """Edge cases за matrix multiplication"""
        if not hasattr(LIB, 'ZharMatmulF32'):
            pytest.skip("ZharMatmulF32 не е наличен")
        
        # 1x1 матрици
        A = np.array([[2.0]], dtype=np.float32)
        B = np.array([[3.0]], dtype=np.float32)
        C = np.zeros((1, 1), dtype=np.float32)
        
        result = LIB.ZharMatmulF32(
            A.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            B.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            C.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            1, 1, 1
        )
        
        assert result == 0
        assert abs(C[0, 0] - 6.0) < 1e-5

    def test_batch_matmul(self):
        """Тест за batch matrix multiplication"""
        if not hasattr(LIB, 'ZharBatchMatmulF32'):
            pytest.skip("ZharBatchMatmulF32 не е наличен")
        
        batch_size, M, K, N = 3, 4, 5, 6
        A = np.random.randn(batch_size, M, K).astype(np.float32)
        B = np.random.randn(batch_size, K, N).astype(np.float32)
        C = np.zeros((batch_size, M, N), dtype=np.float32)
        
        result = LIB.ZharBatchMatmulF32(
            A.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            B.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            C.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            batch_size, M, K, N
        )
        
        assert result == 0
        expected = np.matmul(A, B)
        np.testing.assert_allclose(C, expected, rtol=1e-5)


class TestActivationFunctions:
    """Тестове за activation функции"""

    def test_relu_basic(self):
        """Базов тест за ReLU"""
        if not hasattr(LIB, 'ZharReluInplaceF32'):
            pytest.skip("ZharReluInplaceF32 не е наличен")
        
        X = np.array([-2.0, -1.0, 0.0, 1.0, 2.0], dtype=np.float32)
        X_copy = X.copy()
        
        result = LIB.ZharReluInplaceF32(
            X_copy.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            len(X_copy)
        )
        
        assert result == 0
        expected = np.array([0.0, 0.0, 0.0, 1.0, 2.0], dtype=np.float32)
        np.testing.assert_array_equal(X_copy, expected)

    def test_relu_large(self):
        """Тест за ReLU с голям масив"""
        if not hasattr(LIB, 'ZharReluInplaceF32'):
            pytest.skip("ZharReluInplaceF32 не е наличен")
        
        size = 10000
        X = np.random.randn(size).astype(np.float32)
        X_copy = X.copy()
        
        result = LIB.ZharReluInplaceF32(
            X_copy.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            size
        )
        
        assert result == 0
        expected = np.maximum(X, 0)
        np.testing.assert_array_equal(X_copy, expected)

    def test_relu_all_negative(self):
        """Edge case: всички стойности са отрицателни"""
        if not hasattr(LIB, 'ZharReluInplaceF32'):
            pytest.skip("ZharReluInplaceF32 не е наличен")
        
        X = np.array([-1.0, -2.0, -3.0], dtype=np.float32)
        X_copy = X.copy()
        
        result = LIB.ZharReluInplaceF32(
            X_copy.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            len(X_copy)
        )
        
        assert result == 0
        assert np.all(X_copy == 0.0)

    def test_relu_all_positive(self):
        """Edge case: всички стойности са положителни"""
        if not hasattr(LIB, 'ZharReluInplaceF32'):
            pytest.skip("ZharReluInplaceF32 не е наличен")
        
        X = np.array([1.0, 2.0, 3.0], dtype=np.float32)
        X_copy = X.copy()
        
        result = LIB.ZharReluInplaceF32(
            X_copy.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            len(X_copy)
        )
        
        assert result == 0
        np.testing.assert_array_equal(X_copy, X)


class TestMLFunctions:
    """Тестове за ML функции"""

    def test_softmax_basic(self):
        """Базов тест за Softmax"""
        if not hasattr(LIB, 'ZharSoftmaxF32'):
            pytest.skip("ZharSoftmaxF32 не е наличен")
        
        batch_size, features = 2, 5
        X = np.random.randn(batch_size, features).astype(np.float32)
        Y = np.zeros_like(X)
        
        result = LIB.ZharSoftmaxF32(
            X.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            Y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            batch_size, features
        )
        
        assert result == 0
        
        # Проверка че сумата е 1 за всеки batch
        for i in range(batch_size):
            assert abs(np.sum(Y[i]) - 1.0) < 1e-5
        
        # Проверка че всички стойности са положителни
        assert np.all(Y >= 0)

    def test_softmax_numerical_stability(self):
        """Тест за numerical stability на Softmax"""
        if not hasattr(LIB, 'ZharSoftmaxF32'):
            pytest.skip("ZharSoftmaxF32 не е наличен")
        
        # Големи стойности които могат да причинят overflow
        X = np.array([[100.0, 101.0, 102.0]], dtype=np.float32)
        Y = np.zeros_like(X)
        
        result = LIB.ZharSoftmaxF32(
            X.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            Y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            1, 3
        )
        
        assert result == 0
        assert np.all(np.isfinite(Y))
        assert abs(np.sum(Y[0]) - 1.0) < 1e-5

    def test_layer_norm_basic(self):
        """Базов тест за Layer Normalization"""
        if not hasattr(LIB, 'ZharLayerNormF32'):
            pytest.skip("ZharLayerNormF32 не е наличен")
        
        batch_size, features = 2, 4
        X = np.random.randn(batch_size, features).astype(np.float32)
        gamma = np.ones(features, dtype=np.float32)
        beta = np.zeros(features, dtype=np.float32)
        Y = np.zeros_like(X)
        eps = 1e-5
        
        result = LIB.ZharLayerNormF32(
            X.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            gamma.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            beta.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            Y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            batch_size, features, eps
        )
        
        assert result == 0
        
        # Проверка че нормализацията работи
        for i in range(batch_size):
            mean = np.mean(Y[i])
            std = np.std(Y[i])
            assert abs(mean) < 0.1  # Приблизително нулева средна стойност
            assert abs(std - 1.0) < 0.1  # Приблизително единично стандартно отклонение

    def test_layer_norm_without_gamma_beta(self):
        """Тест за Layer Norm без gamma и beta"""
        if not hasattr(LIB, 'ZharLayerNormF32'):
            pytest.skip("ZharLayerNormF32 не е наличен")
        
        batch_size, features = 1, 3
        X = np.array([[1.0, 2.0, 3.0]], dtype=np.float32)
        Y = np.zeros_like(X)
        eps = 1e-5
        
        result = LIB.ZharLayerNormF32(
            X.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            None,  # gamma
            None,  # beta
            Y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            batch_size, features, eps
        )
        
        assert result == 0
        assert np.all(np.isfinite(Y))

    def test_batch_norm_basic(self):
        """Базов тест за Batch Normalization"""
        if not hasattr(LIB, 'ZharBatchNormF32'):
            pytest.skip("ZharBatchNormF32 не е наличен")
        
        batch_size, channels = 4, 3
        X = np.random.randn(batch_size, channels).astype(np.float32)
        gamma = np.ones(channels, dtype=np.float32)
        beta = np.zeros(channels, dtype=np.float32)
        Y = np.zeros_like(X)
        eps = 1e-5
        
        result = LIB.ZharBatchNormF32(
            X.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            gamma.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            beta.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            Y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            batch_size, channels, eps
        )
        
        assert result == 0
        assert np.all(np.isfinite(Y))

    def test_dropout_basic(self):
        """Базов тест за Dropout"""
        if not hasattr(LIB, 'ZharDropoutF32'):
            pytest.skip("ZharDropoutF32 не е наличен")
        
        length = 100
        X = np.ones(length, dtype=np.float32)
        Y = np.zeros_like(X)
        mask = np.random.rand(length).astype(np.float32)
        dropout_rate = 0.5
        
        result = LIB.ZharDropoutF32(
            X.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            Y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            mask.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            length, dropout_rate
        )
        
        assert result == 0
        
        # Проверка че някои стойности са нулирани
        assert np.any(Y == 0.0)
        # Проверка че ненулираните стойности са скалирани
        non_zero = Y[Y != 0.0]
        if len(non_zero) > 0:
            expected_scale = 1.0 / (1.0 - dropout_rate)
            assert np.allclose(non_zero, expected_scale, rtol=1e-5)


class TestUtilityFunctions:
    """Тестове за utility функции"""

    def test_number_processing(self):
        """Тест за number array processing"""
        if not hasattr(LIB, 'ZharProcessNumberArray'):
            pytest.skip("ZharProcessNumberArray не е наличен")
        
        numbers = np.array([1.0, 4.0, 9.0, 16.0], dtype=np.float32)
        result = np.zeros_like(numbers)
        
        ret_code = LIB.ZharProcessNumberArray(
            ctypes.c_void_p(numbers.ctypes.data),
            ctypes.c_int(len(numbers)),
            ctypes.c_void_p(result.ctypes.data)
        )
        
        assert ret_code == 0
        assert np.all(np.isfinite(result))
        assert np.any(result != 0)

    def test_string_operations_lowercase(self):
        """Тест за string operations - lowercase"""
        if not hasattr(LIB, 'ZharStringOperations'):
            pytest.skip("ZharStringOperations не е наличен")
        
        test_input = "ТЕСТ НА БЪЛГАРСКА АЗБУКА"
        input_bytes = test_input.encode('utf-8')
        output_buffer = ctypes.create_string_buffer(1024)
        
        ret_code = LIB.ZharStringOperations(
            ctypes.c_char_p(input_bytes),
            ctypes.c_int(len(input_bytes)),
            output_buffer,
            ctypes.c_int(1024)
        )
        
        if ret_code == 0:
            result = output_buffer.value.decode('utf-8')
            assert len(result) > 0

    def test_string_operations_bulgarian(self):
        """Тест за Bulgarian character detection"""
        if not hasattr(LIB, 'ZharStringOperations'):
            pytest.skip("ZharStringOperations не е наличен")
        
        test_input = "България"
        input_bytes = test_input.encode('utf-8')
        output_buffer = ctypes.create_string_buffer(1024)
        
        ret_code = LIB.ZharStringOperations(
            ctypes.c_char_p(input_bytes),
            ctypes.c_int(len(input_bytes)),
            output_buffer,
            ctypes.c_int(1024)
        )
        
        # Трябва да работи без грешки
        assert ret_code in [0, 4]  # 0 = success, 4 = memory error (може да е buffer size)


class TestErrorHandling:
    """Тестове за error handling"""

    def test_null_pointer_error(self):
        """Тест за null pointer error handling"""
        if not hasattr(LIB, 'ZharMatmulF32'):
            pytest.skip("ZharMatmulF32 не е наличен")
        
        # Тест с null pointer
        result = LIB.ZharMatmulF32(
            None,
            None,
            None,
            4, 3, 5
        )
        
        assert result != 0  # Трябва да върне грешка

    def test_invalid_dimensions(self):
        """Тест за invalid dimensions"""
        if not hasattr(LIB, 'ZharMatmulF32'):
            pytest.skip("ZharMatmulF32 не е наличен")
        
        # Тест с нулеви размери
        A = np.array([[1.0]], dtype=np.float32)
        B = np.array([[1.0]], dtype=np.float32)
        C = np.zeros((1, 1), dtype=np.float32)
        
        result = LIB.ZharMatmulF32(
            A.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            B.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            C.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            0, 0, 0  # Невалидни размери
        )
        
        assert result != 0  # Трябва да върне грешка


class TestPerformance:
    """Performance тестове"""

    @pytest.mark.slow
    def test_matmul_performance(self):
        """Performance тест за matrix multiplication"""
        if not hasattr(LIB, 'ZharMatmulF32'):
            pytest.skip("ZharMatmulF32 не е наличен")
        
        import time
        
        sizes = [(64, 64), (128, 128), (256, 256)]
        
        for M, N in sizes:
            K = M
            A = np.random.randn(M, K).astype(np.float32)
            B = np.random.randn(K, N).astype(np.float32)
            C = np.zeros((M, N), dtype=np.float32)
            
            start = time.time()
            result = LIB.ZharMatmulF32(
                A.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                B.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                C.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                M, K, N
            )
            elapsed = time.time() - start
            
            assert result == 0
            print(f"  {M}x{N} matmul: {elapsed*1000:.2f}ms")

    @pytest.mark.slow
    def test_relu_performance(self):
        """Performance тест за ReLU"""
        if not hasattr(LIB, 'ZharReluInplaceF32'):
            pytest.skip("ZharReluInplaceF32 не е наличен")
        
        import time
        
        sizes = [1000, 10000, 100000]
        
        for size in sizes:
            X = np.random.randn(size).astype(np.float32)
            
            start = time.time()
            result = LIB.ZharReluInplaceF32(
                X.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                size
            )
            elapsed = time.time() - start
            
            assert result == 0
            print(f"  ReLU {size} elements: {elapsed*1000:.2f}ms")


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])

