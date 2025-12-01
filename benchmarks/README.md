# 📊 ЖАР Benchmark Suite

Официалната benchmark suite за измерване на производителността на ЖАР.

## 🚀 Бърз старт

```bash
# Изпълни всички benchmarks
python benchmarks/run_all.py

# Само конкретна категория
python benchmarks/run_all.py --category compute

# Сравни runtimes
python benchmarks/run_all.py --compare rust python

# JSON изход
python benchmarks/run_all.py --json > results.json
```

## 📁 Структура

```
benchmarks/
├── README.md
├── run_all.py           # Главен runner
├── config.toml          # Конфигурация
├── suites/
│   ├── compute.py       # CPU-intensive тестове
│   ├── memory.py        # Memory тестове
│   ├── strings.py       # String операции
│   ├── collections.py   # List/Dict операции
│   ├── io.py            # File I/O тестове
│   └── unicode.py       # Unicode операции
└── results/
    └── *.json           # Исторически резултати
```

## 📋 Категории

| Категория | Описание | Тестове |
|-----------|----------|---------|
| `compute` | CPU-intensive | fibonacci, primes, sort |
| `memory` | Памет | allocation, gc |
| `strings` | Низове | concat, search, replace |
| `collections` | Колекции | list ops, dict ops |
| `io` | Файлове | read, write |
| `unicode` | Unicode | normalization, validation |

## 📈 Резултати

Последни резултати: `benchmarks/results/latest.json`

### Примерен изход

```
ЖАР Benchmark Suite v1.0
========================

Runtime: rust_core
Python: 3.11.0
Date: 2024-12-01

COMPUTE
-------
fibonacci(35)    :   45.2ms (±2.1ms)
primes(10000)    :  123.4ms (±5.3ms)
quicksort(100K)  :   89.1ms (±3.2ms)

STRINGS
-------
concat(100K)     :   12.3ms (±0.8ms)
search(1M)       :    5.6ms (±0.3ms)
replace(100K)    :   23.4ms (±1.2ms)

SUMMARY
-------
Total time: 1.234s
Benchmarks: 12
Passed: 12
```

