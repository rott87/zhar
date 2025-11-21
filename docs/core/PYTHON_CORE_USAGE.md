# Python Core Memory Optimizations - Ръководство за използване
# Python Core Memory Optimizations - Usage Guide

## Общ преглед

Python Core на ЖАР е оптимизиран за по-ефективно използване на паметта. Това ръководство обяснява как да използвате новите функции.

## Environment Variables

### ZHAR_MEMORY_PROFILING

Автоматично включва memory profiling при инициализация на VM.

```bash
export ZHAR_MEMORY_PROFILING=1
python3 your_script.py
```

### ZHAR_LAZY_BUILTINS

Контролира дали да се използва lazy loading за builtins функции (по подразбиране е включено).

```bash
# Включване (по подразбиране)
export ZHAR_LAZY_BUILTINS=1

# Изключване
export ZHAR_LAZY_BUILTINS=0
```

## Memory Profiling

### Включване на Memory Profiling

```python
from core.vm import VM

vm = VM()
vm.enable_memory_profiling()
```

### Взимане на Snapshot

```python
# Взима snapshot на текущото състояние
snapshot = vm.take_memory_snapshot()

# Snapshot съдържа:
# - timestamp: Време на snapshot-а
# - total_size: Общ размер на паметта
# - vm_size: Размер на VM инстанцията
# - frames_size: Размер на frames
# - builtins_size: Размер на builtins
# - objects_size: Размер на обекти
```

### Генериране на Доклад

```python
# Генерира текстов доклад
report = vm.get_memory_report()
print(report)
```

### Изключване на Memory Profiling

```python
vm.disable_memory_profiling()
```

### Използване в ЖАР код

```zhar
# Включване на memory profiling
ВключиПрофилиранеПамет()

# Изпълнение на код
нека резултат = 10 + 20

# Взимане на snapshot
нека снимка = СнимкаПамет()

# Генериране на доклад
нека доклад = ДокладПамет()
Печат(доклад)

# Изключване
ИзключиПрофилиранеПамет()
```

## Memory Cleanup

### Ръчно почистване

```python
from core.vm import VM

vm = VM()
# ... изпълнение на код ...

# Почистване на паметта
stats = vm.cleanup_memory()
print(f"Почистени iterators: {stats['iterators_cleaned']}")
print(f"Почистени loops: {stats['loops_cleaned']}")
print(f"GC колекции: {stats['gc_collected']}")
```

### Автоматично почистване

Автоматичното почистване се извършва при:
- Излизане от frame (`_pop_frame()`)
- Извикване на `cleanup_memory()`

## Frame Management

### Безопасно добавяне на Frames

```python
from core.vm import VM, Frame
from core.bytecode import Code, Instruction

vm = VM()
code = Code(consts=[], names=[], instrs=[], name="test")

# Безопасно добавяне (с проверка за overflow)
frame = Frame(code, vm.builtins)
vm._push_frame(frame)

# Безопасно премахване (с автоматичен cleanup)
vm._pop_frame()
```

### Stack Limits

```python
from core.vm import Frame

frame = Frame(code, vm.builtins)

# Безопасно добавяне към stack
frame.push(value)

# Безопасно премахване от stack
value = frame.pop()

# Преглед на stack без промяна
top_value = frame.peek(0)  # Последния елемент
second_value = frame.peek(1)  # Вторият елемент
```

## Lazy Builtins

### Проверка на статистики

```python
from core.vm import VM

vm = VM()

# Ако използваме lazy builtins
if hasattr(vm.builtins, 'get_stats'):
    stats = vm.builtins.get_stats()
    print(f"Общо ключове: {stats['total_keys']}")
    print(f"Заредени ключове: {stats['loaded_keys']}")
    print(f"Lazy ключове: {stats['lazy_keys']}")
    print(f"Процент заредени: {stats['load_percentage']:.1f}%")
```

### Как работи Lazy Loading

Lazy builtins се зареждат автоматично при първо използване:

```python
# Това НЕ зарежда builtin функцията веднага
vm.builtins['Случайно']  # Връща LazyBuiltin wrapper

# Това зарежда функцията при първо използване
result = vm.builtins['Случайно']()  # Зарежда и извиква
```

## Memory Analysis Script

### Използване на анализатора

```bash
python3 scripts/analyze_vm_memory.py
```

Скриптът изпълнява:
1. Начален snapshot
2. Създаване на VM
3. Тестване на изпълнение на код
4. Тестване на много frames
5. Почистване на паметта
6. Генериране на финален доклад

## Примери

### Пример 1: Memory Profiling

```python
from core.vm import VM
from core.bytecode import Code, Instruction

vm = VM()
vm.enable_memory_profiling()

# Snapshot преди
snapshot1 = vm.take_memory_snapshot()

# Изпълнение на код
code = Code(
    consts=[10, 20],
    names=[],
    instrs=[
        Instruction("LOAD_CONST", 0),
        Instruction("LOAD_CONST", 1),
        Instruction("BINARY_ADD", None),
        Instruction("RETURN_VALUE", None),
    ],
    name="test",
)
result = vm.run(code)

# Snapshot след
snapshot2 = vm.take_memory_snapshot()

# Доклад
report = vm.get_memory_report()
print(report)
```

### Пример 2: Memory Cleanup

```python
from core.vm import VM

vm = VM()

# Добавяме много ресурси
for i in range(100):
    vm.iterators.append(iter([1, 2, 3]))
    vm.loop_stack.append((i, i+10))

# Почистване
stats = vm.cleanup_memory()
print(f"Почистени: {stats}")
```

### Пример 3: Frame Stack Limits

```python
from core.vm import VM, Frame
from core.bytecode import Code

vm = VM()
code = Code(consts=[], names=[], instrs=[], name="test")

# Добавяме frames до лимита
try:
    for i in range(vm._max_frames + 1):
        frame = Frame(code, vm.builtins)
        vm._push_frame(frame)
except RuntimeError as e:
    print(f"Достигнат лимит: {e}")
```

## Best Practices

1. **Използвайте memory profiling само когато е необходимо**
   - Memory profiling добавя overhead
   - Изключвайте го в production среда

2. **Регулярно почиствайте паметта**
   - Извиквайте `cleanup_memory()` след дълги операции
   - Използвайте автоматичното почистване

3. **Мониторирайте frame stack**
   - Проверявайте размера на `vm.frames`
   - Използвайте `_push_frame()` и `_pop_frame()` вместо директно манипулиране

4. **Използвайте lazy builtins**
   - По подразбиране са включени
   - Намаляват началната памет значително

5. **Тествайте за memory leaks**
   - Използвайте memory profiler за откриване на leaks
   - Проверявайте растежа на паметта при дълги операции

## Troubleshooting

### Memory Profiler не работи

Ако memory profiler не е наличен:
```python
if vm._memory_profiler is None:
    print("Memory profiler не е наличен")
```

### Lazy Builtins не работят

Проверете environment variable:
```python
import os
print(f"ZHAR_LAZY_BUILTINS: {os.environ.get('ZHAR_LAZY_BUILTINS', 'not set')}")
```

### Frame Stack Overflow

Ако получите "Frame stack overflow":
- Проверете дали имате безкрайна рекурсия
- Увеличете `vm._max_frames` ако е необходимо
- Проверете дали frames се почистват правилно

## Допълнителна информация

За повече информация вижте:
- `docs/core/PYTHON_CORE_IMPROVEMENTS_PLAN.md` - План за подобрения
- `docs/core/PYTHON_CORE_SUMMARY.md` - Резюме на оптимизациите
- `docs/core/PYTHON_CORE_FINAL.md` - Финално резюме

