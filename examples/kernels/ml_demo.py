# -*- coding: utf-8 -*-
"""
ЖАР ML Native Integration Demo
Показва как KERNELS може да ускори ML операции
"""
import time

import numpy as np


def benchmark_backends():
    """Сравнява производителността между Python и native backends"""
    print("🚀 ЖАР ML Native Benchmarks")
    print("=" * 50)

    # Тест размери
    sizes = [64, 128, 256, 512]

    for size in sizes:
        print(f"\n📊 Матрици {size}x{size}:")

        # Подготовка на данни
        A = np.random.rand(size, size).astype(np.float32)
        B = np.random.rand(size, size).astype(np.float32)
        X = np.random.rand(size, size).astype(np.float32) - 0.5  # За ReLU

        # Python baseline
        start = time.time()
        C_py = A @ B
        X_py = np.maximum(0, X)  # ReLU
        python_time = time.time() - start

        # Native kernels
        try:
            from core.rt.kernels import KERNELS_INSTANCE as K

            start = time.time()
            C_native = K.matmul(A, B)
            X_native = K.relu(X.copy())
            native_time = time.time() - start

            speedup = python_time / native_time if native_time > 0 else float("inf")

            print(f"  Python:     {python_time:.4f}s")
            print(f"  Native ({K.backend}): {native_time:.4f}s")
            print(f"  Ускорение:  {speedup:.2f}x")

            # Проверка на точност
            matmul_error = np.max(np.abs(C_py - C_native))
            relu_error = np.max(np.abs(X_py - X_native))
            print(f"  Matmul грешка: {matmul_error:.2e}")
            print(f"  ReLU грешка:   {relu_error:.2e}")

        except Exception as e:
            print(f"  Native kernels недостъпни: {e}")


def simulate_neural_layer():
    """Симулира forward pass на невронен слой"""
    print("\n🧠 Симулация на невронен слой:")
    print("=" * 40)

    try:
        from core.rt.kernels import KERNELS_INSTANCE as K

        # Параметри на слоя
        batch_size, input_size, hidden_size = 32, 128, 64

        # Входни данни и тегла
        X = np.random.rand(batch_size, input_size).astype(np.float32)
        W = np.random.rand(input_size, hidden_size).astype(np.float32) * 0.1
        b = np.random.rand(hidden_size).astype(np.float32) * 0.1

        print(f"Входни данни: {X.shape}")
        print(f"Тегла: {W.shape}")

        # Forward pass с native kernels
        start = time.time()

        # Linear: Y = X @ W + b
        Y = K.matmul(X, W)
        Y = Y + b  # broadcast

        # ReLU activation
        Y_relu = K.relu(Y)

        forward_time = time.time() - start

        print(f"Изходни данни: {Y_relu.shape}")
        print(f"Време за forward pass: {forward_time:.4f}s")
        print(f"Backend: {K.backend}")
        print(f"Средна активация: {np.mean(Y_relu):.4f}")

        return Y_relu

    except Exception as e:
        print(f"Грешка в симулацията: {e}")
        return None


if __name__ == "__main__":
    # Бенчмарк тестове
    benchmark_backends()

    # Симулация на ML слой
    result = simulate_neural_layer()

    print("\n✅ ML Native Integration Demo завършено!")
    print("🇧🇬 ЖАР Native Kernels готови за ML ускорение!")
