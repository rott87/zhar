# Ключови особености на ЖАР

Пълно описание на функционалностите и възможностите на ЖАР.

## Компилатор и Runtime

### Двоен режим
- AST интерпретатор за прототипиране
- Байткод VM за продукция
- Автоматично превключване

### Pratt Parser
- Елегантна граматика
- Интуитивен приоритет на операторите
- Разширяема синтаксична структура

### Оптимизиран VM
- Стеков компилатор
- 8 нови opcodes за Sprint 3
- Референтно броене с детекция на цикли

### Индексация и срезове
```zhar
масив[0]           # Индекс
масив[1:5]         # Срез
масив[-1]          # Отрицателен индекс
масив[::2]         # Стъпка
```

### Итерация
```zhar
за елемент в масив
    печат елемент
край
```

### Стандартна библиотека
25+ функции в модули `time/`, `io/files/`, `crypto/`, `formats/`

## FFI мостове

### Python Bridge
```zhar
// Математика
резултат = PythonВикай("math.sqrt", [16])
// Резултат: 4.0

// Библиотеки
данни = PythonВикай("requests.get", [url])
```

### Ruby Bridge
```zhar
// Стрингове
текст = RubyВикай("String#upcase", ["hello"])
// Резултат: "HELLO"

// Обработка
низ = RubyВикай("String#strip", ["  Жар  "])
```

### PHP Bridge
```zhar
// Функции
обработен = PHPВикай("strtoupper", ["жар"])
// Резултат: "ЖАР"

// Web функции
резултат = PHPВикай("curl_exec", [handle])
```

**Повече детайли:** [FFI мостове - Пълно ръководство](FFI_BRIDGES_COMPLETE.md)

## Native Backends

### C++ Integration
- VM Memory Integration - Директна интеграция с ЖАР VM
- Hardware Acceleration - SIMD instructions където е възможно
- Auto Fallback - Автоматично връщане към Python при грешки
- Performance Profiling - Детайлни performance metrics

### Go Backend
- ЖАР Number Processing - Нативна обработка на ЖАР числа
- Parallel Computing - Multi-threaded математика
- Memory Optimization - Zero-copy operations където е възможно
- Bulgarian String Processing - Оптимизирана кирилица

### Rust Core
- High-performance Rust backend с PyO3
- SIMD Operations - Оптимизирани векторни операции
- Advanced Optimizations - JIT compilation, memory pools, profiling
- Bulgarian Support - Пълна поддръжка на български ключови думи
- Error Handling - Професионална система за грешки
- Logging - Structured logging с tracing
- Observability - OpenTelemetry + Prometheus metrics

**Повече детайли:** [Rust Build Guide](RUST_BUILD.md)

## Типова система

### Опционална типова проверка
```zhar
zhar check --strict-types мойфайл.zhar
```

### Семантична валидация
```zhar
zhar check --warnings мойфайл.zhar
```

### Типови анотации
```zhar
функция сбор(а: число, б: число) -> число
    връщай а + б
край
```

## Пакетен мениджър (zpm)

```bash
# Инициализация на проект
zhar pkg init

# Добавяне на зависимост
zhar pkg add math=std/math/Математика.zhar

# Заключване на версии
zhar pkg lock

# Vendoring (offline-ready)
zhar pkg vendor
```

**Повече детайли:** [ZPM Ръководство](zpm/README.md)

## CLI инструменти

```bash
zhar run програма.zhar          # Изпълнение
zhar repl                        # Интерактивна конзола
zhar compile -o изход програма   # Компилация до байткод
zhar fmt програма.zhar           # Форматиране
zhar test tests/                 # Тестове
zhar doc std/math                # Документация
```

## Производителност

### Rust Core
- Високопроизводителни модули (PyO3/C-ABI)
- `tracing` + OpenTelemetry/Prometheus
- Профилиране: `cargo flamegraph`, `criterion`, `pprof-rs` endpoint

### Оптимизации (release)
```toml
# Cargo.toml
[profile.release]
opt-level = 3
lto = "thin"
codegen-units = 1
panic = "abort"
debug = 1
```

### Безопасен паралелизъм
- `tokio` с ограничени канали
- `spawn_blocking` за CPU-интензивни задачи
- `loom` тестове за race сценарии

**Повече детайли:** [Performance Guide](PERFORMANCE.md)

