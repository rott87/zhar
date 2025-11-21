# ЖАР CLI - Актуализации

## Обзор

CLI е актуализиран с нови команди за всички функционалности от C++ Core и Python Core оптимизациите.

## Нови Команди

### `zhar profile` - Performance Profiling

Профилира производителността на ЖАР програма и показва статистики.

**Използване:**
```bash
zhar profile program.zhar              # Профилира файл
zhar profile -e 'Печат(42)'           # Профилира код директно
zhar profile --memory program.zhar    # Включва memory profiling
zhar profile --cpp program.zhar       # Използва C++ core за profiling
zhar profile --output report.json program.zhar  # Запазва резултатите
```

**Опции:**
- `--memory` - Включва memory profiling
- `--cpp` - Използва C++ core за profiling
- `--output FILE` - Запазва резултатите в JSON файл

### `zhar memory` - Memory Analysis

Анализира използването на памет от ЖАР програма.

**Използване:**
```bash
zhar memory program.zhar                    # Анализ на файл
zhar memory --compare before.zhar after.zhar  # Сравнява два файла
zhar memory --optimize program.zhar         # Показва оптимизации
zhar memory --output report.json program.zhar  # Запазва резултатите
```

**Опции:**
- `--compare FILE1 FILE2` - Сравнява използването на памет между два файла
- `--optimize` - Показва препоръки за оптимизация
- `--output FILE` - Запазва резултатите в JSON файл

### `zhar builtins` - Builtin Functions List

Показва списък с всички вградени функции (builtin functions).

**Използване:**
```bash
zhar builtins                         # Показва всички builtin функции
zhar builtins --cpp                   # Показва C++ core builtin функции
zhar builtins --parallel              # Показва само parallel функции
zhar builtins --help-function spawn   # Показва помощ за конкретна функция
```

**Опции:**
- `--cpp` - Показва C++ core builtin функции
- `--parallel` - Показва само parallel функции
- `--help-function FUNC` - Показва детайлна помощ за конкретна функция

**Поддържани функции:**
- **Python Core**: Печат, Вход, Дължина, Тип, Число, Низ, Булев, ВключиПрофилиранеПамет, ИзключиПрофилиранеПамет, СнимкаПамет, ДокладПамет
- **C++ Core**: spawn, await, channel, send, receive, close_channel, wait_all, parallel_map, parallel_reduce

### `zhar cpp` - C++ Core Operations

Операции свързани с C++ core на ЖАР.

**Използване:**
```bash
zhar cpp info                          # Показва информация за C++ core
zhar cpp examples                     # Показва C++ примери
zhar cpp test                         # Изпълнява C++ core тестове
zhar cpp run program.zhar             # Изпълнява с C++ core
zhar cpp compile program.zhar         # Компилира с C++ core
```

**Подкоманди:**
- `info` - Показва информация за C++ core
- `examples` - Показва C++ примери
- `test` - Изпълнява C++ core тестове
- `run FILE` - Изпълнява файл с C++ core
- `compile FILE` - Компилира файл с C++ core

**Опции (за run/compile):**
- `--parallel` - Използвай ParallelVM за изпълнение
- `--workers N` - Брой worker threads за ParallelVM
- `--debug` - Включи debug режим
- `--profiling` - Включи performance profiling

## Актуализирани Команди

### `zhar run`

Добавени опции за C++ core:
- Поддръжка за `--cpp` engine (в процес на интеграция)
- Поддръжка за `--parallel` режим

### `zhar debug`

Добавени опции:
- `--memory` - Включва memory profiling
- `--profile` - Включва performance profiling

## Интеграция с C++ Core

### Memory Profiling

CLI интегрира Python Core memory profiler:
- Автоматично включване чрез `ZHAR_MEMORY_PROFILING` environment variable
- Builtin функции: `ВключиПрофилиранеПамет`, `ИзключиПрофилиранеПамет`, `СнимкаПамет`, `ДокладПамет`

### Performance Profiling

CLI интегрира performance profiler:
- Статистики за instructions, function calls, stack operations
- Execution time и instructions per second

### C++ Core Integration

CLI предоставя достъп до C++ core функционалности:
- `zhar cpp` команди за работа с C++ core
- Builtin функции за паралелизъм
- Performance оптимизации

## Примери

### Профилиране на производителност

```bash
# Профилиране на файл
zhar profile program.zhar

# С memory profiling
zhar profile --memory program.zhar

# Запазване на резултатите
zhar profile --output perf.json program.zhar
```

### Анализ на памет

```bash
# Анализ на файл
zhar memory program.zhar

# Сравняване на два файла
zhar memory --compare old.zhar new.zhar

# С препоръки за оптимизация
zhar memory --optimize program.zhar
```

### Работа с builtin функции

```bash
# Показване на всички builtin функции
zhar builtins

# Само C++ core функции
zhar builtins --cpp

# Помощ за конкретна функция
zhar builtins --help-function spawn
```

### C++ Core операции

```bash
# Информация за C++ core
zhar cpp info

# Показване на примери
zhar cpp examples

# Изпълнение на тестове
zhar cpp test

# Изпълнение с C++ core
zhar cpp run --parallel --profiling program.zhar
```

## Статус на Интеграция

### Завършено ✅
- `zhar profile` команда
- `zhar memory` команда
- `zhar builtins` команда
- `zhar cpp` команда
- Интеграция с Python Core memory profiler
- Интеграция с performance profiler

### В Процес 🔄
- Пълна интеграция на C++ core изпълнение
- C++ core profiling интеграция
- C++ core компилация интеграция

### Следващи Стъпки
1. Пълна интеграция на C++ core изпълнение в `zhar cpp run`
2. C++ core profiling в `zhar profile --cpp`
3. C++ core компилация в `zhar cpp compile`

## Бележки

- Всички нови команди са функционални
- C++ core командите изискват компилиран C++ core
- Memory profiling работи с Python Core
- Performance profiling работи с Python Core
- C++ core интеграцията е частична - изисква допълнителна работа

