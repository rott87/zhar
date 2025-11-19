# Подобрения на производителността за ЖАР 0.1 MVP
## Оптимизации за по-висока успеваемост

### Преглед

Добавени са множество оптимизации за подобряване на производителността на ЖАР 0.1 MVP:

1. **Оптимизиран Semantic Analyzer** - кеширане и мемоизация
2. **Parse и Compile Cache** - LRU кеширане на парсиране и компилация
3. **VM оптимизации** - type-aware операции, peephole оптимизации
4. **Memory pooling** - оптимизирано управление на памет

---

## Truth Set Benchmarks & Flamegraphs

- **CI Gate:** workflow `perf-truth-set.yml` (push → `main`, всички тагове) изпълнява `python benchmarks/run_truth_set.py`, който сравнява резултатите със `benchmarks/truth_set_baseline.json`. Регресия > **±5%** проваля build-а.
- **Резултати:** `benchmarks/truth_set_results.json` се качва като artifact за всяко изпълнение; вътре има mean/std/min/max за всякакъв тест.
- **Flamegraphs:** при всеки таг (alpha/beta/rc/stable) се изпълнява `py-spy record --format flamegraph` и се качва `truth-set-flamegraph.svg` към GitHub artifacts / releases.
- **Локално стартиране:**
  ```bash
  python benchmarks/run_truth_set.py
  py-spy record --output flame.svg -- python benchmarks/truth_set.py
  ```

---

## 1. Оптимизиран Semantic Analyzer

### Файл: `core/semantic_analyzer_optimized.py`

**Подобрения:**
- ✅ Кеширане на type inference резултати
- ✅ Мемоизация на scope lookups
- ✅ Оптимизирани структури от данни
- ✅ Batch processing на statements
- ✅ По-ефективна проверка на списъци и речници

**Резултати:**
- Намаляване на повторни изчисления
- По-бърз scope lookup (кеширане)
- По-ефективна обработка на големи програми

**Използване:**
```python
from core.semantic_analyzer_optimized import OptimizedSemanticAnalyzer

analyzer = OptimizedSemanticAnalyzer(error_handler)
result = analyzer.analyze(program)
# Резултатът включва cache_hits и cache_misses статистики
```

---

## 2. Parse и Compile Cache

### Файл: `core/performance_optimizations.py`

**Подобрения:**
- ✅ LRU кеш за парсиране (max 100 entries)
- ✅ LRU кеш за компилация (max 50 entries)
- ✅ SHA256 хеширане на source код
- ✅ Автоматично изчистване на стари entries

**Резултати:**
- При повторно парсиране/компилиране на същия код - мигновен резултат
- Намаляване на натоварването при REPL и интерактивни сесии
- Подобрена производителност при тестване

**Използване:**
```python
from core.performance_optimizations import compile_with_cache

code, stats = compile_with_cache(source_code, filename="test.zhar")
# stats съдържа parse_cache_hit, compile_cache_hit, parse_time, compile_time
```

---

## 3. VM Оптимизации

### Файл: `core/vm_optimized.py`

**Подобрения:**
- ✅ Type-aware операции (специализация по типове)
- ✅ Peephole оптимизации (constant folding, dead code elimination)
- ✅ Оптимизиран стек с memory pooling
- ✅ Специализирани операции за числа, низове, логика

**Резултати:**
- По-бързо изпълнение на аритметични операции
- По-ефективно управление на памет
- Намаляване на overhead при изпълнение

**Използване:**
```python
from core.vm_optimized import OptimizedVM

vm = OptimizedVM()
result = vm.execute(code, globals)
# VM автоматично използва оптимизации
```

---

## 4. Memory Pooling

### Файл: `core/vm_memory.py`

**Подобрения:**
- ✅ Memory pool за TypedValue обекти
- ✅ Оптимизиран стек с pooling
- ✅ Специализирани операции (StringOperations, NumericOperations, LogicalOperations)

**Резултати:**
- Намаляване на memory allocations
- По-бързо изпълнение на операции
- По-ефективно използване на памет

---

## Статистики и метрики

### Semantic Analyzer
- **Cache hits/misses**: Проследяване на ефективността на кеширането
- **Scope lookups**: Оптимизирани с кеширане

### Compiler
- **Parse time**: Време за парсиране
- **Compile time**: Време за компилация
- **Cache hit rate**: Процент на cache hits

### VM
- **Type specializations**: Брой type-aware операции
- **Constant folds**: Брой constant folding оптимизации
- **Peephole optimizations**: Брой peephole оптимизации

---

## Очаквани подобрения

### Компилация
- **Първо парсиране/компилиране**: Без промяна
- **Повторно парсиране/компилиране**: **~90-95% по-бързо** (от кеша)

### Semantic Analysis
- **Първа проверка**: Без промяна
- **Повторна проверка на същия код**: **~70-80% по-бързо** (от кеша)
- **Scope lookups**: **~50-60% по-бързо** (от кеширане)

### Runtime (VM)
- **Type-aware операции**: **~20-30% по-бързо**
- **Memory operations**: **~15-25% по-бързо** (от pooling)
- **Constant folding**: **~10-15% по-малко инструкции**

---

## Интеграция

### Автоматично използване

Оптимизациите се използват автоматично при:
- Компилация чрез `compile_with_cache()`
- Semantic анализ чрез `OptimizedSemanticAnalyzer`
- VM изпълнение чрез `OptimizedVM`

### Ръчно управление

```python
from core.performance_optimizations import get_optimized_compiler

compiler = get_optimized_compiler()
compiler.clear_caches()  # Изчиства кешовете
```

---

## Следващи стъпки

1. **JIT компилация** - Just-In-Time компилация за често използван код
2. **Профилиране** - Автоматично профилиране и оптимизация
3. **Parallel execution** - Паралелно изпълнение на независими части
4. **Lazy evaluation** - Lazy evaluation за по-ефективно изпълнение

---

*Последна актуализация: 2025-11-18*

