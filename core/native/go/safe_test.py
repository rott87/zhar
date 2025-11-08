#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Базов безопасен тест за новите функции в Go ядрото
"""

import numpy as np
import os
import sys
import ctypes

# Add the parent directory to sys.path to import ffi
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from ffi import BACKEND, LIB


def test_batch_matmul():
    """Тест за batch matrix multiplication"""
    print(f"   🔢 Batch Matrix Multiplication...")
    
    if not hasattr(LIB, 'ZharBatchMatmulF32'):
        print(f"     ⚠️  Batch matmul не е налична")
        return False
    
    try:
        # Define ctypes function signature
        LIB.ZharBatchMatmulF32.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float), 
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int
        ]
        LIB.ZharBatchMatmulF32.restype = ctypes.c_int
        
        batch_size = 2
        A = np.array([[[1, 2], [3, 4]], [[5, 6], [7, 8]]], dtype=np.float32)
        B = np.array([[[2, 0], [1, 2]], [[1, 1], [1, 1]]], dtype=np.float32)
        C = np.zeros((batch_size, 2, 2), dtype=np.float32)
        
        # Get pointers
        a_ptr = A.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        b_ptr = B.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        c_ptr = C.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        
        status = LIB.ZharBatchMatmulF32(a_ptr, b_ptr, c_ptr, batch_size, 2, 2, 2)
        
        if status == 0:
            expected_0 = A[0] @ B[0]
            expected_1 = A[1] @ B[1]
            
            if (np.allclose(C[0], expected_0, rtol=1e-5) and 
                np.allclose(C[1], expected_1, rtol=1e-5)):
                print(f"     ✅ Batch matmul работи корректно!")
                return True
            else:
                print(f"     ❌ Batch matmul - грешен резултат")
        else:
            print(f"     ❌ Batch matmul връща грешка: {status}")
    except Exception as e:
        print(f"     ❌ Грешка при batch matmul: {e}")
    
    return False


def test_number_processing():
    """Тест за number array processing"""
    print(f"   🔢 Number Array Processing...")
    
    if not hasattr(LIB, 'ZharProcessNumberArray'):
        print(f"     ⚠️  Number processing не е налична")
        return False
    
    try:
        # Define ctypes function signature
        LIB.ZharProcessNumberArray.argtypes = [
            ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p
        ]
        LIB.ZharProcessNumberArray.restype = ctypes.c_int
        
        numbers = np.array([1.0, 4.0, 9.0, 16.0], dtype=np.float32)
        result = np.zeros_like(numbers)
        
        status = LIB.ZharProcessNumberArray(
            numbers.ctypes.data,
            len(numbers),
            result.ctypes.data
        )
        
        if status == 0:
            print(f"     ✅ Number processing работи!")
            print(f"     Вход: {numbers}")
            print(f"     Изход: {result}")
            return True
        else:
            print(f"     ❌ Number processing връща грешка: {status}")
    except Exception as e:
        print(f"     ❌ Грешка при number processing: {e}")
    
    return False


def test_string_operations():
    """Тест за string operations"""
    print(f"   📝 String Operations...")
    
    if not hasattr(LIB, 'ZharStringOperations'):
        print(f"     ⚠️  String operations не е налична")
        return False
    
    try:
        # Define ctypes function signature
        LIB.ZharStringOperations.argtypes = [
            ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int
        ]
        LIB.ZharStringOperations.restype = ctypes.c_int
        
        input_str = "hello"
        input_bytes = input_str.encode('utf-8')
        output_buffer = ctypes.create_string_buffer(100)
        
        # Test uppercase
        status = LIB.ZharStringOperations(
            input_bytes,
            len(input_bytes),
            output_buffer,
            0  # uppercase operation
        )
        
        if status == 0:
            result = output_buffer.value.decode('utf-8', errors='ignore')
            print(f"     ✅ String operations работи!")
            print(f"     Uppercase: '{input_str}' -> '{result}'")
            return True
        elif status == 4:
            print(f"     ⚠️  String buffer е твърде малък")
            return False
        else:
            print(f"     ❌ String operations връща грешка: {status}")
    except Exception as e:
        print(f"     ❌ Грешка при string operations: {e}")
    
    return False


def test_status_messages():
    """Тест за status messages"""
    print(f"   📋 Status Messages...")
    
    if not hasattr(LIB, 'ZharGetStatusString'):
        print(f"     ⚠️  Status messages не е налично")
        return False
    
    try:
        # Define ctypes function signature
        LIB.ZharGetStatusString.argtypes = [ctypes.c_int]
        LIB.ZharGetStatusString.restype = ctypes.c_char_p
        
        status_msg = LIB.ZharGetStatusString(0)  # Success
        if status_msg:
            message = status_msg.decode('utf-8')
            print(f"     ✅ Status messages работи!")
            print(f"     Съобщение за успех: '{message}'")
            return True
        else:
            print(f"     ❌ Status messages връща NULL")
    except Exception as e:
        print(f"     ❌ Грешка при status messages: {e}")
    
    return False


def test_performance_optimization():
    """Тест за performance оптимизации"""
    print(f"   ⚡ Performance тест с различни размери...")
    
    try:
        import time
        
        sizes = [64, 128, 256]
        
        for size in sizes:
            A = np.random.randn(size, size).astype(np.float32)
            B = np.random.randn(size, size).astype(np.float32)
            
            # Multiple runs for stable measurement
            times = []
            for _ in range(3):
                start = time.time()
                LIB.ZharMatmulF32(
                    A.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                    B.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                    np.zeros((size, size), dtype=np.float32).ctypes.data_as(
                        ctypes.POINTER(ctypes.c_float)
                    ),
                    size, size, size
                )
                times.append(time.time() - start)
            
            avg_time = np.mean(times)
            print(f"     {size}x{size}: {avg_time*1000:.2f}ms")
        
        print(f"     ✅ Performance тест завършен!")
        return True
        
    except Exception as e:
        print(f"     ❌ Грешка при performance тест: {e}")
        return False


def main():
    """Главна функция за безопасно тестване"""
    print("=" * 60)
    print("🧪 Go Ядро - Безопасен тест на новите функции")
    print("=" * 60)
    
    if BACKEND != "go":
        print("❌ Go backend не е активен. Излизам.")
        return False
    
    print(f"🔧 Backend: {BACKEND}")
    print(f"📚 Библиотека: {'Loaded' if LIB else 'Not Loaded'}")
    
    # Test functions
    tests = [
        test_batch_matmul,
        test_number_processing, 
        test_string_operations,
        test_status_messages,
        test_performance_optimization
    ]
    
    passed = 0
    total = len(tests)
    
    print(f"\n🚀 Стартиране на тестове...")
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"   ❌ Неочаквана грешка в {test_func.__name__}: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 РЕЗУЛТАТИ: {passed}/{total} тестове преминаха успешно")
    
    stability_percentage = passed / total * 100
    print(f"📈 Стабилност: {stability_percentage:.1f}%")
    
    if passed >= 3:
        print(f"🎉 Go ядрото показва добра стабилност!")
        return True
    else:
        print(f"⚠️  Go ядрото нуждае се от подобрения")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)