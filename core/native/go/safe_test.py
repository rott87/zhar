#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Безопасен тест за Go ядрото на Zhar
Проверява основните функции без риск от crashes
Почистена версия без lint грешки
"""

import numpy as np
import os
import sys
import ctypes

# Add the parent directory to sys.path to import ffi  
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Безопасен импорт
try:
    from ffi import LIB
    HAS_FFI = True
except ImportError:
    HAS_FFI = False
    LIB = None


def test_batch_matmul() -> bool:
    """Безопасен тест за batch matrix multiplication"""
    print("   🔢 Batch Matrix Multiplication...")
    if not HAS_FFI or not hasattr(LIB, 'ZharBatchMatmulF32'):
        print("     ⚠️  Batch matmul не е налична")
        return False
    
    try:
        # Малки матрици за безопасност
        batch_size, m, n, k = 1, 2, 2, 2
        a = np.ones((batch_size, m, k), dtype=np.float32)
        b = np.ones((batch_size, k, n), dtype=np.float32)  
        c = np.zeros((batch_size, m, n), dtype=np.float32)
        
        # Call the function
        ret_code = LIB.ZharBatchMatmulF32(
            a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            b.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            ctypes.c_int(batch_size),
            ctypes.c_int(m),
            ctypes.c_int(k),
            ctypes.c_int(n)
        )
        
        if ret_code == 0:
            # Проверка на резултата - очакваме 2x2 матрица от 2
            expected = np.full((batch_size, m, n), 2.0, dtype=np.float32)
            if np.allclose(c, expected):
                print("     ✅ Batch matmul работи корректно!")
                return True
            else:
                print("     ❌ Batch matmul - грешен резултат")
                return False
        else:
            print(f"     ❌ Batch matmul върна грешка: {ret_code}")
            return False
            
    except (AttributeError, OSError, ValueError) as e:
        print(f"     ❌ Грешка при batch matmul: {e}")
        return False


def main() -> bool:
    """Главна тестова функция"""
    print("🔍 БЕЗОПАСЕН ТЕСТ ЗА GO ЯДРОТО")
    print("=" * 40)
    
    if not HAS_FFI:
        print("❌ FFI модулът не е наличен!")
        return False
    
    success = test_batch_matmul()
    
    print("\n" + "="*40)
    if success:
        print("✅ Основният тест премина успешно!")
    else:
        print("❌ Основният тест неуспешен!")
    
    return success


if __name__ == "__main__":
    result = main()
    sys.exit(0 if result else 1)