#!/usr/bin/env python3
"""
Тестове за архитектура без GIL
"""

import time
import sys

def test_parallel_executor():
    """Тест на паралелен executor"""
    print("=" * 60)
    print("🧪 Тест: Паралелен Executor")
    print("=" * 60)
    print()
    
    try:
        import zhar_core
        
        # Създаване на executor с 4 нишки
        executor = zhar_core.ParallelExecutor(4)
        
        # Тест на паралелна сума на квадратите (по-малко число за да избегнем overflow)
        n = 1_000_000
        print(f"1. Паралелна сума на квадратите (n={n:,}, 4 нишки)...")
        start = time.perf_counter()
        result = executor.parallel_sum_of_squares(n, 4)
        parallel_time = time.perf_counter() - start
        
        # Последователно изпълнение за сравнение
        start = time.perf_counter()
        sequential_result = sum(i * i for i in range(1, n + 1))
        sequential_time = time.perf_counter() - start
        
        speedup = sequential_time / parallel_time if parallel_time > 0 else 0
        
        print(f"   Последователно: {sequential_time*1000:.2f}ms")
        print(f"   Паралелно (4 нишки): {parallel_time*1000:.2f}ms")
        print(f"   ⚡ Ускорение: {speedup:.2f}x")
        print(f"   Резултат: {result} (разлика: {abs(sequential_result - result)})")
        
        assert result == sequential_result, f"Резултати не съвпадат: {result} != {sequential_result}"
        
        print()
        print("✅ Тестът мина успешно!")
        
    except ImportError as e:
        print(f"❌ zhar_core не е наличен: {e}")
        sys.exit(1)
    except AttributeError as e:
        print(f"⚠️ Функцията не е налична: {e}")
        print("   Проверка на налични функции...")
        import zhar_core
        funcs = [x for x in dir(zhar_core) if not x.startswith('_')]
        print(f"   Налични: {funcs[:15]}")
        sys.exit(1)

def test_benchmark():
    """Тест на benchmark функцията"""
    print("=" * 60)
    print("🧪 Тест: Benchmark на паралелизъм")
    print("=" * 60)
    print()
    
    try:
        import zhar_core
        
        print("Изпълняване на benchmark...")
        result = zhar_core.benchmark_parallelism()
        print(f"Резултат: {result}")
        
        print()
        print("✅ Benchmark завършен!")
        
    except ImportError as e:
        print(f"❌ zhar_core не е наличен: {e}")
        sys.exit(1)
    except AttributeError as e:
        print(f"⚠️ Функцията не е налична: {e}")
        sys.exit(1)

def main():
    """Главна функция"""
    print()
    print("🚀 ТЕСТОВЕ: Архитектура без GIL")
    print()
    
    test_parallel_executor()
    print()
    test_benchmark()
    
    print()
    print("=" * 60)
    print("✅ Всички тестове са завършени!")
    print("=" * 60)
    print()

if __name__ == "__main__":
    main()

