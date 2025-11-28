#!/usr/bin/env python3
"""Тест за стабилизираното Go ядро на ЖАР 2.1.0."""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))

from ffi import (
    BACKEND,
    get_version,
    layer_norm_f32,
    matmul_f32,
    relu_inplace_f32,
    set_num_threads,
    softmax_f32,
)


def test_backend_loading():
    """Тест за зареждане на backend."""
    print("🔄 Тест за зареждане на backend...")
    print("   Backend: {BACKEND}")
    print("   Library: {'Loaded' if LIB else 'Not Loaded'}")

    if BACKEND == "go":
        print("   ✅ Go backend успешно зареден!")
        return True
    else:
        print("   ❌ Go backend не е зареден")
        return False


def test_version():
    """Тест за версия."""
    print("\n🔢 Тест за версия...")
    try:
        version = get_version()
        print("   Версия: {version[0]}.{version[1]}.{version[2]}")
        if version == (2, 1, 0):
            print("   ✅ Версия 2.1.0 потвърдена!")
            return True
        else:
            print("   ❌ Неочаквана версия: {version}")
            return False
    except Exception:
        print("   ❌ Грешка при версия: {e}")
        return False


def test_thread_management():
    """Тест за управление на threads."""
    print("\n🧵 Тест за threads...")
    try:
        result = set_num_threads(4)
        print("   Set threads to 4: {'Success' if result else 'Failed'}")

        if result:
            print("   ✅ Thread management работи!")
            return True
        else:
            print("   ❌ Thread management не работи")
            return False
    except Exception:
        print("   ❌ Грешка при threads: {e}")
        return False


def test_matmul():
    """Тест за матрично умножение."""
    print("\n🔢 Тест за матрично умножение...")
    try:
        # Test small matrices
        A = np.array([[1, 2], [3, 4]], dtype=np.float32)
        B = np.array([[5, 6], [7, 8]], dtype=np.float32)

        C = matmul_f32(A, B)
        expected = A @ B

        if np.allclose(C, expected, rtol=1e-5):
            print("   ✅ Матрично умножение работи корректно!")
            print("   Резултат: {C.flatten()}")
            return True
        else:
            print("   ❌ Грешен резултат от матрично умножение")
            print("   Получено: {C.flatten()}")
            print("   Очаквано: {expected.flatten()}")
            return False
    except Exception:
        print("   ❌ Грешка при матрично умножение: {e}")
        return False


def test_relu():
    """Тест за ReLU активация."""
    print("\n🔄 Тест за ReLU...")
    try:
        x = np.array([-2, -1, 0, 1, 2], dtype=np.float32)
        x.copy()

        result = relu_inplace_f32(x)
        expected = np.array([0, 0, 0, 1, 2], dtype=np.float32)

        if np.allclose(result, expected):
            print("   ✅ ReLU активация работи корректно!")
            print("   Вход: {original}")
            print("   Изход: {result}")
            return True
        else:
            print("   ❌ Грешен резултат от ReLU")
            print("   Получено: {result}")
            print("   Очаквано: {expected}")
            return False
    except Exception:
        print("   ❌ Грешка при ReLU: {e}")
        return False


def test_softmax():
    """Тест за Softmax активация."""
    print("\n📊 Тест за Softmax...")
    try:
        x = np.array([1, 2, 3], dtype=np.float32)

        result = softmax_f32(x)

        # Check if probabilities sum to 1
        sum_prob = np.sum(result)
        if abs(sum_prob - 1.0) < 1e-5:
            print("   ✅ Softmax работи корректно!")
            print("   Вход: {x}")
            print("   Изход: {result}")
            print("   Сума: {sum_prob}")
            return True
        else:
            print("   ❌ Softmax не сумира до 1")
            print("   Сума: {sum_prob}")
            return False
    except Exception:
        print("   ❌ Грешка при Softmax: {e}")
        return False


def test_layer_norm():
    """Тест за Layer Normalization."""
    print("\n📏 Тест за Layer Normalization...")
    try:
        x = np.array([1, 2, 3, 4], dtype=np.float32)

        result = layer_norm_f32(x)

        # Check if result is normalized (mean ~0, std ~1)
        mean = np.mean(result)
        std = np.std(result)

        if abs(mean) < 1e-5 and abs(std - 1.0) < 1e-1:
            print("   ✅ Layer Normalization работи корректно!")
            print("   Вход: {x}")
            print("   Изход: {result}")
            print("   Mean: {mean:.6f}, Std: {std:.6f}")
            return True
        else:
            print("   ❌ Layer Normalization не нормализира правилно")
            print("   Mean: {mean}, Std: {std}")
            return False
    except Exception:
        print("   ❌ Грешка при Layer Normalization: {e}")
        return False


def test_performance():
    """Тест за производителност."""
    print("\n⚡ Тест за производителност...")
    try:
        import time

        # Medium-size matrix multiplication test
        size = 256  # Reduced size for more stable results
        A = np.random.randn(size, size).astype(np.float32)
        B = np.random.randn(size, size).astype(np.float32)

        # Go backend
        start = time.time()
        C_go = matmul_f32(A, B)
        go_time = time.time() - start

        # NumPy reference
        start = time.time()
        C_numpy = A @ B
        numpy_time = time.time() - start

        # Check correctness with relaxed tolerance
        max_diff = np.max(np.abs(C_go - C_numpy))
        rel_diff = max_diff / (np.max(np.abs(C_numpy)) + 1e-8)

        print("   Максимална разлика: {max_diff:.6f}")
        print("   Относителна разлика: {rel_diff:.6f}")

        if rel_diff < 1e-3:  # Relaxed tolerance
            print("   ✅ Performance тест успешен!")
            print("   Go backend: {go_time:.4f}s")
            print("   NumPy: {numpy_time:.4f}s")
            numpy_time / go_time if go_time > 0 else float('inf')
            print("   Speedup: {speedup:.2f}x")
            return True
        else:
            print("   ❌ Performance тест - неточен резултат")
            print("   Относителна грешка {rel_diff:.6f} > 1e-3")
            return False
    except Exception:
        print("   ❌ Грешка при performance: {e}")
        return False


def main():
    """Главна функция за тестване."""
    print("=" * 60)
    print("🧪 ЖАР 2.1.0 - Тест на стабилизираното Go ядро")
    print("=" * 60)

    tests = [
        test_backend_loading,
        test_version,
        test_thread_management,
        test_matmul,
        test_relu,
        test_softmax,
        test_layer_norm,
        test_performance,
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception:
            print("   ❌ Неочаквана грешка в тест: {e}")

    print("\n" + "=" * 60)
    print("📊 РЕЗУЛТАТИ: {passed}/{total} тестове преминаха успешно")

    if passed == total:
        print("🎉 Всички тестове минаха! Go ядрото е стабилно.")
        return True
    else:
        print("⚠️  {total - passed} тестове се провалиха. Нужни подобрения.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
