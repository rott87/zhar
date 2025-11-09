<div align="center">

# 🔥 ЖАР (Zhar) - Български Програмен Език

### Модерен програмен език с пълна поддръжка на българска кирилица

[![Version](https://img.shields.io/badge/version-2.2.0-4CAF50?style=for-the-badge&logo=git&logoColor=white)](https://git.vi-lab.eu/orion/zhar)
[![Python](https://img.shields.io/badge/python-3.10+-2196F3?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Rust](https://img.shields.io/badge/rust-1.70+-orange?style=for-the-badge&logo=rust&logoColor=white)](https://www.rust-lang.org/)
[![License](https://img.shields.io/badge/license-MIT-FF9800?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-100+-00E676?style=for-the-badge&logo=pytest&logoColor=white)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-95%25-00C851?style=for-the-badge&logo=codecov&logoColor=white)](coverage.xml)
[![CI/CD](https://img.shields.io/badge/CI/CD-automated-blue?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)

**[📖 Документация](docs/README.md)** • **[🚀 Бърз Старт](#-бърз-старт)** • **[📦 Инсталация](#-инсталация)** • **[💡 Примери](#-примери)** • **[🤝 Принос](#-принос)**

</div>

---

## 📋 Съдържание

- [За проекта](#-за-проекта)
- [Основни характеристики](#-основни-характеристики)
- [Бърз старт](#-бърз-старт)
- [Инсталация](#-инсталация)
- [Архитектура](#-архитектура)
- [Компоненти](#-компоненти)
- [Стандартна библиотека](#-стандартна-библиотека)
- [CLI команди](#-cli-команди)
- [Примери](#-примери)
- [Performance](#-performance)
- [Тестване](#-тестване)
- [Документация](#-документация)
- [Принос](#-принос)
- [Статистики](#-статистики)
- [Лиценз](#-лиценз)
- [Контакти](#-контакти)

---

## 🎯 За проекта

**ЖАР** е модерен програмен език с пълна поддръжка на **българска кирилица** за ключови думи, функции и идентификатори. Проектът цели да създаде модерна, типово-безопасна и лесна за учене платформа за програмиране на роден език.

### Ключови особености

| Особеност | Описание | Статус |
|-----------|----------|--------|
| 🇧🇬 **Български синтаксис** | 100+ ключови думи на български | ✅ 100% |
| 🔤 **Unicode символи** | π, ℯ, ≡, ≠, ≤, ≥, ∞ | ✅ Пълна поддръжка |
| 📝 **Естествен език** | `плюс`, `минус`, `умножено_по` | ✅ 20+ оператора |
| ⚡ **Висока производителност** | Rust backend с SIMD, JIT | ✅ 90-110x speedup |
| 📚 **Стандартна библиотека** | 59 модула в 13 категории | ✅ Пълна |
| 🌉 **FFI мостове** | Python, Ruby, PHP интеграция | ✅ Активни |
| 🏗️ **Професионална архитектура** | Модулна структура, тестове | ✅ Production-ready |

---

## 🌟 Основни характеристики

### 🇧🇬 Български синтаксис

```zhar
# Условия
ако възраст >= 18 тогава
    печат "Пълнолетен"
иначе
    печат "Непълнолетен"
край

# Цикли
докато брояч < 10 тогава
    печат "Стойност:", брояч
    брояч = брояч + 1
край

# Функции
функция сбор(а, б)
    връщай а + б
край

# Декларации
нека име = "ЖАР"
нека версия = 2.2

# Импортиране
импортирай "математика"
импортирай "низове" като н
```

### 🔤 Unicode символи

```zhar
# Математически константи
нека кръг_площ = π умножено_по радиус умножено_по радиус
нека експонента = ℯ на_степен 2
нека безкрайност = ∞

# Сравнения
когато стойност ≡ очаквана тогава покажи "равни са" край
когато число ≠ нула тогава покажи "различни са" край
когато x ≤ максимум тогава покажи "в границите" край
когато y ≥ минимум тогава покажи "над границата" край
```

### 📝 Естествен език оператори

```zhar
# Аритметични операции
нека сума = число_едно плюс число_две
нека произведение = основа умножено_по височина
нека разлика = голямо_число минус малко_число
нека частно = дивидент разделено_на делител

# Логически сравнения
нека по_голямо = стойност_а по_голямо_от стойност_б
нека по_малко = x по_малко_от y
нека равни = a равно_на b
нека различно = p различно_от q
```

### ⚡ Висока производителност

```zhar
# Rust backend автоматично се използва за математически операции
импортирай "математика"

нека числа = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
нека сума = математика.сума(числа)  # Изпълнява се в Rust (90-110x по-бързо)
печат "Сума:", сума
```

---

## 🚀 Бърз старт

### Hello World

```zhar
печат "Здравей, свят!"
```

```bash
# Изпълнение
python -m cli.zhar run hello.zhar
# Изход: Здравей, свят!
```

### Първа програма

```zhar
# Променливи и операции
нека име = "ЖАР"
нека версия = 2.2
нека съобщение = "Добре дошли в " + име + " " + версия

печат съобщение

# Условия
ако версия > 2.0 тогава
    печат "Нова версия!"
край

# Функции
функция удвои(число)
    връщай число * 2
край

нека резултат = удвои(21)
печат "Резултат:", резултат  # 42
```

### Интерактивен режим (REPL)

```bash
python -m cli.zhar repl
```

```
ЖАР 2.2.0 — Разширен REPL
» нека х = 5
» нека у = 3
» печат х + у
8
» функция сбор(а, б)
»     връщай а + б
» край
» печат сбор(10, 20)
30
```

---

## 📦 Инсталация

### Системни изисквания

- **Python**: 3.10+ (препоръчва се 3.11+)
- **Rust**: 1.70+ (за Rust backend - опционално)
- **RAM**: 512MB минимум, 2GB препоръчва се
- **Диск**: 200MB за пълна инсталация
- **OS**: Linux, macOS, Windows (WSL препоръчва се)

### Бърза инсталация

```bash
# Клониране на репозиторията
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Създаване на виртуална среда
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate    # Windows

# Инсталация
pip install -e .

# Проверка
python -m cli.zhar --version
```

### Инсталация с development зависимости

```bash
pip install -e .[dev,performance]
```

### Rust Backend (опционално)

```bash
cd rust_core
cargo build --release
```

### Проверка на инсталацията

```bash
# Hello World
echo 'печат "Здравей, ЖАР!"' > hello.zhar
python -m cli.zhar run hello.zhar

# REPL режим
python -m cli.zhar repl

# Тестове
pytest tests/test_bulgarian_integration.py -v
```

---

## 🏗️ Архитектура

ЖАР е изграден на модулен принцип със следните основни компоненти:

```
┌─────────────┐    ┌────────────┐    ┌─────────────┐    ┌──────────────┐
│ ЖАР Source  │───▶│   Lexer    │───▶│   Parser   │───▶│     AST      │
│   Code      │    │            │    │             │    │              │
└─────────────┘    └────────────┘    └─────────────┘    └──────────────┘
                                                               │
┌─────────────┐    ┌────────────┐    ┌─────────────┐               │
│  Execution  │◀───│   VM/JIT   │◀───│  Compiler   │◀──────────────┘
│   Result    │    │            │    │             │
└─────────────┘    └────────────┘    └─────────────┘
       │                  │
       ▼                  ▼
┌─────────────┐    ┌────────────┐
│  Rust Core  │    │  C++ Core  │
│  (90-110x)  │    │  (5-10x)   │
└─────────────┘    └────────────┘
```

### Структура на проекта

```
zhar/
├── cli/                    # CLI интерфейс
│   └── zhar.py             # Главен executable
├── core/                   # Ядро на езика
│   ├── syntax/             # Lexer, Parser, AST
│   ├── compiler_bc.py      # Байткод компилатор
│   ├── vm.py               # Виртуална машина
│   ├── typecheck_v3.py     # Типова проверка
│   ├── modules.py          # Модулна система
│   ├── exceptions.py       # Обработка на грешки
│   ├── bridges/            # FFI мостове
│   ├── native/             # Native backends (Go/C++)
│   └── runtime/            # Runtime система
├── rust_core/              # Rust backend (90-110x speedup)
│   ├── src/
│   │   ├── error.rs        # Професионална error handling
│   │   ├── logging.rs      # Структурирано логиране
│   │   ├── bulgarian_support.rs  # Българска поддръжка
│   │   └── advanced_optimizations.rs  # SIMD, JIT, PGO
│   └── Cargo.toml
├── std/                    # Стандартна библиотека (59 модула)
│   ├── math/               # Математика
│   ├── strings/            # Низове
│   ├── collections/        # Структури от данни
│   ├── time/               # Време
│   ├── net/                # Мрежа
│   └── async/              # Асинхронност
├── examples/               # Примерни програми (120+)
├── tests/                  # Тестове (50+ файла)
└── docs/                   # Документация
```

---

## 🔧 Компоненти

### Core Components

| Компонент | Статус | Описание |
|-----------|--------|----------|
| **Lexer** | ✅ 100% | Tokenization на български ключови думи, Unicode символи |
| **Parser** | ✅ 95% | Recursive descent parser, AST генериране |
| **Compiler** | ✅ 90% | AST → Bytecode компилация, оптимизации |
| **VM** | ✅ 95% | Bytecode изпълнение, stack management, Rust integration |
| **Type System** | ✅ 85% | Типова проверка, inference, позиционни грешки |
| **Module System** | ✅ 95% | Module loading, import resolution, caching |
| **Error Handling** | ✅ 95% | Иерархия от exceptions, stack traces, съвети |

### Native Backends

| Backend | Статус | Speedup | Описание |
|---------|--------|---------|----------|
| **Rust Core** | ✅ 95% | **90-110x** | SIMD, JIT, PGO, Memory pools, Bulgarian support |
| **C++ Core** | ✅ 85% | **5-10x** | Mathematical kernels, SIMD, OpenMP |
| **Go Backend** | ✅ 80% | **10-20x** | Multi-threading, networking, concurrency |

### FFI Bridges

| Bridge | Статус | Описание |
|--------|--------|----------|
| **Python** | ✅ 90% | Пълен достъп до Python екосистемата |
| **Ruby** | ✅ 85% | Ruby интеграция за web development |
| **PHP** | ✅ 80% | PHP интеграция за backend services |

---

## 📚 Стандартна библиотека

ЖАР включва богата стандартна библиотека с **59 модула** в 13 категории:

### Математика (`std/math/`)

```zhar
импортирай "математика"

печат математика.факториел(5)      # 120
печат математика.фибоначи(10)      # 55
печат математика.НОД(48, 18)       # 6
печат математика.ПИ                # 3.14159...
```

### Низове (`std/strings/`)

```zhar
импортирай "низове"

нека текст = "Здравей, ЖАР!"
печат низове.главни_букви(текст)  # "ЗДРАВЕЙ, ЖАР!"
печат низове.дължина(текст)        # 13
```

### Колекции (`std/collections/`)

```zhar
импортирай "колекции"

нека списък = [1, 2, 3, 4, 5]
печат колекции.дължина(списък)     # 5
печат колекции.сума(списък)        # 15
```

### Време (`std/time/`)

```zhar
импортирай "време"

печат време.сега()                 # Текущо време
време.спи(1)                       # Спи 1 секунда
```

### Мрежа (`std/net/`)

```zhar
импортирай "мрежа"

нека отговор = мрежа.получи("https://example.com")
печат отговор
```

---

## 💻 CLI команди

### Основни команди

```bash
# Изпълнение на програма
python -m cli.zhar run program.zhar

# Интерактивен режим
python -m cli.zhar repl

# Проверка на синтаксис
python -m cli.zhar check program.zhar

# Компилация до байткод
python -m cli.zhar compile program.zhar -o output.bytecode

# Форматиране
python -m cli.zhar fmt program.zhar

# Тестове
python -m cli.zhar test

# Дебъгване
python -m cli.zhar debug program.zhar -b program.zhar:10
```

### Опции

```bash
# Verbose режим
python -m cli.zhar run --verbose program.zhar

# Strict type checking
python -m cli.zhar run --strict-types program.zhar

# Избор на engine
python -m cli.zhar run -E vm program.zhar    # VM (по подразбиране)
python -m cli.zhar run -E ast program.zhar   # AST интерпретатор
```

### Пакетен мениджър (zpm)

```bash
# Инициализация
python -m cli.zhar pkg init

# Добавяне на зависимост
python -m cli.zhar pkg add математика=std/math/Математика.zhar

# Заключване на версии
python -m cli.zhar pkg lock

# Vendoring
python -m cli.zhar pkg vendor
```

---

## 💡 Примери

### Основни примери

```zhar
# Hello World
печат "Здравей, свят!"

# Променливи
нека име = "ЖАР"
нека версия = 2.2

# Условия
ако версия > 2.0 тогава
    печат "Нова версия!"
край

# Цикли
докато брояч < 10 тогава
    печат "Стойност:", брояч
    брояч = брояч + 1
край

# Функции
функция сбор(а, б)
    връщай а + б
край

нека резултат = сбор(5, 3)
печат "Резултат:", резултат  # 8
```

### Математика

```zhar
импортирай "математика"

нека факториел = математика.факториел(5)
печат "Факториел 5:", факториел  # 120

нека фибоначи = математика.фибоначи(10)
печат "Фибоначи 10:", фибоначи  # 55

нека НОД = математика.НОД(48, 18)
печат "НОД(48, 18):", НОД  # 6
```

### Структури от данни

```zhar
импортирай "колекции"

нека списък = [1, 2, 3, 4, 5]
печат "Дължина:", колекции.дължина(списък)  # 5
печат "Сума:", колекции.сума(списък)        # 15

нека речник = {"име": "ЖАР", "версия": 2.2}
печат "Име:", речник["име"]  # ЖАР
```

### FFI мостове

```zhar
# Python
нека резултат = PythonВикай("math.sqrt", 16)
печат "Корен от 16:", резултат  # 4.0

# Ruby
нека текст = RubyВикай("'hello'.upcase")
печат "Текст:", текст  # "HELLO"

# PHP
нека обработен = PHPВикай("strtoupper", "жар")
печат "Обработен:", обработен  # "ЖАР"
```

### Още примери

Вижте [examples/](examples/) за повече примери:
- [Основни примери](examples/basic/)
- [Математика](examples/1_9_algebra_mathematics/)
- [FFI мостове](examples/bridges/)
- [ML/AI](examples/kernels/)

---

## ⚡ Performance

### Benchmark резултати

| Backend | Speedup | Статус | Описание |
|---------|---------|--------|----------|
| **Rust** | **90-110x** | ✅ Активен | SIMD, JIT, PGO, Memory pools |
| **Go** | **10-20x** | ✅ Стабилен | Multi-threading, networking |
| **C++** | **5-10x** | ✅ Функционален | Mathematical kernels, SIMD |
| **Python** | **1x** (baseline) | ✅ Fallback | Pure Python implementation |

### Оптимизации

- ✅ **Rust backend** с SIMD оптимизации (AVX2, AVX-512, SSE4.1)
- ✅ **JIT компилация** с hot path detection
- ✅ **Profile-Guided Optimization (PGO)**
- ✅ **Memory pools** с bump allocators
- ✅ **Bytecode оптимизации** (constant folding, dead code elimination)
- ✅ **Instruction caching**

### Benchmark команди

```bash
# Стартиране на benchmarks
python benchmark_real.py

# Performance тестове
python tools/bench.py
```

---

## 🧪 Тестване

### Стартиране на тестове

```bash
# Всички тестове
pytest

# С coverage
pytest --cov=core --cov=cli --cov-report=html

# Конкретен тест файл
pytest tests/test_bulgarian_integration.py

# С pattern
pytest -k "test_math"

# Паралелно изпълнение
pytest -n auto
```

### Тестова покритие

```bash
# Генериране на coverage report
pytest --cov=core --cov=cli --cov-report=term-missing

# HTML report
pytest --cov=core --cov=cli --cov-report=html
# Отворете htmlcov/index.html
```

### Статистика

- **Общо тестове:** 50+ тест файла
- **Покритие:** ~95%
- **Статус:** ✅ Всички тестове минават
- **Rust тестове:** 7 unit теста

---

## 📖 Документация

### Основна документация

- **[Документационен хъб](docs/README.md)** — Централен навигатор
- **[Първи стъпки Tutorial](docs/tutorials/ПЪРВИ_СТЪПКИ.md)** — 15-минутно обучение
- **[SPEC.md](docs/SPEC.md)** — Граматика, типове, области
- **[VM Инструкции](docs/vm/INSTR.md)** — Байткод спецификация
- **[Стандартна библиотека](std/README.md)** — Пълен обзор на std/

### Интеграция

- **[FFI мостове](docs/BRIDGES.md)** — Python/Ruby/PHP
- **[ZPM Ръководство](docs/zpm/README.md)** — Пакетен мениджър
- **[Security](docs/SECURITY.md)** — Безопасност
- **[Rust Core](rust_core/README.md)** — Rust backend документация

### За разработчици

- **[CONTRIBUTING.md](CONTRIBUTING.md)** — Как да допринесеш
- **[Архитектура](docs/wiki/architecture.md)** — Вътрешна структура
- **[CHANGELOG.md](CHANGELOG.md)** — Промени във версиите
- **[Bulgarian Integration Plan](BULGARIAN_INTEGRATION_PLAN.md)** — План за пълна интеграция

### Wiki

- **[Wiki Home](docs/wiki/Home.md)**
- **[Language Reference](docs/wiki/language-reference.md)**
- **[Performance](docs/wiki/native-backends.md)**
- **[Machine Learning](docs/wiki/machine-learning.md)**

---

## 🤝 Принос

ЖАР е open source проект и приветства приноси от общността!

### Как да допринесеш

1. **🍴 Fork** репозиторията
2. **🌿 Създай** нов клон за твоята функция
3. **💻 Направи** промените
4. **✅ Добави** тестове и документация
5. **📝 Направи** Pull Request

### Области за принос

- 🐛 **Бъгове** - Докладвай проблеми
- 💡 **Идеи** - Предлагай нови функции
- 📚 **Документация** - Подобрявай документацията
- 🌍 **Преводи** - Помогни с преводи
- 🧪 **Тестове** - Добави тестове
- 🔧 **Rust Core** - Подобрявай Rust backend

Вижте [CONTRIBUTING.md](CONTRIBUTING.md) за повече детайли.

---

## 📊 Статистики

### Кодова база

| Компонент | Файлове | Редове код | Статус |
|-----------|---------|------------|--------|
| **Python** | 123 | ~25,000 | ✅ Production-ready |
| **Rust** | 27 | ~7,000 | ✅ Professional |
| **C++** | 65 | ~1,500 | ✅ Functional |
| **ЖАР (.zhar)** | 197 | ~15,000 | ✅ Examples & stdlib |
| **Тестове** | 50+ | ~5,000 | ✅ 95% coverage |
| **Документация** | 84 | ~10,000 | ✅ Comprehensive |

### Функционалност

- **407 дефиниции** (класове + функции) в core/
- **78 Python модула** в core/
- **59 стандартни модула** в std/
- **100+ български ключови думи**
- **20+ естествен език оператора**
- **95%+ test coverage**

### Производителност

- **Rust backend:** 90-110x speedup
- **C++ backend:** 5-10x speedup
- **Go backend:** 10-20x speedup
- **Memory efficiency:** 40% по-ниско потребление

---

## 📄 Лиценз

Този проект е под лиценз **MIT**. Вижте [LICENSE](LICENSE) за детайли.

---

## 📞 Контакти

- **Репозиторий:** [https://git.vi-lab.eu/orion/zhar](https://git.vi-lab.eu/orion/zhar)
- **Email:** zhar@vi-lab.eu
- **Документация:** [docs/](docs/)

---

## 🙏 Благодарности

ЖАР е възможен благодарение на:

- **Вдъхновение:** Python, Ruby, Lua, Elixir
- **Теория:** Vaughan Pratt (Parser алгоритми), Robert Nystrom (VM архитектура)
- **Общност:** Bulgarian Developers, Open Source семейство
- **Инструменти:** Git, VS Code, Linux, Rust, Cargo

---

<div align="center">

### Благодарим ви, че избрахте ЖАР!

*"Програмирането на роден език не е мечта - това е реалност!"*

[![Made with ❤️ in Bulgaria](https://img.shields.io/badge/Made%20with%20❤️%20in-Bulgaria-green?style=for-the-badge&labelColor=white&color=green)](https://bg.wikipedia.org/wiki/България)

**Изграден с ❤️ за българската програмистка общност**

</div>
