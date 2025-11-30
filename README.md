# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=3.0.2&color=blue)
![Status](https://img.shields.io/badge/status-stable-green)
![Tests](https://img.shields.io/badge/tests-92%20passing-brightgreen)
![Unicode](https://img.shields.io/badge/unicode-UAX%2331%20%7C%20NFC-blue)

**Runtime Status:**
![Rust Core](https://img.shields.io/badge/Rust_Core-Production-brightgreen)
![Python Core](https://img.shields.io/badge/Python_Core-Reference-blue)
![C++ Core](https://img.shields.io/badge/C++_Core-Experimental-yellow)
![Go Core](https://img.shields.io/badge/Go_Core-Experimental-yellow)

**ЖАР** е модерен програмен език с българска синтактика. Подходящ за обучение, прототипиране и професионална разработка.

### ✨ Ново в 3.0.2: Cyrillic Core Hardening

- 🔤 **Пълна Unicode поддръжка** - UAX #31 (XID) идентификатори, NFC нормализация
- 🛡️ **Сигурност** - Homoglyph/confusable detection за предотвратяване на spoofing атаки
- 🌍 **Multi-core** - Unicode функции в Python, Rust, C++, Go ядрата
- 📝 **Unicode политика** - `docs/UNICODE_POLICY.md` с правила за идентификатори

---

## 📋 Съдържание

1. [Инсталация](#-инсталация)
2. [Hello World](#-hello-world)
3. [CLI команди](#-cli-команди)
4. [Примери](#-примери-на-езика)
5. [ZPM (Package Manager)](#-zpm-package-manager)
6. [За образование](#-жар-за-образование)
7. [Архитектура](#-архитектура)
8. [Документация](#-документация)
9. [Статус на проекта](#-статус-на-проекта)

---

## 🚀 Инсталация

### Вариант 1: Стандартна инсталация

```bash
# 1. Клониране
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# 2. Python среда
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# 3. Инсталация
pip install -e ".[dev]"

# 4. Проверка
zhar --version
```

### Вариант 2: Минимална инсталация (за образование)

```bash
git clone --depth 1 https://git.vi-lab.eu/orion/zhar.git
cd zhar
python -m venv .venv && source .venv/bin/activate
pip install -e .  # без dev зависимости
zhar --version
```

### Вариант 3: Docker

```bash
docker-compose up playground
# Отвори http://localhost:5000
```

### Системни изисквания

| Компонент | Минимум | Препоръчително |
|-----------|---------|----------------|
| Python | 3.10+ | 3.11+ |
| RAM | 512 MB | 2 GB |
| Disk | 100 MB | 500 MB |
| OS | Linux, macOS, Windows | Linux |

---

## 👋 Hello World

### Създай файл `hello.zhar`:

```zhar
печат "Здравей, свят!"
```

### Изпълни:

```bash
zhar run hello.zhar
```

### Изход:

```
Здравей, свят!
```

---

## 🛠️ CLI команди

### Основни команди

| Команда | Описание | Пример |
|---------|----------|--------|
| `zhar run <file>` | Изпълнява файл | `zhar run hello.zhar` |
| `zhar repl` | Интерактивен режим | `zhar repl` |
| `zhar check <file>` | Проверка без изпълнение | `zhar check app.zhar` |
| `zhar fmt <file>` | Форматиране | `zhar fmt код.zhar` |
| `zhar test` | Изпълнява тестове | `zhar test` |
| `zhar --version` | Показва версия | `zhar --version` |

### Разширени команди

| Команда | Описание |
|---------|----------|
| `zhar compile <file>` | Компилира до байткод |
| `zhar build <file>` | AOT компилация |
| `zhar profile <file>` | Профилиране |
| `zhar memory <file>` | Анализ на паметта |
| `zhar builtins` | Вградени функции |

### Флагове за безопасност

```bash
zhar run --sandbox app.zhar          # Изолиран режим
zhar run --no-fs app.zhar            # Без файлова система
zhar run --no-net app.zhar           # Без мрежа
zhar run --memory-limit 50MB app.zhar # Лимит памет
zhar run --step-limit 100000 app.zhar # Лимит стъпки
```

---

## 💡 Примери на езика

### Променливи

```zhar
нека име = "Иван"
нека възраст = 25
нека активен = истина

печат "Здравей,", име
```

### Условия

```zhar
нека възраст = 18

ако възраст >= 18 тогава
    печат "Пълнолетен"
иначе
    печат "Непълнолетен"
край
```

### Цикли

```zhar
# while цикъл
нека i = 0
докато i < 5
    печат i
    нека i = i + 1
край

# for цикъл
за x в [1, 2, 3, 4, 5]
    печат x * 2
край
```

### Функции

```zhar
функция факториел(n: число) -> число
    ако n <= 1 тогава
        връщай 1
    край
    връщай n * факториел(n - 1)
край

печат факториел(5)  # 120
```

### Класове

```zhar
клас Точка
    функция нов(x: число, y: число)
        моя.x = x
        моя.y = y
    край
    
    функция разстояние() -> число
        връщай (моя.x ** 2 + моя.y ** 2) ** 0.5
    край
край

нека т = Точка(3, 4)
печат т.разстояние()  # 5.0
```

### Работа с файлове

```zhar
# Четене
нека съдържание = файл.прочети("data.txt")
печат съдържание

# Писане
файл.запиши("output.txt", "Резултат: 42")
```

---

## 📦 ZPM (Package Manager)

### Команди

| Команда | Описание |
|---------|----------|
| `zpm init` | Създава нов проект |
| `zpm add <pkg>` | Добавя зависимост |
| `zpm remove <pkg>` | Премахва зависимост |
| `zpm install` | Инсталира от lock файл |
| `zpm publish` | Публикува пакет |
| `zpm search <query>` | Търси пакети |
| `zpm verify` | Проверява подписи |

### Пример: Създаване на проект

```bash
# Създай проект
zpm init моят_проект
cd моят_проект

# Добави зависимост
zpm add мат@^1.0.0

# Инсталирай
zpm install

# Изпълни
zhar run main.zhar
```

### zhar.toml

```toml
[package]
name = "моят_проект"
version = "1.0.0"
authors = ["Иван Петров <ivan@example.com>"]

[dependencies]
мат = "^1.0.0"
json = "^2.0.0"
```

---

## 🎓 ЖАР за образование

### Инсталация за учебни цели

```bash
git clone --depth 1 https://git.vi-lab.eu/orion/zhar.git
cd zhar
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

### Директории за преподаватели

| Директория | Описание |
|------------|----------|
| `examples/` | 200+ примери |
| `examples/golden/` | Еталонни тестове |
| `std/` | Стандартна библиотека |
| `hero_projects/` | Демо проекти |

### Проверка на студентски решения

```bash
# Единичен тест
zhar run student.zhar > output.txt
diff output.txt expected.txt

# Безопасен режим за изпити
zhar run --sandbox --no-fs --no-net student.zhar
timeout 10 zhar run student.zhar
```

### Примерни задачи по нива

| Ниво | Теми |
|------|------|
| 🟢 Начинаещи | Hello World, аритметика, променливи |
| 🟡 Средно | Условия, цикли, функции, списъци |
| 🔴 Напреднали | Рекурсия, класове, файлове, модули |

---

## 🏗️ Архитектура

```
Изходен код (.zhar)
        ↓
    Лексер (UTF-8, NFC, UAX #31)
        ↓
    Парсер (Recursive descent)
        ↓
      AST
        ↓
  Type Checker + Security (UTS #39)
        ↓
      ZIR
        ↓
  ┌────┴────┐
  ▼         ▼
Python   Rust/C++/Go
  VM      Backend
```

### Компоненти

| Компонент | Път | Технология |
|-----------|-----|------------|
| Python Core | `core/` | Python 3.11+ |
| Rust Core | `rust_core/` | Rust + PyO3 + unicode-ident |
| C++ Core v3 | `core/native/cpp/v3/` | C++23 + ICU |
| Go Core | `core/native/go/` | Go 1.21+ |
| LSP | `lsp/` | Rust + tower-lsp |
| ZPM | `zpm/` | Python |
| CLI | `cli/` | Python + Click |

### Unicode поддръжка (3.0.2+)

| Компонент | UAX #31 | NFC | Confusables | Mixed Script |
|-----------|---------|-----|-------------|--------------|
| Python | ✅ | ✅ | ✅ | ✅ |
| Rust | ✅ | ✅ | ✅ | ✅ |
| C++ v3 | ✅ | ✅ | ⏳ | ⏳ |
| Go | ✅ | ✅ | ✅ | ✅ |
| LSP | ✅ | - | - | - |

---

## 📁 Структура на проекта

### 🔥 Ядро (Core)

| Директория | Файлове | Описание |
|------------|---------|----------|
| `core/` | 60+ .py | Основно Python ядро на езика |
| `core/syntax/` | 9 .py | Лексер, парсер, AST, error handling |
| `core/vm/` | 13 .py | Virtual Machine, frames, builtins, profiler |
| `core/frontend/` | 5 .py | Typed IR, frontend pipeline |
| `core/backend/` | 3 .py | Backend компилация |
| `core/runtime/` | 6 .py | Runtime система |
| `core/bridges/` | 11 .py | FFI мостове (Python, Ruby, PHP) |
| `core/native/cpp/` | 84 .cpp, 53 .h | C++ Core v3 (Lexer, Parser, VM) |
| `core/native/go/` | Go files | Go kernel (experimental) |
| `core/ml/` | 1 .py | ML интеграция (experimental) |
| `core/mlx/` | 5 .py | Apple MLX backend (experimental) |
| `rust_core/` | 139 .rs | High-performance Rust backend с PyO3 |
| `rust_core/src/` | 112 .rs | Основен Rust код |
| `rust_core/benches/` | Benchmarks | Criterion benchmarks |
| `objects/` | 7 .py | Обектен модел (ZharObject, types) |
| `zhar_lib/` | 15 .py | Runtime helpers, utilities, metrics |
| `zhar_core/` | 1 .py | Python stub за Rust интеграция |

### 🛠️ Инструменти (Tools)

| Директория | Файлове | Описание |
|------------|---------|----------|
| `cli/` | 2 .py | CLI интерфейс (zhar.py) |
| `lsp/` | 11 .rs | Language Server Protocol (Rust) |
| `lsp/src/` | 11 .rs | LSP handlers, completions, diagnostics |
| `zpm/` | 14 .py | Package Manager v2.1 |
| `zpm/registry_client.py` | | Registry клиент с mirror/fallback |
| `zpm/security_policies.py` | | Security, signing, trust store |
| `zpm/semver_validation.py` | | Semver 2.0.0 валидация |
| `zpm/cli_v3.py` | | CLI команди (init, add, publish...) |
| `playground/` | 4 files | Legacy web playground |
| `playground_v3/` | 12 files | Web IDE с v3 интеграция |
| `tools/` | 8 .py | doc_generator, linters, converters |
| `scripts/` | 34 .py, 22 .sh | Build, test, deploy скриптове |
| `registry/` | 6 files | Package registry server |
| `assistant/` | 3 .py | AI код помощник (experimental) |

### 📚 Стандартна библиотека (std/)

| Поддиректория | Модули | Описание |
|---------------|--------|----------|
| `std/` | 88 .zhar | Стандартна библиотека |
| `std/math/` | | мат, алгебра, геометрия, статистика |
| `std/text/` | | текст, низове, regex, форматиране |
| `std/data/` | | списъци, речници, множества, опашки |
| `std/io/` | | файлове, вход/изход |
| `std/net/` | | http, tcp, сокети |
| `std/system/` | | процеси, среда, команди |
| `std/logic/` | | булева логика, сравнения |
| `std/bridges/` | | Python, Ruby, PHP интеграция |
| `std/rust/` | 44 .rs | Rust имплементации на std модули |

### 📖 Примери и обучение

| Директория | Файлове | Описание |
|------------|---------|----------|
| `examples/` | 207 .zhar | Примери от начинаещи до напреднали |
| `examples/basic/` | | Hello world, аритметика, променливи |
| `examples/advanced/` | | Класове, модули, async |
| `examples/golden/` | 15 .expect | Golden тестове с очакван изход |
| `examples/bridges/` | | FFI демонстрации |
| `hero_projects/` | 3 проекта | Showcase демо проекти |
| `hero_projects/cli_task_manager/` | | CLI Todo приложение |
| `hero_projects/web_calculator/` | | Уеб калкулатор |
| `hero_projects/iot_sensor_simulator/` | | IoT симулатор |
| `templates/` | 2 files | Starter templates за нови проекти |

### 📝 Документация

| Директория | Файлове | Описание |
|------------|---------|----------|
| `docs/` | 441 .md | Пълна документация |
| `docs/stdlib/bg/` | 86 .md | Български stdlib docs |
| `docs/stdlib/en/` | 86 .md | English stdlib docs |
| `docs/grammar/` | | EBNF граматика |
| `docs/architecture/` | | Техническа архитектура |
| `docs/tutorials/` | | Стъпка по стъпка guides |

### 🧪 Тестове

| Директория | Файлове | Описание |
|------------|---------|----------|
| `tests/` | 88 .py | Python тестове |
| `tests/unit/` | | Unit тестове |
| `tests/integration/` | | Integration тестове |
| `tests/golden/` | | Golden file тестове |
| `tests/zpm/` | | ZPM тестове |
| `tests/lsp/` | | LSP тестове |
| `benchmarks/` | 6 .py | Performance benchmarks |

### ⚙️ Конфигурация

| Файл | Описание |
|------|----------|
| `pyproject.toml` | Python проект конфигурация |
| `Cargo.toml` | Rust проект (в rust_core/, lsp/) |
| `zhar.toml` | ЖАР проект конфигурация |
| `Makefile` | Build команди |
| `docker-compose.yml` | Docker services |
| `mkdocs.yml` | Документация сайт |
| `pytest.ini` | Pytest конфигурация |
| `mypy.ini` | MyPy type checking |
| `rustfmt.toml` | Rust formatting |
| `rust-toolchain.toml` | Rust версия |

### 🌍 Локализация

| Директория | Описание |
|------------|----------|
| `langpacks/` | Езикови пакети (bg.json, en.json) |
| `locales/bg_BG/` | Български gettext преводи |
| `locales/en_US/` | English gettext преводи |

### 📦 Releases и версии

| Директория | Описание |
|------------|----------|
| `releases/` | Release артефакти |
| `releases/lsp/` | LSP builds, VS Code extension |
| `versions/` | Version scripts (38 .sh) |

### 📊 Статистика

| Категория | Брой |
|-----------|------|
| Python файлове | 246+ |
| Rust файлове | 150+ |
| C++ файлове | 137+ |
| ЖАР примери | 207 |
| Тестове | 88 |
| Документация | 441 .md |
| Std модули | 88 |

### 🌳 Пълен скелет на проекта

```
zhar/
│
├── 📄 Конфигурация (root)
│   ├── pyproject.toml          # Python пакет
│   ├── Cargo.toml              # Rust workspace
│   ├── zhar.toml               # ЖАР проект
│   ├── Makefile                # Build команди
│   ├── docker-compose.yml      # Docker services
│   ├── mkdocs.yml              # Docs сайт
│   ├── pytest.ini              # Pytest
│   ├── mypy.ini                # Type checking
│   ├── rustfmt.toml            # Rust format
│   └── rust-toolchain.toml     # Rust версия
│
├── 📄 Документи (root)
│   ├── README.md               # Този файл
│   ├── ECOSYSTEM.md            # Архитектура
│   ├── STABILITY_MATRIX.md     # Стабилност
│   ├── LICENSE                 # MIT лиценз
│   ├── RELEASE.md              # Release notes
│   └── CHANGELOG*.md           # История
│
├── 🔥 core/                    # PYTHON ЯДРО
│   ├── __init__.py
│   ├── lexer.py                # Лексер
│   ├── parser.py               # Парсер
│   ├── compiler.py             # Компилатор
│   ├── bytecode.py             # Bytecode дефиниции
│   ├── vm.py                   # Virtual Machine
│   ├── types.py                # Типова система
│   ├── exceptions.py           # Грешки
│   ├── repl.py                 # REPL
│   │
│   ├── syntax/                 # Синтаксис
│   │   ├── lexer.py            # Tokenizer
│   │   ├── parser.py           # AST builder
│   │   ├── ast.py              # AST nodes
│   │   ├── tokens.py           # Token types
│   │   └── error_handler.py    # Error recovery
│   │
│   ├── vm/                     # Virtual Machine
│   │   ├── frame.py            # Call frames
│   │   ├── builtins.py         # Вградени функции
│   │   ├── memory.py           # Memory management
│   │   ├── profiler.py         # Profiling
│   │   └── imports.py          # Module loader
│   │
│   ├── frontend/               # Frontend pipeline
│   │   ├── typed_ir.py         # Typed IR
│   │   └── pipeline.py         # Compilation pipeline
│   │
│   ├── backend/                # Backend
│   │   └── compiler.py         # IR → Bytecode
│   │
│   ├── runtime/                # Runtime
│   │   ├── values.py           # Runtime values
│   │   └── gc.py               # Garbage collector
│   │
│   ├── bridges/                # FFI Мостове
│   │   ├── base_bridge.py      # Base class
│   │   ├── python_bridge.py    # Python interop
│   │   ├── ruby_bridge.py      # Ruby interop
│   │   └── php_bridge.py       # PHP interop
│   │
│   ├── native/                 # Native backends
│   │   ├── cpp/                # C++ Core v3
│   │   │   ├── frontend/       # Lexer, Parser
│   │   │   ├── backend/        # VM
│   │   │   ├── ir/             # ZIR
│   │   │   ├── semantics/      # Type checker
│   │   │   ├── ffi/            # C ABI
│   │   │   └── v3/             # V3 архитектура
│   │   │
│   │   └── go/                 # Go kernel
│   │       └── core_go/        # Go модули
│   │
│   ├── ml/                     # ML (experimental)
│   └── mlx/                    # Apple MLX (experimental)
│
├── 🦀 rust_core/               # RUST BACKEND
│   ├── Cargo.toml
│   ├── src/
│   │   ├── lib.rs              # Main library
│   │   ├── lexer.rs            # Rust лексер
│   │   ├── parser.rs           # Rust парсер
│   │   ├── vm.rs               # Rust VM
│   │   ├── compiler.rs         # Компилатор
│   │   ├── types.rs            # Типове
│   │   ├── error.rs            # Грешки
│   │   ├── grammar/            # Grammar module
│   │   ├── interop/            # Python interop
│   │   └── services/           # LSP services
│   ├── benches/                # Benchmarks
│   ├── tests/                  # Integration tests
│   └── fuzz/                   # Fuzz testing
│
├── 🛠️ cli/                     # CLI ИНТЕРФЕЙС
│   ├── __init__.py
│   └── zhar.py                 # Main CLI (Click)
│
├── 📦 zpm/                     # PACKAGE MANAGER
│   ├── __init__.py
│   ├── cli_v3.py               # CLI команди
│   ├── resolver.py             # Dependency resolver
│   ├── lockfile.py             # Lock файл
│   ├── vendor.py               # Vendor cache
│   ├── registry_client.py      # Registry клиент
│   ├── security_policies.py    # Security
│   ├── semver_validation.py    # Semver 2.0.0
│   └── signing.py              # Package signing
│
├── 🔧 lsp/                     # LANGUAGE SERVER
│   ├── Cargo.toml
│   └── src/
│       ├── main.rs             # LSP entry
│       ├── server.rs           # Server impl
│       ├── completions.rs      # Autocomplete
│       ├── hover.rs            # Hover info
│       ├── diagnostics.rs      # Diagnostics
│       ├── code_actions.rs     # Quick fixes
│       └── goto.rs             # Go-to definition
│
├── 📚 std/                     # СТАНДАРТНА БИБЛИОТЕКА
│   ├── math/                   # Математика
│   │   ├── мат.zhar
│   │   ├── алгебра.zhar
│   │   └── статистика.zhar
│   ├── text/                   # Текст
│   │   ├── текст.zhar
│   │   └── regex.zhar
│   ├── data/                   # Структури
│   │   ├── списъци.zhar
│   │   ├── речници.zhar
│   │   └── множества.zhar
│   ├── io/                     # Вход/Изход
│   │   └── файлове.zhar
│   ├── net/                    # Мрежа
│   │   ├── http.zhar
│   │   └── tcp.zhar
│   ├── system/                 # Система
│   │   └── процеси.zhar
│   ├── logic/                  # Логика
│   │   └── булева.zhar
│   ├── bridges/                # FFI
│   │   ├── Python.zhar
│   │   ├── Ruby.zhar
│   │   └── PHP.zhar
│   └── rust/                   # Rust impl
│       └── *.rs
│
├── 📖 examples/                # ПРИМЕРИ
│   ├── basic/                  # Начинаещи
│   │   ├── hello.zhar
│   │   └── arithmetic.zhar
│   ├── advanced/               # Напреднали
│   │   ├── classes.zhar
│   │   └── modules.zhar
│   ├── golden/                 # Golden тестове
│   │   ├── *.zhar
│   │   └── *.expect
│   ├── bridges/                # FFI примери
│   ├── calculators/            # Калкулатори
│   └── tutorial/               # Tutorials
│
├── 🏆 hero_projects/           # SHOWCASE
│   ├── cli_task_manager/       # CLI Todo
│   │   ├── README.md
│   │   └── main.zhar
│   ├── web_calculator/         # Web калкулатор
│   │   ├── README.md
│   │   ├── main.zhar
│   │   └── static/
│   └── iot_sensor_simulator/   # IoT демо
│       ├── README.md
│       └── main.zhar
│
├── 📝 docs/                    # ДОКУМЕНТАЦИЯ
│   ├── README.md               # Навигация
│   ├── QUICK_START.md          # Бърз старт
│   ├── grammar/
│   │   └── grammar.ebnf        # EBNF
│   ├── stdlib/
│   │   ├── bg/                 # БГ docs
│   │   └── en/                 # EN docs
│   ├── tutorials/              # Guides
│   └── architecture/           # Техническа
│
├── 🧪 tests/                   # ТЕСТОВЕ
│   ├── unit/                   # Unit tests
│   ├── integration/            # Integration
│   ├── golden/                 # Golden files
│   ├── semantic/               # Semantic tests
│   ├── syntax/                 # Syntax tests
│   ├── zpm/                    # ZPM tests
│   └── lsp/                    # LSP tests
│
├── ⚙️ scripts/                 # СКРИПТОВЕ
│   ├── build_*.sh              # Build scripts
│   ├── test_*.py               # Test runners
│   └── deploy_*.sh             # Deploy scripts
│
├── 🎮 playground/              # WEB IDE
│   └── playground_v3/
│       ├── server.py           # Flask server
│       └── static/             # Frontend
│
├── 📦 registry/                # PACKAGE REGISTRY
│   ├── server.py               # Registry server
│   └── packages/               # Package storage
│
├── 🌍 locales/                 # ЛОКАЛИЗАЦИЯ
│   ├── bg_BG/                  # Български
│   └── en_US/                  # English
│
├── 🧰 tools/                   # ИНСТРУМЕНТИ
│   ├── doc_generator.py        # Doc gen
│   └── linters/                # Linting tools
│
├── 📊 benchmarks/              # BENCHMARKS
│   ├── vm_benchmarks.py
│   └── rust_vs_python_vm.py
│
├── 🗂️ objects/                 # ОБЕКТЕН МОДЕЛ
│   └── *.py                    # ZharObject, types
│
├── 📦 releases/                # RELEASES
│   └── lsp/
│       ├── vscode/             # VS Code ext
│       └── neovim/             # Neovim config
│
└── 📁 Други
    ├── archive/                # Архив
    ├── templates/              # Templates
    ├── config/                 # Samples
    └── versions/               # Version scripts
```

---

## 📚 Документация

| Документ | Описание |
|----------|----------|
| [ECOSYSTEM.md](ECOSYSTEM.md) | Архитектура на екосистемата |
| [STABILITY_MATRIX.md](STABILITY_MATRIX.md) | Матрица за стабилност |
| [docs/QUICK_START.md](docs/QUICK_START.md) | Бърз старт |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | Примери |
| [docs/ZPM_SPEC.md](docs/ZPM_SPEC.md) | ZPM спецификация |
| [docs/grammar/grammar.ebnf](docs/grammar/grammar.ebnf) | EBNF граматика |
| [docs/UNICODE_POLICY.md](docs/UNICODE_POLICY.md) | Unicode политика (UAX #31, NFC, UTS #39) |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | История на промените |

---

## 📊 Статус на проекта

| Компонент | Статус |
|-----------|--------|
| Език (Lexer/Parser/VM) | ✅ Stable |
| Type System | ✅ Stable |
| CLI | ✅ Stable |
| ZPM | ✅ Stable v2.1 |
| LSP | ✅ Stable |
| Rust Core | ✅ Stable |
| Playground | ⚠️ Beta |
| Registry | ⚠️ Beta |

### Производителност

| Метрика | Стойност |
|---------|----------|
| vs CPython | 5-50x по-бърз |
| С кеширане | 90-95% по-бързо |
| Памет | 30-40% по-малко |

---

## 🤝 Принос

```bash
# 1. Форкни и клонирай
git clone https://git.vi-lab.eu/YOUR_USER/zhar.git

# 2. Създай branch
git checkout -b feature/моята-функция

# 3. Направи промени и тестове
pytest tests/

# 4. Lint
ruff check . && black core zpm tests

# 5. Commit и push
git commit -m "feat: добавена нова функция"
git push origin feature/моята-функция
```

---

## 📞 Контакти

| Канал | Адрес |
|-------|-------|
| Git | https://git.vi-lab.eu/orion/zhar |
| Email | rott@mail.bg |
| Discord | ЖАР Community |

---

## 📄 Лиценз

MIT License - вижте [LICENSE](LICENSE)

---

**ЖАР** - Българският програмен език! 🇧🇬🔥
