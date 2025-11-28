#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Разширен тест за стабилизираното Go ядро на ЖАР 2.1.0
Почистена версия без lint грешки
"""

import numpy as np
import os
import sys
import ctypes
from typing import Tuple

# Add the parent directory to sys.path to import ffi
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Безопасен импорт на ffi
try:
    from ffi import LIB

    HAS_FFI = True
except ImportError:
    HAS_FFI = False
    LIB = None


def test_batch_matmul() -> Tuple[bool, str]:
    """Тест за batch matrix multiplication"""
    if not HAS_FFI or not hasattr(LIB, 'ZharBatchMatmulF32'):
        return False, "Функцията не е налична"

    try:
        # Създаване на test матрици
        batch_size, m, n, k = 2, 3, 4, 2
        a = np.random.rand(batch_size, m, k).astype(np.float32)
        b = np.random.rand(batch_size, k, n).astype(np.float32)
        c = np.zeros((batch_size, m, n), dtype=np.float32)

        # Извикване на функцията
        result = LIB.ZharBatchMatmulF32(
            a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            b.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            ctypes.c_int(batch_size),
            ctypes.c_int(m),
            ctypes.c_int(k),
            ctypes.c_int(n),
        )

        if result == 0:
            # Проверка на резултата
            expected = np.matmul(a, b)
            if np.allclose(c, expected, rtol=1e-5):
                return True, "Batch matmul работи корректно!"
            else:
                return False, "Batch matmul - грешен резултат"
        else:
            return False, f"Batch matmul върна грешка: {result}"

    except (AttributeError, OSError, ValueError) as e:
        return False, f"Грешка при batch matmul: {e}"


def test_number_processing() -> Tuple[bool, str]:
    """Тест за number array processing"""
    if not HAS_FFI or not hasattr(LIB, 'ZharProcessNumberArray'):
        return False, "Функцията не е налична"

    try:
        # Създаване на масив от числа
        numbers = np.array([1.5, 2.7, 3.14, 4.0], dtype=np.float32)
        result = np.zeros_like(numbers)  # Резултат трябва да е също float32 масив

        # Извикване на функцията
        ret_code = LIB.ZharProcessNumberArray(
            ctypes.c_void_p(numbers.ctypes.data),
            ctypes.c_int(len(numbers)),
            ctypes.c_void_p(result.ctypes.data),
        )

        if ret_code == 0:
            # Проверяваме дали резултатът е валиден (не NaN/Inf)
            if np.all(np.isfinite(result)) and np.any(result != 0):
                return True, "Number processing работи!"
            else:
                return False, "Number processing връща невалидни данни"
        else:
            return False, f"Number processing върна грешка: {ret_code}"

    except (AttributeError, OSError, ValueError) as e:
        return False, f"Грешка при number processing: {e}"


def test_string_operations() -> Tuple[bool, str]:
    """Тест за string operations"""
    if not HAS_FFI or not hasattr(LIB, 'ZharStringOperations'):
        return False, "Функцията не е налична"

    try:
        test_input = "Тест на българска азбука"
        input_bytes = test_input.encode('utf-8')
        output_buffer = ctypes.create_string_buffer(1024)

        # Извикване на функцията с правилните параметри
        ret_code = LIB.ZharStringOperations(
            ctypes.c_char_p(input_bytes),
            ctypes.c_int(len(input_bytes)),
            output_buffer,
            ctypes.c_int(1024),  # output buffer size
        )

        if ret_code == 0:
            result = output_buffer.value.decode('utf-8')
            if result and len(result) > 0:
                # Проверяваме дали lowercase работи
                if result != test_input:  # Трябва да е различен от оригинала
                    return True, "String operations работи!"
                else:
                    return False, "String operations не променя текста"
            else:
                return False, "String operations връща празен резултат"
        else:
            return False, f"String operations върна грешка: {ret_code}"

    except (AttributeError, OSError, ValueError, UnicodeDecodeError) as e:
        return False, f"Грешка при string operations: {e}"


def test_advanced_functions():
    """Тест за новите разширени функции"""
    if not HAS_FFI:
        print("\n⚠️  FFI модулът не е наличен - прескачам тестовете")
        return 0, 0

    print("\n🚀 Тест за нови функции...")

    tests_passed = 0
    total_tests = 0

    # Test batch matmul
    total_tests += 1
    print("   🔢 Batch Matrix Multiplication...")
    test_result, message = test_batch_matmul()
    if test_result:
        tests_passed += 1
        print(f"     ✅ {message}")
    else:
        print(f"     ❌ {message}")

    # Test number processing
    total_tests += 1
    print("   🔢 Number Array Processing...")
    test_result, message = test_number_processing()
    if test_result:
        tests_passed += 1
        print(f"     ✅ {message}")
    else:
        print(f"     ❌ {message}")

    # Test string operations
    total_tests += 1
    print("   📝 String Operations...")
    test_result, message = test_string_operations()
    if test_result:
        tests_passed += 1
        print(f"     ✅ {message}")
    else:
        print(f"     ❌ {message}")

    return tests_passed, total_tests


def main():
    """Главна тестова функция"""
    print("🔍 РАЗШИРЕН ТЕСТ ЗА GO ЯДРОТО НА ЖАР")
    print("=" * 50)

    if not HAS_FFI:
        print("❌ FFI модулът не е наличен!")
        print("Моля, компилирайте Go ядрото първо.")
        return False

    # Основен тест
    passed, total = test_advanced_functions()

    print("\n" + "=" * 50)
    print("📊 РЕЗУЛТАТИ ЗА РАЗШИРЕНИТЕ ФУНКЦИИ:")
    print(f"✅ Успешни тестове: {passed}/{total}")
    print(f"📈 Процент успех: {passed / total * 100:.1f}%")

    if passed >= total * 0.8:  # 80%+ success rate
        print("\n🎉 Go ядрото е стабилно с разширени възможности!")
        return True
    else:
        print("\n⚠️  Go ядрото е базово стабилно, но нужни са подобрения")
        print(f"   Препоръка: Проверете {total - passed} неуспешни теста")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
