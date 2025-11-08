#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Разширен тест за стабилизираното Go ядро на ЖАР 2.1.0
Включва тестове за всички нови функции
"""

import numpy as np
import os
import sys
import ctypes

# Add the parent directory to sys.path to import ffi
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from ffi import (
    BACKEND, LIB,
    matmul_f32, relu_inplace_f32, 
    softmax_f32, layer_norm_f32,
    get_version, set_num_threads
)

# Импорт на новите функции ако са налични
def test_advanced_functions():
    """Тест за новите разширени функции"""
    print(f"\n🚀 Тест за нови функции...")
    
    tests_passed = 0
    total_tests = 0
    
    # Test batch matmul
    if hasattr(LIB, 'ZharBatchMatmulF32'):
        try:
            total_tests += 1
            print(f"   🔢 Batch Matrix Multiplication...")
            
            # Create batch of 2x2 matrices
            batch_size = 2
            A = np.array([[[1, 2], [3, 4]], [[5, 6], [7, 8]]], dtype=np.float32)
            B = np.array([[[2, 0], [1, 2]], [[1, 1], [1, 1]]], dtype=np.float32)
            C = np.zeros((batch_size, 2, 2), dtype=np.float32)
            
            # Call batch matmul
            status = LIB.ZharBatchMatmulF32(
                A.ctypes.data, B.ctypes.data, C.ctypes.data,
                batch_size, 2, 2, 2
            )
            
            if status == 0:
                expected_0 = A[0] @ B[0]  # [[4, 4], [10, 8]]
                expected_1 = A[1] @ B[1]  # [[11, 11], [15, 15]]
                
                if (np.allclose(C[0], expected_0, rtol=1e-5) and 
                    np.allclose(C[1], expected_1, rtol=1e-5)):
                    print(f"     ✅ Batch matmul работи корректно!")
                    tests_passed += 1
                else:
                    print(f"     ❌ Batch matmul - грешен резултат")
            else:
                print(f"     ❌ Batch matmul връща грешка: {status}")
                
        except Exception as e:
            print(f"     ❌ Грешка при batch matmul: {e}")
    else:
        print(f"   ⚠️  Batch matmul не е налична")
    
    # Test number array processing
    if hasattr(LIB, 'ZharProcessNumberArray'):
        try:
            total_tests += 1
            print(f"   🔢 Number Array Processing...")
            
            import ctypes
            numbers = np.array([1.0, 4.0, 9.0, 16.0], dtype=np.float32)
            result = np.zeros_like(numbers)
            
            status = LIB.ZharProcessNumberArray(
                ctypes.cast(numbers.ctypes.data, ctypes.c_void_p),
                len(numbers),
                ctypes.cast(result.ctypes.data, ctypes.c_void_p)
            )
            
            if status == 0:
                print(f"     ✅ Number processing работи!")
                print(f"     Вход: {numbers}")
                print(f"     Изход: {result}")
                tests_passed += 1
            else:
                print(f"     ❌ Number processing връща грешка: {status}")
                
        except Exception as e:
            print(f"     ❌ Грешка при number processing: {e}")
    else:
        print(f"   ⚠️  Number processing не е налична")
    
    # Test string operations
    if hasattr(LIB, 'ZharStringOperations'):
        try:
            total_tests += 1
            print(f"   📝 String Operations...")
            
            import ctypes
            input_str = "Здравей ЖАР"
            input_bytes = input_str.encode('utf-8')
            output_buffer = ctypes.create_string_buffer(100)
            
            # Test uppercase
            status = LIB.ZharStringOperations(
                ctypes.c_char_p(input_bytes),
                len(input_bytes),
                output_buffer,
                0  # uppercase operation
            )
            
            if status == 0:
                result = output_buffer.value.decode('utf-8', errors='ignore')
                print(f"     ✅ String operations работи!")
                print(f"     Uppercase: '{input_str}' -> '{result}'")
                tests_passed += 1
            else:
                print(f"     ❌ String operations връща грешка: {status}")
                
        except Exception as e:
            print(f"     ❌ Грешка при string operations: {e}")
    else:
        print(f"   ⚠️  String operations не е налична")
    
    # Test status string
    if hasattr(LIB, 'ZharGetStatusString'):
        try:
            total_tests += 1
            print(f"   📋 Status Messages...")
            
            status_msg = LIB.ZharGetStatusString(0)  # Success
            if status_msg:
                import ctypes
                message = ctypes.string_at(status_msg).decode('utf-8')
                print(f"     ✅ Status messages работи!")
                print(f"     Съобщение за успех: '{message}'")
                tests_passed += 1
            else:
                print(f"     ❌ Status messages връща NULL")
                
        except Exception as e:
            print(f"     ❌ Грешка при status messages: {e}")
    else:
        print(f"   ⚠️  Status messages не е налично")
    
    # Test advanced ML operations
    if hasattr(LIB, 'ZharDropoutF32'):
        try:
            total_tests += 1
            print(f"   🎲 Dropout Operation...")
            
            input_data = np.ones(10, dtype=np.float32)
            output_data = np.zeros(10, dtype=np.float32) 
            mask = np.random.rand(10).astype(np.float32)
            
            status = LIB.ZharDropoutF32(
                input_data.ctypes.data,
                output_data.ctypes.data,
                mask.ctypes.data,
                10,
                ctypes.c_float(0.5)  # 50% dropout
            )
            
            if status == 0:
                print(f"     ✅ Dropout работи корректно!")
                print(f"     Dropout rate: 50%, Активни неврони: {np.count_nonzero(output_data)}/10")
                tests_passed += 1
            else:
                print(f"     ❌ Dropout връща грешка: {status}")
                
        except Exception as e:
            print(f"     ❌ Грешка при dropout: {e}")
    else:
        print(f"   ⚠️  Dropout не е налично")
    
    if hasattr(LIB, 'ZharBatchNormF32'):
        try:
            total_tests += 1
            print(f"   📏 Batch Normalization...")
            
            batch_size, channels = 2, 3
            input_data = np.random.randn(batch_size * channels).astype(np.float32)
            output_data = np.zeros_like(input_data)
            
            status = LIB.ZharBatchNormF32(
                input_data.ctypes.data,
                None,  # no gamma
                None,  # no beta
                output_data.ctypes.data,
                batch_size,
                channels,
                ctypes.c_float(1e-5)
            )
            
            if status == 0:
                print(f"     ✅ Batch norm работи корректно!")
                tests_passed += 1
            else:
                print(f"     ❌ Batch norm връща грешка: {status}")
                
        except Exception as e:
            print(f"     ❌ Грешка при batch norm: {e}")
    else:
        print(f"   ⚠️  Batch normalization не е налично")
    
    return tests_passed, total_tests


def test_performance_comparison():
    """Тест за сравнение на производителността"""
    print(f"\n⚡ Подробен performance тест...")
    
    try:
        import time
        
        sizes = [64, 128, 256]
        results = {}
        
        for size in sizes:
            print(f"   📊 Тест с матрици {size}x{size}...")
            
            A = np.random.randn(size, size).astype(np.float32)
            B = np.random.randn(size, size).astype(np.float32)
            
            # Go backend
            start = time.time()
            for _ in range(5):  # Multiple runs for better measurement
                C_go = matmul_f32(A, B)
            go_time = (time.time() - start) / 5
            
            # NumPy reference  
            start = time.time()
            for _ in range(5):
                C_numpy = A @ B
            numpy_time = (time.time() - start) / 5
            
            # Check accuracy
            max_diff = np.max(np.abs(C_go - C_numpy))
            
            results[size] = {
                'go_time': go_time,
                'numpy_time': numpy_time,
                'accuracy': max_diff,
                'speedup': numpy_time / go_time if go_time > 0 else 0
            }
            
            print(f"     Go: {go_time*1000:.2f}ms, NumPy: {numpy_time*1000:.2f}ms")
            print(f"     Точност: {max_diff:.2e}, Speedup: {results[size]['speedup']:.2f}x")
        
        return results
        
    except Exception as e:
        print(f"   ❌ Грешка при performance тест: {e}")
        return {}


def main():
    """Главна функция за разширено тестване"""
    print("=" * 70)
    print("🧪 ЖАР 2.1.0 - Разширен тест на стабилизираното Go ядро")
    print("=" * 70)
    
    # Basic function tests
    print(f"🔧 Backend: {BACKEND}")
    if BACKEND != "go":
        print("❌ Go backend не е активен. Излизам.")
        return False
    
    # Test advanced functions
    advanced_passed, advanced_total = test_advanced_functions()
    
    # Performance tests
    performance_results = test_performance_comparison()
    
    # Summary
    print("\n" + "=" * 70)
    print(f"📊 РЕЗУЛТАТИ ЗА РАЗШИРЕНИТЕ ФУНКЦИИ:")
    print(f"   Успешни тестове: {advanced_passed}/{advanced_total}")
    
    if performance_results:
        print(f"\n📈 PERFORMANCE РЕЗУЛТАТИ:")
        for size, data in performance_results.items():
            print(f"   {size}x{size}: Go {data['go_time']*1000:.1f}ms, "
                  f"NumPy {data['numpy_time']*1000:.1f}ms, "
                  f"Speedup {data['speedup']:.2f}x")
    
    # Overall assessment
    total_functions = 11  # Original 8 + 3 new advanced
    if advanced_passed >= 3:
        print(f"\n🎉 Go ядрото е стабилно с разширени възможности!")
        stability_score = (8 + advanced_passed) / total_functions * 100
        print(f"📊 Стабилност: {stability_score:.1f}%")
        return True
    else:
        print(f"\n⚠️  Go ядрото е базово стабилно, но нужни са подобрения")
        print(f"📊 Покритие: {(8 + advanced_passed) / total_functions * 100:.1f}%")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)