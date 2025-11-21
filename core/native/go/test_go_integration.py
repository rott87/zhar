#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integration тестове за Go ядрото
Тества интеграцията с ЖАР FFI системата и Python wrapper-ите
"""

import os
import sys
import pytest
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from ffi import (
        BACKEND, LIB, ZharStatus, ZharFFIException,
        matmul_f32, relu_inplace_f32, softmax_f32,
        batch_matmul_f32, get_backend_info, configure_backend
    )
    HAS_FFI = True
except ImportError:
    HAS_FFI = False

pytestmark = pytest.mark.skipif(
    not HAS_FFI or BACKEND != "go",
    reason="Go backend не е наличен или не е избран"
)


class TestFFIIntegration:
    """Тестове за FFI интеграция"""

    def test_backend_detection(self):
        """Тест че Go backend е правилно зареден"""
        assert BACKEND == "go"
        assert LIB is not None

    def test_backend_info(self):
        """Тест за backend info функцията"""
        info = get_backend_info()
        
        assert info["backend"] == "go"
        assert info["available"] is True
        assert len(info["functions"]) > 0
        assert info["version"] is not None
        assert info["version"].startswith("2.1")

    def test_configure_backend(self):
        """Тест за backend конфигурация"""
        result = configure_backend(num_threads=4)
        assert result is True


class TestPythonWrappers:
    """Тестове за Python wrapper функции"""

    def test_matmul_wrapper(self):
        """Тест за matmul_f32 wrapper"""
        A = np.random.randn(10, 20).astype(np.float32)
        B = np.random.randn(20, 15).astype(np.float32)
        
        C = matmul_f32(A, B)
        
        assert C.shape == (10, 15)
        expected = A @ B
        np.testing.assert_allclose(C, expected, rtol=1e-5)

    def test_relu_wrapper(self):
        """Тест за relu_inplace_f32 wrapper"""
        X = np.array([-2.0, -1.0, 0.0, 1.0, 2.0], dtype=np.float32)
        
        Y = relu_inplace_f32(X)
        
        expected = np.array([0.0, 0.0, 0.0, 1.0, 2.0], dtype=np.float32)
        np.testing.assert_array_equal(Y, expected)
        # Проверка че е in-place
        np.testing.assert_array_equal(X, expected)

    def test_softmax_wrapper(self):
        """Тест за softmax_f32 wrapper"""
        X = np.random.randn(5, 10).astype(np.float32)
        
        Y = softmax_f32(X)
        
        assert Y.shape == X.shape
        # Проверка че сумата е 1 за всеки ред
        row_sums = np.sum(Y, axis=1)
        np.testing.assert_allclose(row_sums, 1.0, rtol=1e-5)

    def test_batch_matmul_wrapper(self):
        """Тест за batch_matmul_f32 wrapper"""
        batch_size = 3
        A = np.random.randn(batch_size, 10, 20).astype(np.float32)
        B = np.random.randn(batch_size, 20, 15).astype(np.float32)
        
        C = batch_matmul_f32(A, B)
        
        assert C.shape == (batch_size, 10, 15)
        expected = np.matmul(A, B)
        np.testing.assert_allclose(C, expected, rtol=1e-5)

    def test_wrapper_error_handling(self):
        """Тест за error handling в wrapper-ите"""
        # Невалидни размери
        A = np.random.randn(10, 20).astype(np.float32)
        B = np.random.randn(15, 25).astype(np.float32)  # Несъвместими размери
        
        with pytest.raises((ValueError, ZharFFIException)):
            matmul_f32(A, B)


class TestEndToEnd:
    """End-to-end тестове"""

    def test_simple_ml_pipeline(self):
        """Тест за прост ML pipeline"""
        # Simulate simple neural network layer
        batch_size, input_size, hidden_size = 4, 10, 20
        
        # Input
        X = np.random.randn(batch_size, input_size).astype(np.float32)
        
        # Weight matrix
        W = np.random.randn(input_size, hidden_size).astype(np.float32)
        
        # Linear layer
        Z = matmul_f32(X, W)
        
        # ReLU activation
        A = relu_inplace_f32(Z.flatten()).reshape(Z.shape)
        
        # Softmax
        Y = softmax_f32(A)
        
        # Проверки
        assert Y.shape == (batch_size, hidden_size)
        row_sums = np.sum(Y, axis=1)
        np.testing.assert_allclose(row_sums, 1.0, rtol=1e-5)
        assert np.all(Y >= 0)

    def test_batch_processing(self):
        """Тест за batch processing"""
        batch_size = 5
        M, K, N = 10, 20, 15
        
        # Batch of matrices
        A = np.random.randn(batch_size, M, K).astype(np.float32)
        B = np.random.randn(batch_size, K, N).astype(np.float32)
        
        # Process batch
        C = batch_matmul_f32(A, B)
        
        # Process each individually and compare
        for i in range(batch_size):
            C_individual = matmul_f32(A[i], B[i])
            np.testing.assert_allclose(C[i], C_individual, rtol=1e-5)


class TestCompatibility:
    """Тестове за съвместимост"""

    def test_numpy_compatibility(self):
        """Тест за NumPy съвместимост"""
        # Тест различни NumPy типове
        A = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float64)
        B = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float64)
        
        # Трябва да работи (автоматично конвертиране към float32)
        C = matmul_f32(A, B)
        assert C.dtype == np.float32

    def test_different_shapes(self):
        """Тест за различни форми на входните данни"""
        # 1D array (трябва да работи като 2D)
        X = np.array([1.0, 2.0, 3.0], dtype=np.float32)
        Y = relu_inplace_f32(X)
        assert Y.shape == X.shape

    def test_memory_layout(self):
        """Тест за различни memory layouts"""
        # Fortran order
        A = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32, order='F')
        B = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32, order='F')
        
        C = matmul_f32(A, B)
        assert C.shape == (2, 2)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

