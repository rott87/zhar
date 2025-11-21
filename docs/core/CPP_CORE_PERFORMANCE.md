# ЖАР C++ Core - Performance Optimizations

## Обзор

C++ ядрото включва различни performance оптимизации за подобряване на производителността.

## Performance Компоненти

### 1. Stack Pre-allocation

VM предварително заделя памет за стека за намаляване на reallocations:

```cpp
VM::VM() {
    // Pre-allocate stack for better performance
    stack.reserve(1024);
}
```

**Предимства:**
- Намаляване на memory allocations
- По-бързо изпълнение при големи програми
- По-предвидимо memory usage

### 2. Performance Profiling

`VMPerformanceProfiler` предоставя детайлна статистика за изпълнението:

```cpp
#include "backend/vm/vm_perf.h"

VMPerformanceProfiler profiler;
profiler.start();

// Execute code
vm.execute(program);

profiler.stop();

// Get statistics
auto stats = profiler.get_stats();
std::cout << profiler.format_stats() << std::endl;
```

**Статистики:**
- Instructions executed
- Function calls
- Stack operations
- Variable accesses
- Execution time
- Instructions per second

### 3. Value Pool

`ValuePool` използва object pooling за намаляване на allocations:

```cpp
ValuePool pool;

// Acquire value from pool
Value val = pool.acquire();

// Release value back to pool
pool.release(val);
```

**Предимства:**
- Намаляване на memory allocations
- По-бързо създаване на Value обекти
- По-ефективно memory usage

### 4. Variable Cache

`VariableCache` кешира често използвани променливи:

```cpp
VariableCache cache(64);  // Cache size 64

Value value;
if (cache.get("my_var", value)) {
    // Cache hit
} else {
    // Cache miss - load from VM
    value = vm.get_variable("my_var");
    cache.put("my_var", value);
}
```

**Предимства:**
- По-бърз достъп до често използвани променливи
- Намаляване на hash lookups
- По-добра cache hit rate

## Използване

### Enable Profiling

```cpp
VM vm;
vm.enable_profiling(true);

// Execute code
vm.execute(program);

// Profiling statistics are available
```

### Performance Best Practices

1. **Pre-allocate stacks**: Използва се автоматично в VM конструктора
2. **Use ValuePool**: За често създавани Value обекти
3. **Use VariableCache**: За често достъпвани променливи
4. **Enable profiling**: За debugging и оптимизация

## Метрики

### Expected Improvements

- **Stack operations**: 20-30% по-бързо с pre-allocation
- **Value creation**: 40-50% по-бързо с ValuePool
- **Variable access**: 30-40% по-бързо с VariableCache (при добра hit rate)

### Benchmarking

За benchmarking на производителността:

```cpp
VMPerformanceProfiler profiler;
profiler.start();

// Execute code multiple times
for (int i = 0; i < 1000; ++i) {
    vm.execute(program);
}

profiler.stop();
std::cout << profiler.format_stats() << std::endl;
```

## Оптимизации в Бъдеще

1. **Instruction caching**: Кеширане на често изпълнявани инструкции
2. **JIT compilation**: Just-in-time компилация за hot paths
3. **SIMD optimizations**: Използване на SIMD инструкции
4. **Memory pooling**: Глобален memory pool за всички allocations

## Бележки

- Performance оптимизациите са опционални
- Profiling има малък overhead
- ValuePool и VariableCache трябва да се използват внимателно за да не се увеличи memory usage

