# Използване на производителностни оптимизации

## Преглед

ЖАР предоставя оптимизирани Rust имплементации за три ключови области:
1. **Числени изчисления** - аритметични операции, математически функции
2. **Алгоритми** - сортиране, търсене, графови алгоритми
3. **Структурирани данни** - операции с колекции, обхождания

## Инсталация

```bash
# Инсталиране на Rust модула с производителностни оптимизации
cd rust_core
maturin develop --features python-bindings,simd
```

## Числени изчисления

### Сума на квадратите

```python
import zhar_core

# Изчислява сумата на квадратите от 1 до n
result = zhar_core.sum_of_squares(1_000_000)
print(f"Резултат: {result}")
# Очаквано: 35x по-бърз от CPython
```

### Факториел

```python
import zhar_core

# Изчислява факториел на n
result = zhar_core.factorial(20)
print(f"20! = {result}")
# Очаквано: 10-30x по-бърз от CPython
```

### Фибоначи

```python
import zhar_core

# Изчислява n-тото число на Фибоначи (итеративен алгоритъм)
result = zhar_core.fibonacci(40)
print(f"fib(40) = {result}")
# Очаквано: 10-30x по-бърз от CPython (рекурсивен)
```

### SIMD операции

```python
import zhar_core
import random

# SIMD-оптимизирана сума
numbers = [random.random() * 100 for _ in range(1_000_000)]
result = zhar_core.simd_sum(numbers)
print(f"Сума: {result}")
# Очаквано: 20-50x по-бърз от CPython

# SIMD-оптимизирано умножение
a = [random.random() * 10 for _ in range(100_000)]
b = [random.random() * 10 for _ in range(100_000)]
result = zhar_core.simd_multiply(a, b)
print(f"Резултат: {len(result)} елемента")
# Очаквано: 20-50x по-бърз от CPython
```

## Алгоритми

### QuickSort

```python
import zhar_core
import random

# Сортиране на списък
arr = [random.randint(1, 1000) for _ in range(10_000)]
sorted_arr = zhar_core.quicksort(arr)
print(f"Сортирани: {len(sorted_arr)} елемента")
# Очаквано: 5-15x по-бърз от CPython
```

### Binary Search

```python
import zhar_core

# Търсене в сортиран списък
arr = sorted([random.randint(1, 1000) for _ in range(1_000_000)])
target = arr[500_000]
result = zhar_core.binary_search(arr, target)
print(f"Намерен на индекс: {result}")
# Очаквано: 5-15x по-бърз от CPython
```

## Структурирани данни

### Сума на списък

```python
import zhar_core

# Сума на големи списъци
arr = list(range(1, 1_000_001))
result = zhar_core.sum_list(arr)
print(f"Сума: {result}")
# Очаквано: 5-20x по-бърз от CPython
```

### Множество обхождания

```python
import zhar_core

# Множество обхождания на списък
arr = list(range(1, 100_001))
iterations = 100
result = zhar_core.multiple_iterations(arr, iterations)
print(f"Резултат след {iterations} итерации: {result}")
# Очаквано: 5-20x по-бърз от CPython
```

## Benchmarks

За да сравните производителността с CPython:

```bash
python3 tests/benchmark_performance.py
```

Това ще изпълни автоматични тестове и ще покаже ускорението на ЖАР спрямо CPython.

## Очаквани подобрения

### Числени изчисления
- **5-20x по-бърз** за прости аритметични операции
- **10-30x по-бърз** за математически алгоритми
- **20-50x по-бърз** с SIMD оптимизации

### Алгоритми
- **5-15x по-бърз** за стандартни алгоритми
- **10-25x по-бърз** за алгоритми с много итерации

### Структурирани данни
- **3-10x по-бърз** за обхождания
- **5-20x по-бърз** за операции с колекции
- **10-30x по-бърз** с оптимизации

## Технически детайли

### SIMD поддръжка

SIMD (Single Instruction, Multiple Data) операции позволяват обработка на множество елементи едновременно:
- **f64x4**: Обработва 4 f64 числа едновременно
- Автоматично fallback към обикновени операции ако SIMD не е наличен

### Оптимизации

- **Insertion sort** за малки масиви (≤10 елемента)
- **Chunked итерация** за по-добра cache locality
- **Итеративни алгоритми** вместо рекурсивни (за по-малко overhead)

## Примери за използване

### Пример 1: Числени изчисления

```python
import zhar_core
import time

# Сравнение на производителността
n = 1_000_000

# CPython
start = time.perf_counter()
python_result = sum(i * i for i in range(1, n + 1))
python_time = time.perf_counter() - start

# ЖАР
start = time.perf_counter()
rust_result = zhar_core.sum_of_squares(n)
rust_time = time.perf_counter() - start

print(f"CPython: {python_time*1000:.2f}ms")
print(f"ЖАР:     {rust_time*1000:.2f}ms")
print(f"Ускорение: {python_time/rust_time:.2f}x")
```

### Пример 2: SIMD операции

```python
import zhar_core
import random
import time

# Голям вектор
numbers = [random.random() * 100 for _ in range(1_000_000)]

# CPython
start = time.perf_counter()
python_sum = sum(numbers)
python_time = time.perf_counter() - start

# ЖАР SIMD
start = time.perf_counter()
rust_sum = zhar_core.simd_sum(numbers)
rust_time = time.perf_counter() - start

print(f"CPython: {python_time*1000:.2f}ms")
print(f"ЖАР SIMD: {rust_time*1000:.2f}ms")
print(f"Ускорение: {python_time/rust_time:.2f}x")
```

## Заключение

Производителностните оптимизации на ЖАР предоставят значителни подобрения в скоростта спрямо CPython, особено за:
- Числени изчисления с много итерации
- Алгоритми с големи данни
- Структурирани данни с множество обхождания

Използвайте тези функции когато производителността е критична!

