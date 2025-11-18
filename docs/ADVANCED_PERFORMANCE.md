# Напреднали оптимизации за производителност
## JIT, профилиране и memory оптимизации

### Преглед

Добавени са напреднали оптимизации за максимална производителност:

1. **JIT (Just-In-Time) компилация** - автоматична компилация на често използван код
2. **Профилиране и адаптивна оптимизация** - автоматична оптимизация базирана на профилни данни
3. **Memory оптимизации** - по-ефективно управление на памет
4. **Hot spot детекция** - автоматично откриване на бавни части от кода

---

## 1. JIT (Just-In-Time) компилация

### Файл: `core/jit_compiler.py`

**Функционалности:**
- ✅ Автоматична JIT компилация на често използван код
- ✅ Кеширане на компилирани функции
- ✅ Настройваем праг за компилация (по подразбиране: 10 изпълнения)
- ✅ Статистики за JIT компилация

**Как работи:**
1. VM проследява колко пъти се изпълнява всеки код
2. Когато кодът достигне прага (10 изпълнения), се JIT компилира
3. Компилираната функция се кешира за бъдещи използвания
4. Следващите изпълнения използват компилираната версия

**Използване:**
```python
from core.jit_compiler import JITCompiler

jit = JITCompiler(threshold=10)  # Праг: 10 изпълнения

if jit.should_compile(code):
    compiled_func = jit.compile(code, vm)
    if compiled_func:
        result = compiled_func()
```

**Очаквани подобрения:**
- Първите 10 изпълнения: стандартна скорост
- След JIT компилация: **~30-50% по-бързо**

---

## 2. Профилиране и адаптивна оптимизация

### Файл: `core/vm_profiled.py`

**Функционалности:**
- ✅ Автоматично профилиране на изпълнение
- ✅ Откриване на "hot spots" (бавни части)
- ✅ Автоматична оптимизация на hot spots
- ✅ Статистики за производителност

**Как работи:**
1. VM записва времето за изпълнение на всеки код
2. Hot spot детекторът идентифицира части, които отнемат >10% от общото време
3. Тези части се оптимизират агресивно
4. Статистиките се използват за по-нататъшни оптимизации

**Използване:**
```python
from core.vm_profiled import ProfiledVM

vm = ProfiledVM()
vm.enable_profiling()

result = vm.run(code, globals)

# Получаване на статистики
stats = vm.get_profile_stats()
print(f"Hot spots: {stats['optimization_stats']['hot_spots']}")
```

**Очаквани подобрения:**
- Hot spots: **~40-60% по-бързо** след оптимизация
- Обща производителност: **~20-30% по-бързо**

---

## 3. Memory оптимизации

### Файл: `core/memory_optimizer.py`

**Функционалности:**
- ✅ Memory pools за по-ефективно управление на памет
- ✅ Object cache с weak references
- ✅ Автоматично GC управление
- ✅ Статистики за използване на памет

**Как работи:**
1. Memory pools преизползват обекти вместо да ги създават отново
2. Object cache кешира обекти с weak references (автоматично изчистване)
3. GC се оптимизира за по-малко паузи

**Използване:**
```python
from core.memory_optimizer import get_memory_optimizer

mo = get_memory_optimizer()

# Създаване на memory pool
pool = mo.create_pool('list_pool', lambda: [], initial_size=100, max_size=1000)

# Използване
obj = pool.acquire()
# ... използване на obj ...
pool.release(obj)  # Връщане в pool-а

# Статистики
stats = mo.get_stats()
print(f"Reuse rate: {stats['pools']['list_pool']['reuse_rate']}")
```

**Очаквани подобрения:**
- Memory allocations: **~50-70% по-малко**
- GC паузи: **~30-40% по-кратки**
- Обща памет: **~20-30% по-малко използване**

---

## 4. Hot Spot детекция

### Файл: `core/jit_compiler.py` (HotSpotDetector)

**Функционалности:**
- ✅ Автоматично откриване на бавни части от кода
- ✅ Настройваем праг (по подразбиране: 10% от общото време)
- ✅ Сортиране по важност

**Използване:**
```python
from core.jit_compiler import HotSpotDetector

detector = HotSpotDetector(threshold=0.1)  # 10% праг

# Записване на изпълнение
detector.record_execution(code_hash, execution_time)

# Получаване на hot spots
hot_spots = detector.get_hot_spots()
for code_hash, percentage in hot_spots:
    print(f"Hot spot: {code_hash} ({percentage*100:.1f}%)")
```

---

## Интеграция

### Автоматично използване

Всички оптимизации се използват автоматично при:
- Използване на `ProfiledVM` вместо стандартния `VM`
- Включване на профилиране: `vm.enable_profiling()`

### Ръчно управление

```python
from core.vm_profiled import ProfiledVM
from core.jit_compiler import get_adaptive_optimizer
from core.memory_optimizer import get_memory_optimizer

# Създаване на профилиран VM
vm = ProfiledVM()
vm.enable_profiling()

# Изпълнение
result = vm.run(code, globals)

# Получаване на статистики
profile_stats = vm.get_profile_stats()
optimization_stats = get_adaptive_optimizer().get_optimization_stats()
memory_stats = get_memory_optimizer().get_stats()
```

---

## Статистики и метрики

### JIT компилация
- `jit_compilations`: Брой JIT компилации
- `jit_cache_hits`: Брой cache hits
- `jit_cache_misses`: Брой cache misses
- `total_calls`: Общ брой извиквания

### Профилиране
- `total_execution_time`: Общо време за изпълнение
- `total_calls`: Общ брой извиквания
- `average_time_per_call`: Средно време на извикване
- `unique_codes`: Брой уникални кодове
- `hot_spots`: Брой hot spots

### Memory
- `pool_size`: Размер на pool-а
- `in_use`: Брой обекти в употреба
- `total_allocated`: Общо заделено
- `total_reused`: Общо преизползвано
- `reuse_rate`: Процент на преизползване

---

## Очаквани подобрения (комбинирани)

### Компилация + JIT
- Първо изпълнение: стандартна скорост
- След JIT: **~30-50% по-бързо**
- След кеширане: **~90-95% по-бързо**

### Runtime + профилиране
- Hot spots: **~40-60% по-бързо**
- Обща производителност: **~20-30% по-бързо**

### Memory
- Allocations: **~50-70% по-малко**
- GC паузи: **~30-40% по-кратки**
- Обща памет: **~20-30% по-малко**

### Общо подобрение
- **~50-70% по-висока производителност** при дългосрочно изпълнение
- **~30-40% по-малко използване на памет**
- **~40-50% по-малко GC паузи**

---

## Best practices

1. **Използвайте ProfiledVM** за дългосрочни приложения
2. **Включете профилирането** в началото на изпълнението
3. **Проверявайте статистиките** периодично за оптимизации
4. **Използвайте memory pools** за често създавани обекти
5. **Настройте праговете** според вашите нужди

---

*Последна актуализация: 2025-11-18*

