# Настройка на Профилиране за ЖАР Core

## Преглед

Този документ описва как да се настрои профилиране с `cargo flamegraph` и `perf` за идентифициране на горещите места в Rust ядрото.

## Инструменти

### 1. cargo-flamegraph

**Инсталация:**
```bash
cargo install flamegraph
```

**Използване:**
```bash
cd rust_core
cargo flamegraph --bench <benchmark_name>
# или
cargo flamegraph --test <test_name>
```

**Резултат:** Генерира `flamegraph.svg` файл с визуализация на горещите функции.

### 2. perf (Linux)

**Инсталация:**
```bash
# Fedora/RHEL
sudo dnf install perf

# Ubuntu/Debian
sudo apt install linux-perf
```

**Използване:**
```bash
# Record профил
perf record --call-graph dwarf cargo bench --bench <benchmark_name>

# Report
perf report

# Интерактивен report
perf report --tui
```

### 3. cargo-profdata (за LLVM профилно-ориентирана оптимизация)

**Използване:**
```bash
# Build с профилни данни
RUSTFLAGS="-C profile-generate=/tmp/pgo-data" cargo build --release

# Run benchmarks
./target/release/benchmarks

# Merge профилни данни
llvm-profdata merge -o /tmp/pgo-data/merged.profdata /tmp/pgo-data

# Build с оптимизации базирани на профила
RUSTFLAGS="-C profile-use=/tmp/pgo-data/merged.profdata" cargo build --release
```

## Benchmark Setup

### Създаване на Benchmark Suite

**Файл:** `rust_core/benches/vm_benchmark.rs`

```rust
use criterion::{black_box, criterion_group, criterion_main, Criterion};
use zhar_core::vm::ZharVM;
use zhar_core::vm::VMConfig;

fn bench_vm_execution(c: &mut Criterion) {
    let config = VMConfig::default();
    let mut vm = ZharVM::new(config);
    
    // Тестов bytecode
    let bytecode = vec![/* ... */];
    
    c.bench_function("vm_execute", |b| {
        b.iter(|| {
            vm.execute(black_box(&bytecode)).unwrap();
        });
    });
}

criterion_group!(benches, bench_vm_execution);
criterion_main!(benches);
```

### Създаване на Real-World Scenarios

**Файл:** `rust_core/benches/real_world.rs`

```rust
use criterion::{black_box, criterion_group, criterion_main, Criterion};

fn bench_large_program(c: &mut Criterion) {
    // Зареждане на голяма ЖАР програма
    let program = include_str!("../tests/fixtures/large_program.zhar");
    
    c.bench_function("large_program", |b| {
        b.iter(|| {
            // Компилиране и изпълнение
            black_box(/* ... */);
        });
    });
}

criterion_group!(benches, bench_large_program);
criterion_main!(benches);
```

## Профилиране Workflow

### Стъпка 1: Baseline Measurement

```bash
cd rust_core
cargo bench --bench vm_benchmark -- --output-format json > baseline.json
```

### Стъпка 2: Flamegraph Generation

```bash
cargo flamegraph --bench vm_benchmark
# Отваря flamegraph.svg в браузър
```

### Стъпка 3: Perf Analysis

```bash
perf record --call-graph dwarf cargo bench --bench vm_benchmark
perf report --tui
```

### Стъпка 4: Идентифициране на Горещи Функции

От flamegraph и perf report идентифицирай:
- Функции с най-много CPU time
- Функции с най-много samples
- Функции в горещите пътища

### Стъпка 5: Оптимизация

Оптимизирай топ 5-10 горещи функции според:
1. CPU time
2. Sample count
3. Hot path location

### Стъпка 6: Повторно Профилиране

```bash
cargo bench --bench vm_benchmark -- --output-format json > optimized.json
# Сравни baseline.json и optimized.json
```

## Скриптове за Автоматизация

### `scripts/profile.sh`

```bash
#!/bin/bash
set -e

echo "Generating flamegraph..."
cargo flamegraph --bench vm_benchmark

echo "Running perf record..."
perf record --call-graph dwarf cargo bench --bench vm_benchmark

echo "Generating perf report..."
perf report --stdio > perf_report.txt

echo "Done! Check flamegraph.svg and perf_report.txt"
```

### `scripts/compare_profiles.sh`

```bash
#!/bin/bash
set -e

echo "Running baseline benchmark..."
cargo bench --bench vm_benchmark -- --output-format json > baseline.json

echo "Running optimized benchmark..."
# После оптимизации
cargo bench --bench vm_benchmark -- --output-format json > optimized.json

echo "Comparing..."
# Използвай инструмент за сравнение (например jq)
```

## Метрики за Следене

### CPU Metrics
- **CPU Time** - общо време в функция
- **Self Time** - време само в функцията (без children)
- **Sample Count** - брой samples в функцията

### Memory Metrics
- **Allocations** - брой алокации
- **Memory Usage** - използвана памет
- **Cache Misses** - cache miss rate

### Hot Path Metrics
- **Call Frequency** - колко често се извиква
- **Call Stack Depth** - дълбочина в call stack
- **Branch Mispredictions** - грешни branch predictions

## Примерни Резултати

### Преди Оптимизация
```
Function                    CPU Time    Samples
execute_instruction         45.2%       1234
binary_add                  12.3%        456
load_const                  8.7%         234
```

### След Оптимизация
```
Function                    CPU Time    Samples
execute_instruction         28.5%       789
binary_add                  6.2%         234
load_const                  4.1%         123
```

**Подобрение:** 37% намаление на CPU time в `execute_instruction`

## Best Practices

1. **Профилирай release builds** - debug builds не са представителни
2. **Използвай реални данни** - не синтетични тестове
3. **Множество итерации** - за статистическа значимост
4. **Избягвай noise** - изключи други процеси
5. **Документирай резултатите** - за сравнение преди/след

## Troubleshooting

### Flamegraph не генерира
- Провери дали `perf` е инсталиран
- Провери дали имаш права за perf (може да се нуждаеш от `sudo`)

### Perf не работи
- Провери дали kernel поддържа perf events
- Провери дали имаш права (`/proc/sys/kernel/perf_event_paranoid`)

### Няма данни
- Увери се че benchmark-ът изпълнява достатъчно код
- Провери дали имаш достатъчно samples

