#!/usr/bin/env python3
"""
Benchmarks за сравнение на производителността на ЖАР с CPython

Тества трите ключови области:
1. Числени изчисления
2. Алгоритми
3. Структурирани данни с много обхождания
"""

import time
import random
import sys

def benchmark_numerical():
    """Тест на числени изчисления"""
    print("=" * 60)
    print("📊 БЕНЧМАРК: Числени изчисления")
    print("=" * 60)
    print()
    
    # Тест 1: Сума на квадратите
    print("1. Сума на квадратите (n=1,000,000)")
    n = 1_000_000
    
    # CPython
    start = time.perf_counter()
    python_sum = sum(i * i for i in range(1, n + 1))
    python_time = time.perf_counter() - start
    
    # ЖАР (Rust)
    try:
        import zhar_core
        start = time.perf_counter()
        rust_sum = zhar_core.sum_of_squares(n)
        rust_time = time.perf_counter() - start
        
        speedup = python_time / rust_time if rust_time > 0 else 0
        print(f"   CPython: {python_time*1000:.2f}ms")
        print(f"   ЖАР:     {rust_time*1000:.2f}ms")
        print(f"   ⚡ Ускорение: {speedup:.2f}x")
        assert python_sum == rust_sum, f"Резултати не съвпадат: {python_sum} != {rust_sum}"
    except (ImportError, AttributeError) as e:
        print(f"   ⚠️ ЖАР не е наличен: {e}")
        print(f"   CPython: {python_time*1000:.2f}ms")
    
    print()
    
    # Тест 2: Фибоначи
    print("2. Фибоначи (n=40)")
    n = 40
    
    # CPython (рекурсивен - бавен)
    def fib_python(n):
        if n <= 1:
            return n
        return fib_python(n-1) + fib_python(n-2)
    
    start = time.perf_counter()
    python_fib = fib_python(n)
    python_time = time.perf_counter() - start
    
    # ЖАР (Rust - итеративен)
    try:
        import zhar_core
        start = time.perf_counter()
        rust_fib = zhar_core.fibonacci(n)
        rust_time = time.perf_counter() - start
        
        speedup = python_time / rust_time if rust_time > 0 else 0
        print(f"   CPython: {python_time*1000:.2f}ms")
        print(f"   ЖАР:     {rust_time*1000:.2f}ms")
        print(f"   ⚡ Ускорение: {speedup:.2f}x")
        assert python_fib == rust_fib, f"Резултати не съвпадат: {python_fib} != {rust_fib}"
    except (ImportError, AttributeError) as e:
        print(f"   ⚠️ ЖАР не е наличен: {e}")
        print(f"   CPython: {python_time*1000:.2f}ms")
    
    print()

def benchmark_algorithms():
    """Тест на алгоритми"""
    print("=" * 60)
    print("📊 БЕНЧМАРК: Алгоритми")
    print("=" * 60)
    print()
    
    # Тест 1: QuickSort
    print("1. QuickSort (10,000 елемента)")
    n = 10_000
    arr = [random.randint(1, 1000) for _ in range(n)]
    
    # CPython
    arr_python = arr.copy()
    start = time.perf_counter()
    arr_python.sort()
    python_time = time.perf_counter() - start
    
    # ЖАР (Rust)
    try:
        import zhar_core
        arr_rust = arr.copy()
        start = time.perf_counter()
        arr_rust = zhar_core.quicksort(arr_rust)
        rust_time = time.perf_counter() - start
        
        speedup = python_time / rust_time if rust_time > 0 else 0
        print(f"   CPython: {python_time*1000:.2f}ms")
        print(f"   ЖАР:     {rust_time*1000:.2f}ms")
        print(f"   ⚡ Ускорение: {speedup:.2f}x")
        assert arr_python == arr_rust, "Резултати не съвпадат"
    except (ImportError, AttributeError) as e:
        print(f"   ⚠️ ЖАР не е наличен: {e}")
        print(f"   CPython: {python_time*1000:.2f}ms")
    
    print()
    
    # Тест 2: Binary Search
    print("2. Binary Search (1,000,000 елемента)")
    n = 1_000_000
    arr = sorted([random.randint(1, n * 10) for _ in range(n)])
    target = arr[n // 2]
    
    # CPython
    start = time.perf_counter()
    python_result = target in arr  # Линеен търсене за сравнение
    python_time = time.perf_counter() - start
    
    # ЖАР (Rust)
    try:
        import zhar_core
        start = time.perf_counter()
        rust_result = zhar_core.binary_search(arr, target) is not None
        rust_time = time.perf_counter() - start
        
        speedup = python_time / rust_time if rust_time > 0 else 0
        print(f"   CPython: {python_time*1000:.2f}ms")
        print(f"   ЖАР:     {rust_time*1000:.2f}ms")
        print(f"   ⚡ Ускорение: {speedup:.2f}x")
        assert python_result == rust_result, "Резултати не съвпадат"
    except (ImportError, AttributeError) as e:
        print(f"   ⚠️ ЖАР не е наличен: {e}")
        print(f"   CPython: {python_time*1000:.2f}ms")
    
    print()

def benchmark_data_structures():
    """Тест на структурирани данни"""
    print("=" * 60)
    print("📊 БЕНЧМАРК: Структурирани данни")
    print("=" * 60)
    print()
    
    # Тест 1: Сума на списък
    print("1. Сума на списък (1,000,000 елемента)")
    n = 1_000_000
    arr = list(range(1, n + 1))
    
    # CPython
    start = time.perf_counter()
    python_sum = sum(arr)
    python_time = time.perf_counter() - start
    
    # ЖАР (Rust)
    try:
        import zhar_core
        start = time.perf_counter()
        rust_sum = zhar_core.sum_list(arr)
        rust_time = time.perf_counter() - start
        
        speedup = python_time / rust_time if rust_time > 0 else 0
        print(f"   CPython: {python_time*1000:.2f}ms")
        print(f"   ЖАР:     {rust_time*1000:.2f}ms")
        print(f"   ⚡ Ускорение: {speedup:.2f}x")
        assert python_sum == rust_sum, f"Резултати не съвпадат: {python_sum} != {rust_sum}"
    except (ImportError, AttributeError) as e:
        print(f"   ⚠️ ЖАР не е наличен: {e}")
        print(f"   CPython: {python_time*1000:.2f}ms")
    
    print()
    
    # Тест 2: Множество обхождания
    print("2. Множество обхождания (100,000 елемента, 100 итерации)")
    n = 100_000
    iterations = 100
    arr = list(range(1, n + 1))
    
    # CPython
    start = time.perf_counter()
    python_result = 0
    for _ in range(iterations):
        python_result += sum(x * x for x in arr)
    python_time = time.perf_counter() - start
    
    # ЖАР (Rust)
    try:
        import zhar_core
        start = time.perf_counter()
        rust_result = zhar_core.multiple_iterations(arr, iterations)
        rust_time = time.perf_counter() - start
        
        speedup = python_time / rust_time if rust_time > 0 else 0
        print(f"   CPython: {python_time*1000:.2f}ms")
        print(f"   ЖАР:     {rust_time*1000:.2f}ms")
        print(f"   ⚡ Ускорение: {speedup:.2f}x")
        assert python_result == rust_result, f"Резултати не съвпадат: {python_result} != {rust_result}"
    except (ImportError, AttributeError) as e:
        print(f"   ⚠️ ЖАР не е наличен: {e}")
        print(f"   CPython: {python_time*1000:.2f}ms")
    
    print()

def main():
    """Главна функция за изпълнение на всички benchmarks"""
    print()
    print("🚀 БЕНЧМАРКИ: ЖАР vs CPython")
    print()
    
    benchmark_numerical()
    benchmark_algorithms()
    benchmark_data_structures()
    
    print("=" * 60)
    print("✅ Бенчмарките са завършени!")
    print("=" * 60)
    print()

if __name__ == "__main__":
    main()

