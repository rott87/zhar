# Ръководство за Първо Профилиране

## Преглед

Това ръководство обяснява как да извършиш първото профилиране на ЖАР Rust Core за идентифициране на горещи места.

## Предварителни Изисквания

### Инсталация на Инструменти

#### 1. cargo-flamegraph

```bash
cargo install flamegraph
```

**Забележка:** Може да се нуждаеш от `sudo` права за perf events:
```bash
sudo sysctl kernel.perf_event_paranoid=-1
```

#### 2. perf (Linux)

**Fedora/RHEL:**
```bash
sudo dnf install perf
```

**Ubuntu/Debian:**
```bash
sudo apt install linux-perf
```

**Проверка:**
```bash
perf --version
```

## Стъпка 1: Подготовка

### Създаване на Директории

```bash
cd rust_core
mkdir -p benchmarks/profiles
mkdir -p benchmarks/flamegraphs
```

### Build на Benchmarks

```bash
# Build benchmarks (release mode за по-добри резултати)
cargo build --release --benches
```

## Стъпка 2: Изпълнение на Профилиране

### Вариант A: Автоматизиран Скрипт (Препоръчително)

```bash
./scripts/profile_hot_spots.sh
```

Скриптът автоматично:
- Проверява за инструменти
- Генерира flamegraph
- Записва perf данни
- Генерира perf report
- Показва резултати

### Вариант B: Ръчно Изпълнение

#### 2.1. Flamegraph

```bash
cargo flamegraph \
    --bench real_world_scenarios \
    --output benchmarks/flamegraphs/flamegraph_real_world.svg \
    --deterministic \
    --min-width 2
```

**Резултат:** `benchmarks/flamegraphs/flamegraph_real_world.svg`

**Отваряне:**
```bash
# В браузър
firefox benchmarks/flamegraphs/flamegraph_real_world.svg
# или
xdg-open benchmarks/flamegraphs/flamegraph_real_world.svg
```

#### 2.2. Perf Record

```bash
perf record \
    --call-graph dwarf \
    --output benchmarks/profiles/perf_real_world.data \
    cargo bench --bench real_world_scenarios
```

**Резултат:** `benchmarks/profiles/perf_real_world.data`

#### 2.3. Perf Report

**Text mode:**
```bash
perf report \
    --input benchmarks/profiles/perf_real_world.data \
    --stdio > benchmarks/profiles/perf_report.txt
```

**TUI mode (интерактивен):**
```bash
perf report \
    --input benchmarks/profiles/perf_real_world.data \
    --tui
```

**В TUI mode:**
- Натисни `Enter` за детайли на функция
- Натисни `+` за разгъване на call stack
- Натисни `-` за свиване
- Натисни `q` за изход

## Стъпка 3: Анализ на Резултатите

### От Flamegraph

1. **Отвори `flamegraph_real_world.svg` в браузър**
2. **Идентифицирай широките блокове** - тези са горещите функции
3. **Кликни на блок** за детайли
4. **Запиши топ 10 функции** по ширина (CPU time)

### От Perf Report

1. **Отвори `perf_report.txt`**
2. **Търси функции с най-много samples**
3. **Провери call stack** за горещи пътища
4. **Запиши топ 10 функции**

### Примерен Анализ

```
# От perf_report.txt:
# Samples: 1234  of event 'cycles:u', Event count (approx.): 1234567890
# Overhead  Command  Symbol
#  45.2%    zhar_cor execute_instruction_compact
#  12.3%    zhar_cor binary_add
#   8.7%    zhar_cor load_const
#   5.4%    zhar_cor decode_next
#   4.2%    zhar_cor globals.get
```

## Стъпка 4: Документиране

### Създаване на HOT_SPOTS_IDENTIFIED.md

1. **Копирай template:**
   ```bash
   cp docs/HOT_SPOTS_IDENTIFIED.md docs/HOT_SPOTS_IDENTIFIED_$(date +%Y%m%d).md
   ```

2. **Попълни данните:**
   - Дата на профилиране
   - Топ 10 функции от flamegraph
   - Топ 10 функции от perf report
   - CPU Time и Samples за всяка функция

3. **Анализирай всяка функция:**
   - Има ли clone() операции?
   - Има ли алокации?
   - Каква е cache miss rate?

4. **Създай план за оптимизация:**
   - Приоритет 1: Топ 3 функции
   - Приоритет 2: Топ 4-7 функции
   - Приоритет 3: Топ 8-10 функции

## Стъпка 5: Оптимизиране

### За всяка идентифицирана функция:

1. **Анализ на кода:**
   - Провери `HOT_PATH_ANALYSIS.md` за предложени оптимизации
   - Идентифицирай bottleneck-ите
   - Провери за clone(), алокации, динамичен dispatch

2. **Приложи оптимизации:**
   - Използвай reference вместо clone()
   - Използвай pre-allocated buffers
   - Оптимизирай алгоритми

3. **Тествай:**
   ```bash
   # Benchmark преди
   cargo bench --bench vm_benchmark -- --output-format json > before.json
   
   # Приложи оптимизации
   # ...
   
   # Benchmark след
   cargo bench --bench vm_benchmark -- --output-format json > after.json
   
   # Сравни
   ./scripts/compare_benchmarks.sh before.json after.json
   ```

4. **Повторно профилиране:**
   ```bash
   ./scripts/profile_hot_spots.sh
   ```

## Често Срещани Проблеми

### "perf_event_paranoid" грешка

**Решение:**
```bash
sudo sysctl kernel.perf_event_paranoid=-1
```

За постоянно:
```bash
echo "kernel.perf_event_paranoid=-1" | sudo tee -a /etc/sysctl.conf
```

### Flamegraph не генерира

**Причини:**
- Няма права за perf
- perf не е инсталиран
- Kernel не поддържа perf events

**Решение:**
- Провери правата: `cat /proc/sys/kernel/perf_event_paranoid`
- Инсталирай perf
- Провери kernel версията

### Няма данни в perf report

**Причини:**
- Benchmark-ът е твърде кратък
- Няма достатъчно samples

**Решение:**
- Увеличи времето на benchmark
- Увеличи sample rate: `perf record -F 9999 ...`

## Примерен Workflow

```bash
# 1. Подготовка
cd rust_core
mkdir -p benchmarks/{profiles,flamegraphs}

# 2. Профилиране
./scripts/profile_hot_spots.sh

# 3. Анализ
firefox benchmarks/flamegraphs/flamegraph_real_world.svg
perf report --input benchmarks/profiles/perf_real_world.data --tui

# 4. Документиране
# Попълни docs/HOT_SPOTS_IDENTIFIED.md

# 5. Оптимизиране
# Приложи оптимизации според плана

# 6. Тестване
cargo bench --bench vm_benchmark

# 7. Повторно профилиране
./scripts/profile_hot_spots.sh
```

## Следващи Стъпки

След идентифициране на горещите места:

1. Обнови `HOT_SPOTS_IDENTIFIED.md` с резултатите
2. Създай план за оптимизация
3. Приложи оптимизации според плана
4. Тествай за функционалност и производителност
5. Повтори профилирането за валидация

## Полезни Команди

```bash
# Покажи топ 20 функции от perf
perf report --input benchmarks/profiles/perf_real_world.data --stdio | head -50

# Покажи call graph
perf report --input benchmarks/profiles/perf_real_world.data --call-graph

# Покажи само Rust функции
perf report --input benchmarks/profiles/perf_real_world.data --stdio | grep "zhar_core"

# Benchmark с метрики
cargo bench --bench real_world_scenarios -- --output-format json
```

## Заключение

След изпълнение на това ръководство ще имаш:
- ✅ Flamegraph визуализация
- ✅ Perf данни и report
- ✅ Идентифицирани горещи места
- ✅ План за оптимизация

Следваща стъпка: Оптимизиране на идентифицираните горещи места.

