#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тест за стабилизираното Go ядро на ЖАР 2.1.0
"""

import numpy as np
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from ffi import (
    BACKEND, LIB,
    matmul_f32, relu_inplace_f32, 
    softmax_f32, layer_norm_f32,
    get_version, set_num_threads
)


def test_backend_loading():
    """Тест за зареждане на backend"""
    print(f"🔄 Тест за зареждане на backend...")
    print(f"   Backend: {BACKEND}")
    print(f"   Library: {'Loaded' if LIB else 'Not Loaded'}")
    
    if BACKEND == "go":
        print("   ✅ Go backend успешно зареден!")
        return True
    else:
        print("   ❌ Go backend не е зареден")
        return False


def test_version():
    """Тест за версия"""
    print(f"\n🔢 Тест за версия...")
    try:
        version = get_version()
        print(f"   Версия: {version[0]}.{version[1]}.{version[2]}")
        if version == (2, 1, 0):
            print("   ✅ Версия 2.1.0 потвърдена!")
            return True
        else:
            print(f"   ❌ Неочаквана версия: {version}")
            return False
    except Exception as e:
        print(f"   ❌ Грешка при версия: {e}")
        return False


def test_thread_management():
    """Тест за управление на threads"""
    print(f"\n🧵 Тест за threads...")
    try:
        result = set_num_threads(4)
        print(f"   Set threads to 4: {'Success' if result else 'Failed'}")
        
        if result:
            print("   ✅ Thread management работи!")
            return True
        else:
            print("   ❌ Thread management не работи")
            return False
    except Exception as e:
        print(f"   ❌ Грешка при threads: {e}")
        return False


def test_matmul():
    """Тест за матрично умножение"""
    print(f"\n🔢 Тест за матрично умножение...")
    try:
        # Test small matrices
        A = np.array([[1, 2], [3, 4]], dtype=np.float32)
        B = np.array([[5, 6], [7, 8]], dtype=np.float32)
        
        C = matmul_f32(A, B)
        expected = A @ B
        
        if np.allclose(C, expected, rtol=1e-5):
            print("   ✅ Матрично умножение работи корректно!")
            print(f"   Резултат: {C.flatten()}")
            return True
        else:
            print("   ❌ Грешен резултат от матрично умножение")
            print(f"   Получено: {C.flatten()}")
            print(f"   Очаквано: {expected.flatten()}")
            return False
    except Exception as e:
        print(f"   ❌ Грешка при матрично умножение: {e}")
        return False


def test_relu():
    """Тест за ReLU активация"""
    print(f"\n🔄 Тест за ReLU...")
    try:
        x = np.array([-2, -1, 0, 1, 2], dtype=np.float32)
        original = x.copy()
        
        result = relu_inplace_f32(x)
        expected = np.array([0, 0, 0, 1, 2], dtype=np.float32)
        
        if np.allclose(result, expected):
            print("   ✅ ReLU активация работи корректно!")
            print(f"   Вход: {original}")
            print(f"   Изход: {result}")
            return True
        else:
            print("   ❌ Грешен резултат от ReLU")
            print(f"   Получено: {result}")
            print(f"   Очаквано: {expected}")
            return False
    except Exception as e:
        print(f"   ❌ Грешка при ReLU: {e}")
        return False


def test_softmax():
    """Тест за Softmax активация"""
    print(f"\n📊 Тест за Softmax...")
    try:
        x = np.array([1, 2, 3], dtype=np.float32)
        
        result = softmax_f32(x)
        
        # Check if probabilities sum to 1
        sum_prob = np.sum(result)
        if abs(sum_prob - 1.0) < 1e-5:
            print("   ✅ Softmax работи корректно!")
            print(f"   Вход: {x}")
            print(f"   Изход: {result}")
            print(f"   Сума: {sum_prob}")
            return True
        else:
            print("   ❌ Softmax не сумира до 1")
            print(f"   Сума: {sum_prob}")
            return False
    except Exception as e:
        print(f"   ❌ Грешка при Softmax: {e}")
        return False


def test_layer_norm():
    """Тест за Layer Normalization"""
    print(f"\n📏 Тест за Layer Normalization...")
    try:
        x = np.array([1, 2, 3, 4], dtype=np.float32)
        
        result = layer_norm_f32(x)
        
        # Check if result is normalized (mean ~0, std ~1)
        mean = np.mean(result)
        std = np.std(result)
        
        if abs(mean) < 1e-5 and abs(std - 1.0) < 1e-1:
            print("   ✅ Layer Normalization работи корректно!")
            print(f"   Вход: {x}")
            print(f"   Изход: {result}")
            print(f"   Mean: {mean:.6f}, Std: {std:.6f}")
            return True
        else:
            print("   ❌ Layer Normalization не нормализира правилно")
            print(f"   Mean: {mean}, Std: {std}")
            return False
    except Exception as e:
        print(f"   ❌ Грешка при Layer Normalization: {e}")
        return False


def test_performance():
    """Тест за производителност"""
    print(f"\n⚡ Тест за производителност...")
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
        
        print(f"   Максимална разлика: {max_diff:.6f}")
        print(f"   Относителна разлика: {rel_diff:.6f}")
        
        if rel_diff < 1e-3:  # Relaxed tolerance
            print(f"   ✅ Performance тест успешен!")
            print(f"   Go backend: {go_time:.4f}s")
            print(f"   NumPy: {numpy_time:.4f}s")
            speedup = numpy_time/go_time if go_time > 0 else float('inf')
            print(f"   Speedup: {speedup:.2f}x")
            return True
        else:
            print("   ❌ Performance тест - неточен резултат")
            print(f"   Относителна грешка {rel_diff:.6f} > 1e-3")
            return False
    except Exception as e:
        print(f"   ❌ Грешка при performance: {e}")
        return False


def main():
    """Главна функция за тестване"""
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
        test_performance
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"   ❌ Неочаквана грешка в тест: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 РЕЗУЛТАТИ: {passed}/{total} тестове преминаха успешно")
    
    if passed == total:
        print("🎉 Всички тестове минаха! Go ядрото е стабилно.")
        return True
    else:
        print(f"⚠️  {total - passed} тестове се провалиха. Нужни подобрения.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)