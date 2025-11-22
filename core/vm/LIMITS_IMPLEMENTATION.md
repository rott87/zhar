# Граници и Лимити - Реализация

## Резюме

Успешно е имплементирана система за защита от "лош" или счупен код чрез лимити на стъпки и памет.

## Създадени файлове

1. **`vm/memory_tracker.py`** - MemoryTracker клас за следене на използваната памет
2. **`LIMITS_IMPLEMENTATION.md`** - Този документ (резюме на реализацията)

## Реализирани компоненти

### 1. Step Limit (Лимит на стъпките) ✅

#### Конфигурация
- **Default**: 10,000,000 стъпки (10^7)
- **Safe режим** (`ZHAR_SAFE_VM=1`): 1,000,000 стъпки (10^6)
- **Custom**: Чрез `ZHAR_STEP_LIMIT` environment variable
- **Без лимит**: `ZHAR_NO_STEP_LIMIT=1` (за доверен код/тестове)

#### Имплементация
- Брояч `self.steps` в VM класа
- Проверка преди всяка инструкция в `_exec_frame()`
- При превишаване: хвърля `ZharVmError` с ясно съобщение
- Нулиране на брояча при всяко ново `run()`

#### Защита от:
- Безкрайни цикли
- Недобронамерени програми, които "въртят" VM-а
- Забавени програми

### 2. Memory Limit (Лимит на паметта) ✅

#### MemoryTracker клас
Следене на:
- **Stack elements**: Брой елементи в стека
- **Locals elements**: Брой локални променливи
- **Globals elements**: Брой глобални променливи
- **Data structure elements**: Елементи в списъци/речници

#### Методи
- `track_stack_push/pop()` - следене на stack операции
- `track_local_set/del()` - следене на локални променливи
- `track_global_set/del()` - следене на глобални променливи
- `track_data_structure()` - следене на структури данни
- `estimate_memory_bytes()` - оценка на използваната памет
- `check_memory_limit()` - проверка за превишаване на лимита

#### Конфигурация
- **Default**: Без лимит (None)
- **Custom**: Чрез `ZHAR_MAX_MEMORY_BYTES` environment variable
- Оценка: ~80 байта на логически елемент (консервативна оценка)

#### Интеграция
- Автоматично tracking при `Frame.push/pop()`
- Tracking при `STORE_NAME` (локални променливи)
- Tracking при `BUILD_LIST` и `BUILD_DICT`
- Проверка за лимит при всяка операция

## Environment Variables

### Step Limit
```bash
# Safe режим (по-малък лимит)
export ZHAR_SAFE_VM=1

# Custom лимит
export ZHAR_STEP_LIMIT=5000000

# Без лимит (за доверен код)
export ZHAR_NO_STEP_LIMIT=1
```

### Memory Limit
```bash
# Задаване на лимит в байтове
export ZHAR_MAX_MEMORY_BYTES=100000000  # 100 MB
```

## Примерна употреба

```python
from core.vm import VM

vm = VM()

# Step limit ще се приложи автоматично
# Memory tracking ще работи автоматично

try:
    result = vm.run(code)
except ZharVmError as e:
    if "Step limit exceeded" in str(e):
        print("Програмата е изпълнила твърде много инструкции")
    elif "Memory limit exceeded" in str(e):
        print("Програмата е използвала твърде много памет")
```

## CLI Опции (бъдеща работа)

В бъдеще може да се добавят CLI опции:
- `--safe-vm` → активира safe режим (по-малък step limit)
- `--no-step-limit` → деактивира step limit
- `--memory-limit <bytes>` → задава memory limit

## Статистики

MemoryTracker предоставя статистики:
```python
stats = vm._memory_tracker.get_stats()
# {
#     "stack_elements": 10,
#     "locals_elements": 5,
#     "globals_elements": 20,
#     "data_structure_elements": 100,
#     "total_elements": 135,
#     "estimated_bytes": 10800,
#     "max_memory_bytes": None
# }
```

## Защита от проблеми

### Безкрайни цикли
- Step limit спира изпълнението след определен брой инструкции
- Ясно съобщение за грешка с текущия брой стъпки

### Memory exhaustion
- Memory tracker следи логическите елементи
- Проверка при всяка операция която увеличава паметта
- Оценка на използваната памет в байтове

### Недобронамерен код
- Safe режим с по-строги лимити
- Възможност за деактивиране на лимитите за доверен код

## Бележки

- Step limit проверката е много бърза (само сравнение)
- Memory tracking добавя малък overhead, но осигурява защита
- Оценката на паметта е консервативна (~80 байта/елемент)
- В production може да се изключи memory tracking за по-добра производителност

