# Ръководство за използване на оптимизациите
## Как да използвате всички оптимизации в ЖАР 0.1 MVP

### Преглед

Всички оптимизации могат да се използват автоматично чрез `OptimizedRuntime` или ръчно чрез отделни модули.

---

## Автоматично използване (Препоръчително)

### Най-лесният начин

```python
from core.optimized_runtime import run_optimized

# Компилира и изпълнява с всички оптимизации
result, stats = run_optimized("печат 'Здравей, свят!'")
print(result)
print(f"Compile time: {stats['compile_time']:.6f}s")
```

### С OptimizedRuntime

```python
from core.optimized_runtime import get_optimized_runtime

# Създаване на runtime
runtime = get_optimized_runtime(
    use_cache=True,           # Кеширане
    use_profiling=True,       # Профилиране
    use_jit=True,             # JIT компилация
    use_memory_optimization=True  # Memory оптимизации
)

# Компилация
code, compile_stats = runtime.compile("нека x = 10")

# Изпълнение
result = runtime.run(code)

# Статистики
stats = runtime.get_stats()
print(f"Cache hit rate: {stats['cache_hit_rate']:.2%}")
```

---

## Ръчно използване

### Кеширане

```python
from core.performance_optimizations import compile_with_cache

# Компилация с кеш
code, stats = compile_with_cache(source_code, filename="test.zhar")

if stats["compile_cache_hit"]:
    print("Използван е кеш!")
```

### Профилиране

```python
from core.vm_profiled import ProfiledVM

vm = ProfiledVM()
vm.enable_profiling()

result = vm.run(code)

# Статистики
stats = vm.get_profile_stats()
print(f"Hot spots: {stats['optimization_stats']['hot_spots']}")
```

### JIT компилация

```python
from core.jit_compiler import JITCompiler

jit = JITCompiler(threshold=10)  # Праг: 10 изпълнения

if jit.should_compile(code):
    compiled_func = jit.compile(code, vm)
    if compiled_func:
        result = compiled_func()
```

### Memory оптимизации

```python
from core.memory_optimizer import get_memory_optimizer

mo = get_memory_optimizer()

# Създаване на memory pool
pool = mo.create_pool('list_pool', lambda: [], initial_size=100)

# Използване
obj = pool.acquire()
# ... използване ...
pool.release(obj)

# Статистики
stats = mo.get_stats()
print(f"Reuse rate: {stats['pools']['list_pool']['reuse_rate']:.2%}")
```

---

## Benchmark тестване

### Базов benchmark

```python
from core.benchmark import Benchmark

bench = Benchmark()

def test_function():
    return sum(range(1000))

result = bench.run(test_function, "sum_test", iterations=1000)
print(f"Operations/sec: {result.operations_per_second:.2f}")
```

### Сравнение на производителност

```python
from core.benchmark import benchmark_compilation

# Benchmark на компилация
bench = benchmark_compilation(source_code, iterations=100)

# Отчет
print(bench.get_report())
```

---

## Интеграция в приложения

### За дългосрочни приложения

```python
from core.optimized_runtime import get_optimized_runtime

# Създаване на runtime веднъж
runtime = get_optimized_runtime(
    use_cache=True,
    use_profiling=True,
    use_jit=True,
    use_memory_optimization=True
)

# Използване в цикъл
for source in sources:
    result, stats = runtime.compile_and_run(source)
    # Обработка на резултата
```

### За REPL/интерактивни сесии

```python
from core.optimized_runtime import run_optimized

# Всяко изпълнение автоматично използва кеша
while True:
    source = input("> ")
    if source == "exit":
        break
    result, stats = run_optimized(source)
    print(result)
```

---

## Настройка на оптимизациите

### Настройка на кешовете

```python
from core.performance_optimizations import get_optimized_compiler

compiler = get_optimized_compiler()

# Промяна на размера на кеша
compiler.parse_cache.max_size = 200
compiler.compile_cache.max_size = 100

# Изчистване на кешовете
compiler.clear_caches()
```

### Настройка на JIT

```python
from core.jit_compiler import JITCompiler

# Промяна на прага за JIT компилация
jit = JITCompiler(threshold=20)  # По-висок праг = по-малко компилации
```

### Настройка на профилиране

```python
from core.vm_profiled import ProfiledVM

vm = ProfiledVM()

# Включване/изключване на профилиране
vm.enable_profiling()
# ... изпълнение ...
vm.disable_profiling()

# Изчистване на профилни данни
vm.clear_profile()
```

---

## Best practices

1. **Използвайте `OptimizedRuntime`** за автоматично използване на всички оптимизации
2. **Включете профилирането** за дългосрочни приложения
3. **Проверявайте статистиките** периодично за оптимизации
4. **Използвайте memory pools** за често създавани обекти
5. **Настройте праговете** според вашите нужди
6. **Изчиствайте кешовете** периодично ако е необходимо

---

## Troubleshooting

### Кешът не работи

```python
# Проверка на кеша
from core.performance_optimizations import get_optimized_compiler

compiler = get_optimized_compiler()
print(f"Parse cache size: {len(compiler.parse_cache._cache)}")
print(f"Compile cache size: {len(compiler.compile_cache._cache)}")
```

### Профилирането не работи

```python
# Проверка на профилирането
from core.vm_profiled import ProfiledVM

vm = ProfiledVM()
vm.enable_profiling()

# Проверка на статистиките
stats = vm.get_profile_stats()
print(f"Total calls: {stats['total_calls']}")
```

### Memory проблеми

```python
# Проверка на memory оптимизациите
from core.memory_optimizer import get_memory_optimizer

mo = get_memory_optimizer()
stats = mo.get_stats()
print(f"Pools: {stats['pools']}")
```

---

*Последна актуализация: 2025-11-18*

