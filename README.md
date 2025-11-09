<div align="center">

# 🔥 ЖАР (Zhar) - Български Програмен Език

### Модерен програмен език с пълна поддръжка на българска кирилица

[![Version](https://img.shields.io/badge/version-2.1.0-4CAF50?style=for-the-badge&logo=git&logoColor=white)](https://git.vi-lab.eu/orion/zhar)
[![Python](https://img.shields.io/badge/python-3.10+-2196F3?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-FF9800?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-100+-00E676?style=for-the-badge&logo=pytest&logoColor=white)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-95%25-00C851?style=for-the-badge&logo=codecov&logoColor=white)](coverage.xml)
[![CI/CD](https://img.shields.io/badge/CI/CD-automated-blue?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)

[![Български](https://img.shields.io/badge/Български-FF5722?style=flat-square&logoColor=white)](docs/bg/)
[![OOP](https://img.shields.io/badge/Object_Oriented-9C27B0?style=flat-square&logoColor=white)](docs/)
[![Performance](https://img.shields.io/badge/Performance-FFC107?style=flat-square&logoColor=white)](benchmark_results.json)
[![Type Safe](https://img.shields.io/badge/Type_Safe-607D8B?style=flat-square&logoColor=white)](core/typecheck_v3.py)
[![Rust](https://img.shields.io/badge/Rust_Core-активен-success?style=flat-square&logo=rust&logoColor=white)](rust_core/)

**[📖 Документация](docs/README.md)** • **[🚀 Бърз Старт](#бърз-старт)** • **[📦 Инсталация](#инсталация)** • **[💡 Примери](#примери)** • **[🤝 Принос](#принос)**

</div>

---

## 📋 Съдържание

- [За проекта](#за-проекта)
- [Основни характеристики](#основни-характеристики)
- [Бърз старт](#бърз-старт)
- [Инсталация](#инсталация)
- [Архитектура](#архитектура)
- [Компоненти](#компоненти)
- [Стандартна библиотека](#стандартна-библиотека)
- [CLI команди](#cli-команди)
- [Примери](#примери)
- [Тестване](#тестване)
- [Документация](#документация)
- [Performance](#performance)
- [Принос](#принос)
- [Лиценз](#лиценз)
- [Контакти](#контакти)

---

## 🎯 За проекта

**ЖАР** е модерен програмен език с пълна поддръжка на **българска кирилица** за ключови думи, функции и идентификатори. Проектът цели да създаде модерна, типово-безопасна и лесна за учене платформа за програмиране на роден език.

### Ключови особености:

- ✅ **Пълен български синтаксис** - Програмирайте изцяло на български
- ✅ **Unicode символи** - Поддръжка на математически символи (π, ℯ, ≡, ≠, ≤, ≥)
- ✅ **Естествен език оператори** - `плюс`, `минус`, `умножено_по`, `по_голямо_от`
- ✅ **Високи производителности** - Rust backend с 90-110x speedup
- ✅ **Богата стандартна библиотека** - 59 модула покриващи всички основни области
- ✅ **FFI мостове** - Интеграция с Python, Ruby, PHP
- ✅ **Професионална архитектура** - Модулна структура, добра документация

---

## 🌟 Основни характеристики

### Български синтаксис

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

# Математика с Unicode
нека площ = π умножено_по радиус умножено_по радиус
нека е_равно = стойност ≡ очаквана
```

### Unicode символи

```zhar
# Математически константи
нека кръг_площ = π умножено_по радиус умножено_по радиус
нека експонента = ℯ на_степен 2

# Сравнения
когато стойност ≡ очаквана тогава покажи "равни са" край
когато число ≠ нула тогава покажи "различни са" край
когато x ≤ максимум тогава покажи "в границите" край
```

### Естествен език оператори

```zhar
# Аритметични операции
нека сума = число_едно плюс число_две
нека произведение = основа умножено_по височина
нека разлика = голямо_число минус малко_число

# Логически сравнения
нека по_голямо = стойност_а по_голямо_от стойност_б
нека по_малко = x по_малко_от y
нека равни = a равно_на b
```

---

## 🚀 Бърз старт

### Hello World

```zhar
печат "Здравей, свят!"
```

```bash
# Изпълнение
python cli/zhar.py hello.zhar
# Изход: Здравей, свят!
```

### Първа програма

```zhar
# Променливи и операции
нека име = "ЖАР"
нека версия = 2.1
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
python cli/zhar.py repl
```

```
ЖАР 2.1.0 — Разширен REPL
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
- **RAM**: 512MB минимум, 2GB препоръчва се
- **Диск**: 100MB за базовата инсталация
- **OS**: Linux, macOS, Windows (WSL препоръчва се за Windows)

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
python cli/zhar.py --version
```

### Инсталация с development зависимости

```bash
pip install -e .[dev,performance]
```

### Проверка на инсталацията

```bash
# Основни тестове
python cli/zhar.py test --coverage

# Hello World
echo 'печат "Здравей, ЖАР!"' > hello.zhar
python cli/zhar.py run hello.zhar

# REPL режим
python cli/zhar.py repl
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
├── std/                    # Стандартна библиотека
│   ├── math/               # Математика
│   ├── strings/            # Низове
│   ├── collections/        # Структури от данни
│   ├── time/               # Време
│   ├── net/                # Мрежа
│   └── async/              # Асинхронност
├── rust_core/              # Rust backend
├── examples/               # Примерни програми
├── tests/                  # Тестове
└── docs/                   # Документация
```

---

## 🔧 Компоненти

### 1. Lexer (`core/lexer.py`, `core/syntax/lexer.py`)

**Статус:** ✅ Стабилен (95%)

- Tokenization на български ключови думи
- Поддръжка на Unicode символи
- Regex-based token matching
- Позиционна информация за грешки

### 2. Parser (`core/parser.py`, `core/syntax/parser.py`)

**Статус:** ✅ Стабилен (90%)

- Recursive descent parser
- AST генериране
- Поддръжка на всички основни конструкции

### 3. Compiler (`core/compiler.py`, `core/compiler_bc.py`)

**Статус:** ✅ Функционален (85%)

- AST → Bytecode компилация
- Stack-based bytecode генериране
- Оптимизации (constant folding, dead code elimination)

### 4. Virtual Machine (`core/vm.py`)

**Статус:** ✅ Стабилен (92%)

- Bytecode изпълнение
- Stack management
- Function calls и closures
- Memory management
- Rust integration за performance

### 5. Type System (`core/typecheck_v3.py`)

**Статус:** ✅ Функционален (80%)

- Типова проверка (строг и permissive режим)
- Type inference
- Позиционни грешки
- Предложения за корекция

### 6. Module System (`core/modules.py`)

**Статус:** ✅ Функционален (92%)

- Module loading и caching
- Import resolution
- Search paths
- Circular dependency detection

### 7. Error Handling (`core/exceptions.py`)

**Статус:** ✅ Професионален (88%)

- Иерархия от exception класове
- Stack trace генериране
- Позиционна информация
- Съвети за решаване на проблеми

### 8. Native Backends

#### Rust Integration (`rust_core/`, `core/rust_integration.py`)
**Статус:** ✅ Активен (90%)

- High-performance backend
- SIMD оптимизации
- JIT компилация
- Parallel processing
- **90-110x speedup** спрямо Python

#### Go Backend (`core/native/go/`)
**Статус:** ✅ Стабилен (85%)

- Go kernels за математика
- Multi-threading
- Memory safety
- Panic recovery

#### C++ Backend (`core/native/cpp/`)
**Статус:** ✅ Функционален (80%)

- C++ kernels
- VM integration
- Hardware acceleration
- Auto fallback

### 9. Bridge System (`core/bridges/`)

**Статус:** ✅ Функционален (85%)

Поддържани езици:
- **Python** (`python_bridge.py`, `python_safe.py`)
- **Ruby** (`ruby_bridge.py`)
- **PHP** (`php_bridge.py`)

Функционалност:
- FFI извиквания
- Security profiles (strict/sandboxed/open)
- Error handling
- Timeout protection

---

## 📚 Стандартна библиотека

ЖАР включва богата стандартна библиотека с **59 модула**:

### Математика (`std/math/`)

```zhar
импортирай математика

печат математика.факториел(5)      # 120
печат математика.фибоначи(10)      # 55
печат математика.НОД(48, 18)       # 6
печат математика.ПИ                # 3.14159...
```

### Низове (`std/strings/`)

```zhar
импортирай низове

нека текст = "Здравей, ЖАР!"
печат низове.главни_букви(текст)  # "ЗДРАВЕЙ, ЖАР!"
печат низове.дължина(текст)        # 13
```

### Колекции (`std/collections/`)

```zhar
импортирай колекции

нека списък = [1, 2, 3, 4, 5]
печат колекции.дължина(списък)     # 5
печат колекции.сума(списък)        # 15
```

### Време (`std/time/`)

```zhar
импортирай време

печат време.сега()                 # Текущо време
време.спи(1)                       # Спи 1 секунда
```

### Мрежа (`std/net/`)

```zhar
импортирай мрежа

нека отговор = мрежа.получи("https://example.com")
печат отговор
```

### Асинхронност (`std/async/`)

```zhar
импортирай асинхронност

асинхронна функция изчакай()
    време.спи(1)
    печат "Готово!"
край
```

---

## 💻 CLI команди

### Основни команди

```bash
# Изпълнение на програма
zhar run program.zhar

# Интерактивен режим
zhar repl

# Проверка на синтаксис
zhar check program.zhar

# Компилация до байткод
zhar compile program.zhar -o output.bytecode

# Форматиране
zhar fmt program.zhar

# Тестове
zhar test

# Дебъгване
zhar debug program.zhar -b program.zhar:10
```

### Опции

```bash
# Verbose режим
zhar run --verbose program.zhar

# Strict type checking
zhar run --strict-types program.zhar

# Избор на engine
zhar run -E vm program.zhar    # VM (по подразбиране)
zhar run -E ast program.zhar   # AST интерпретатор
zhar run -E bg program.zhar    # BG интерпретатор
```

### Пакетен мениджър (zpm)

```bash
# Инициализация
zhar pkg init

# Добавяне на зависимост
zhar pkg add математика=std/math/Математика.zhar

# Заключване на версии
zhar pkg lock

# Vendoring
zhar pkg vendor
```

---

## 💡 Примери

### Основни примери

```zhar
# Hello World
печат "Здравей, свят!"

# Променливи
нека име = "ЖАР"
нека версия = 2.1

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
импортирай математика

нека факториел = математика.факториел(5)
печат "Факториел 5:", факториел  # 120

нека фибоначи = математика.фибоначи(10)
печат "Фибоначи 10:", фибоначи  # 55

нека НОД = математика.НОД(48, 18)
печат "НОД(48, 18):", НОД  # 6
```

### Структури от данни

```zhar
импортирай колекции

нека списък = [1, 2, 3, 4, 5]
печат "Дължина:", колекции.дължина(списък)  # 5
печат "Сума:", колекции.сума(списък)        # 15

нека речник = {"име": "ЖАР", "версия": 2.1}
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
- [Математика](examples/1_9_mathematics/)
- [FFI мостове](examples/bridges/)
- [ML/AI](examples/kernels/)

---

## 🧪 Тестване

### Стартиране на тестове

```bash
# Всички тестове
pytest

# С coverage
pytest --cov=core --cov=cli --cov-report=html

# Конкретен тест файл
pytest tests/test_vm.py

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

- **Общо тестове:** 51 тест файл
- **Покритие:** ~95%
- **Статус:** ✅ Всички тестове минават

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

### За разработчици

- **[CONTRIBUTING.md](CONTRIBUTING.md)** — Как да допринесеш
- **[Архитектура](docs/wiki/architecture.md)** — Вътрешна структура
- **[CHANGELOG.md](CHANGELOG.md)** — Промени във версиите

### Wiki

- **[Wiki Home](docs/wiki/Home.md)**
- **[Language Reference](docs/wiki/language-reference.md)**
- **[Performance](docs/wiki/native-backends.md)**
- **[Machine Learning](docs/wiki/machine-learning.md)**

---

## ⚡ Performance

### Benchmark резултати

| Backend | Speedup | Статус |
|---------|---------|--------|
| **Rust** | 90-110x | ✅ Активен |
| **Go** | 10-20x | ✅ Стабилен |
| **C++** | 5-10x | ✅ Функционален |
| **Python** | 1x (baseline) | ✅ Fallback |

### Оптимизации

- ✅ Rust backend с SIMD оптимизации
- ✅ Bytecode оптимизации
- ✅ Constant folding
- ✅ Dead code elimination
- ✅ Instruction caching

### Benchmark команди

```bash
# Стартиране на benchmarks
python benchmark_real.py

# Performance тестове
python tools/bench.py
```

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

Вижте [CONTRIBUTING.md](CONTRIBUTING.md) за повече детайли.

---

## 📊 Статистики

### Кодова база

- **Python файлове:** 123 основни файла
- **ЖАР файлове (.zhar):** 197 файла
- **Rust файлове (.rs):** 27 файла
- **C++ файлове:** 65 файла
- **Тестове:** 51 тест файл
- **Документация:** 84 markdown файла

### Обем код

- **Python код:** ~23,516 реда
- **Rust код:** ~6,540 реда
- **C++ код:** ~229 реда
- **ЖАР код (.zhar):** ~15,000 реда
- **Общо:** ~45,000 реда код

### Функционалност

- **407 дефиниции** (класове + функции) в core/
- **78 Python модула** в core/
- **59 стандартни модула** в std/
- **95%+ test coverage**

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
- **Инструменти:** Git, VS Code, Linux

---

<div align="center">

### Благодарим ви, че избрахте ЖАР!

*"Програмирането на роден език не е мечта - това е реалност!"*

[![Made with ❤️ in Bulgaria](https://img.shields.io/badge/Made%20with%20❤️%20in-Bulgaria-green?style=for-the-badge&labelColor=white&color=green)](https://bg.wikipedia.org/wiki/България)

**Изграден с ❤️ за българската програмистка общност**

</div>
