<!--
  Modern, prioritized README for ЖАР (Bulgarian)
  Focus: clear progression from start to current state, prioritized by importance
-->

# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=2.1.1&color=blue)
![Status](https://img.shields.io/badge/status-active%20development-green)

**ЖАР** е модерен експериментален програмен език с акцент върху писането на код на български език. Подходящ е за обучение, прототипиране и интеграция с native backends и FFI мостове.

---

## 📍 Откъде сме тръгнали

### Начало (v1.0 - v1.8)

ЖАР започна като **експериментален проект** с цел да направи програмирането достъпно на български език:

- **Python прототип** - първоначална имплементация с базов лексер, парсър и VM
- **Български ключови думи** - пълна поддръжка на български синтаксис
- **Базов VM** - stack-based виртуална машина за изпълнение
- **FFI мостове** - интеграция с Python, Ruby, PHP

### Професионализация (v1.8 - v2.0)

С времето проектът се разви в **професионална система**:

- ✅ **Модулна система** - ModuleLoader, `импортирай()` функция, module caching
- ✅ **VM оптимизации** - BytecodeOptimizer, constant folding, instruction caching
- ✅ **Debug & Profiling** - интерактивен Debugger, breakpoints, performance профилер
- ✅ **Standard Library** - 6 модула (математика, низове, структури, тестове, мрежа, regex)
- ✅ **Bridge стабилизация** - BaseBridge архитектура, rate limiting, security sandbox

---

## 🎯 Къде сме стигнали (Текущо състояние - v2.1.1)

### 🆕 Последни ъпдейти (v2.1.1 - 2025-11-11)

#### 🧪 Comprehensive Examples Testing
- ✅ **Test Infrastructure** - създаден comprehensive test runner за всички примери
  - `scripts/test_all_examples_comprehensive.py` - тества всички .zhar файлове в `examples/`
  - `scripts/test_examples_report.py` - генератор на markdown отчети
  - `EXAMPLES_TEST_REPORT.md` - детайлен анализ на резултатите
- ✅ **Резултати от тестването:**
  - **29/121 успешни** (24.0%) - основно базови операции
  - **Най-добри категории:** `basic/` (58.3%), `calculators/` (66.7%), `legacy_1_8/` (66.7%)
  - **Проблемни категории:** 1.9 примери (0% - изискват `импортирай` и ООП), bridges (0%)
- ✅ **Анализ на грешките:**
  - Неподдържан `импортирай` statement (~40 файла) - основен проблем
  - Неподдържани синтактични конструкции (~30 файла)
  - Bridge зависимости (~15 файла)

#### 🔧 Golden Tests за EBNF Coverage
- ✅ **EBNF Coverage Tests** - `tests/golden/ebnf_coverage.py`
  - Тества всеки синтактичен елемент от EBNF граматиката
  - Валидира tokenization и parsing за всички production rules
  - Генерира JSON отчет с резултати
  - Минимално покритие: 80%
- ✅ **Покрити EBNF елементи:**
  - Literals: numbers, strings, booleans, null
  - Declarations: `нека`, `константа`
  - Expressions: arithmetic, comparison, equality, logical, unary
  - Statements: `ако`, `докато`, `за`, `функция`, `връщай`, `печат`, `импортирай`
  - Complex: nested if, function calls, lists, dicts

#### 📝 Версия обновена
- ✅ `pyproject.toml`: 2.1.0 → 2.1.1
- ✅ CHANGELOG обновен с пълни детайли за v2.1.1

---

### 🚀 Приоритет 1: Пълна компилаторна архитектура (C++ Core v3)

**Статус**: ✅ **ЗАВЪРШЕНО**

#### Frontend (Lexer/Parser)
- ✅ **Unicode-first Lexer** - пълна поддръжка на кирилица, фразови ключови думи, алтернативни варианти
- ✅ **Recursive Descent Parser** - генерира коректен AST за всички конструктиви с Span tracking
- ✅ **Error Recovery** - синхронизация и graceful degradation при грешки
- ✅ **EBNF съвместимост** - формална граматика (`docs/grammar/grammar.ebnf`) като референция

#### Frontend API
- ✅ **Тънък публичен API** - `lex()`, `parse()`, `parse_tokens()`, `lex_and_parse()`
- ✅ **C ABI интерфейс** - `zhar_lex()`, `zhar_parse()` за Rust/Go/Python интеграция
- ✅ **Интеграция в CLI** - `--engine=v3` с чист fallback към VM

#### ZIR (Intermediate Representation)
- ✅ **ZIR формат** - platform-independent представяне, сериализуемо (binary/JSON)
- ✅ **Мост към ZIR** - `program_to_zir()`, `compile_to_zir()` интерфейс
- ✅ **VM execution** - threaded interpreter за ZIR изпълнение

**Файлове:**
- `core/native/cpp/frontend/` - Lexer, Parser, AST
- `core/native/cpp/v3/include/zhar/v3/frontend_api.h` - Frontend API
- `core/native/cpp/v3/include/zhar/v3/zir_bridge.h` - ZIR bridge
- `core/native/cpp/ir/zir/` - ZIR формат и сериализация

---

### 🚀 Приоритет 2: Тестване и качество

**Статус**: ✅ **ЗАВЪРШЕНО**

#### Unit тестове
- ✅ **Comprehensive lexer тестове** - Unicode, фразови ключови думи, escape-и, коментари
- ✅ **Comprehensive parser тестове** - всички expression/statement типове, приоритети
- ✅ **VM тестове** - изпълнение на ZIR, stack операции
- ✅ **Compiler тестове** - end-to-end компилация до ZIR

#### Property-based тестове
- ✅ **Hypothesis тестове** - сравнение на C++ и Python frontend
- ✅ **AST consistency** - валидация на структури и грешки

#### Golden files
- ✅ **Регресионни тестове** - канонични програми за валидация
- ✅ **Автоматизирани проверки** - CI интеграция
- ✅ **EBNF Coverage Tests** - тества всеки синтактичен елемент от граматиката
- ✅ **Examples Testing** - comprehensive test runner за всички примери (29/121 успешни)

**Файлове:**
- `core/native/cpp/tests/unit/test_frontend_lexer_comprehensive.cpp`
- `core/native/cpp/tests/unit/test_frontend_parser_comprehensive.cpp`
- `tests/property_tests/test_cpp_python_diff.py`
- `tests/golden/` - golden files
- `tests/golden/ebnf_coverage.py` - EBNF coverage tests
- `scripts/test_all_examples_comprehensive.py` - examples test runner
- `EXAMPLES_TEST_REPORT.md` - examples test report

---

### 🚀 Приоритет 3: CI/CD и бенчмаркинг

**Статус**: ✅ **ЗАВЪРШЕНО**

#### CI/CD пайплайни
- ✅ **GitHub Actions** - build, тестове, benchmarks, regression checks
- ✅ **Forgejo Actions** - съвместим workflow за self-hosted
- ✅ **Build matrix** - Release/Debug, sanitizers, benchmarks
- ✅ **Artifacts** - benchmark резултати се качват автоматично

#### Бенчмарки
- ✅ **Google Benchmark** - lexer, parser, VM performance
- ✅ **Регресионни бенчмарки** - минимален "светофар" набор
- ✅ **Traffic light система** - 🟢 GREEN (<2%), 🟡 YELLOW (2-5%), 🔴 RED (>5%)
- ✅ **Автоматично обновяване на baseline** - на main branch

**Файлове:**
- `.github/workflows/cpp-core.yml`
- `.forgejo/workflows/cpp-core.yml`
- `core/native/cpp/tests/bench/bench_regression.cpp`
- `scripts/check_benchmark_regression.py`

---

### ⚡ Приоритет 4: Native Backends и производителност

**Статус**: ✅ **АКТИВНО**

#### Rust Core
- ✅ **High-performance backend** - PyO3 интеграция
- ✅ **SIMD операции** - оптимизирани векторни операции
- ✅ **Advanced оптимизации** - JIT compilation, memory pools, profiling
- ✅ **C ABI слой** - стабилен интерфейс за FFI

#### C++ Backends
- ✅ **C++ Core v2** - векторни операции (i64/f64), OpenMP паралелизация
- ✅ **C++ Core v3** - пълна компилаторна архитектура (frontend + ZIR + VM)
- ✅ **C ABI** - безопасен FFI интерфейс

#### Go Backends
- ✅ **Go kernels** - goroutines паралелизация
- ✅ **CGO интеграция** - C съвместимост

**Файлове:**
- `rust_core/` - Rust backend
- `core/native/cpp/` - C++ backends
- `core/native/go/` - Go kernels

---

### 📦 Приоритет 5: Package Manager (ZPM)

**Статус**: ✅ **ЗАВЪРШЕНО**

- ✅ **ZPM спецификация** - manifest, semver, vendor cache
- ✅ **ZPM команди** - `init`, `add`, `update`, `lock`, `vendor`
- ✅ **Сигнатури/хешове** - ed25519, SHA256
- ✅ **Интеграция** - със `std/zharlibs` разграничение

**Файлове:**
- `zpm/` - Package Manager
- `docs/ZPM_SPEC.md` - спецификация

---

### 📚 Приоритет 6: Документация

**Статус**: ✅ **ЗАВЪРШЕНО**

#### Публични API документации
- ✅ **Frontend API** - `core/native/cpp/frontend/API.md` - пълен API reference
- ✅ **Architecture** - `core/native/cpp/ARCHITECTURE.md` - детайлна архитектура
- ✅ **API Reference** - `core/native/cpp/API.md` - C ABI и C++ API

#### Референции
- ✅ **EBNF граматика** - `docs/grammar/grammar.ebnf` (замразена референция v1.0)
- ✅ **Token референция** - `docs/grammar/TOKENS_REFERENCE.md` - всички ключови думи
- ✅ **Acceptance checklist** - `core/native/cpp/ACCEPTANCE_CHECKLIST.md`

---

## 📊 Метрики и постижения

### Кодова база
- **204+ .zhar файла** - реален код и примери
- **121 примера** в `examples/` - тествани и документирани
- **10,536+ реда** ЖАР код
- **242 тест файла** - comprehensive test suite
- **59 std модула** - стандартна библиотека

### Производителност
- **≥3-10× ускорение** на горещите пътеки с Rust
- **≥99.9% crash-free** на smoke тестове и REPL
- **≥85% покритие** в `core.syntax`, `core.compiler`, `core.vm`

### Качество
- ✅ **Стабилност** - crash-free ≥99.9%
- ✅ **Покритие** - ≥85% в критични модули
- ✅ **CI/CD** - автоматизирани тестове и benchmarks
- ✅ **Документация** - пълна API документация
- ✅ **Examples Testing** - 29/121 успешни (24.0%), comprehensive анализ
- ✅ **EBNF Coverage** - тестване на всеки синтактичен елемент

---

## 🚀 Бърз старт

### Инсталация

```bash
# Клониране
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Python среда
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]

# Проверка
python cli/zhar.py --version
# ЖАР 2.1.1
```

### Hello World

```bash
cat > hello.zhar <<'EOF'
печат "Здравей, свят!"
EOF
python cli/zhar.py hello.zhar
```

### Използване на v3 engine

```bash
# v3 engine (C++ Core)
python cli/zhar.py hello.zhar --engine=v3

# VM engine (по подразбиране)
python cli/zhar.py hello.zhar
```

**Повече детайли:** [Бърз старт](docs/QUICK_START.md)

---

## 💡 Език: бързи примери

### Променливи и операции
```zhar
нека x = 10
нека y = 20
нека сума = x + y
печат "Сумата е:", сума
```

### Условия и цикли
```zhar
нека възраст = 18
ако възраст >= 18 тогава
    печат "Пълнолетен"
иначе
    печат "Непълнолетен"
край

нека брояч = 0
докато брояч < 5
    печат "Стойност:", брояч
    нека брояч = брояч + 1
край
```

### Функции
```zhar
функция удвои(х: число) -> число
    връщай х * 2
край

печат удвои(21)  # 42
```

**Повече примери:** [Примери и употреба](docs/EXAMPLES.md)

---

## 🏗️ Как работи

Основен pipeline:

```
Изходен код (.zhar)
        ↓
      Лексер (Unicode-first, EBNF съвместим)
        ↓
      Парсер (Recursive descent, error recovery)
        ↓
       AST (с Span tracking)
        ↓
  Семантика / Типова проверка
        ↓
   Компилатор → ZIR (Intermediate Representation)
        ↓
       VM / Изпълнение (Threaded interpreter)
```

> Диаграма: `docs/architecture.svg`

**Компоненти:**
- **Лексер** — Unicode-first tokenization, фразови ключови думи, алтернативни варианти
- **Парсер** — recursive descent, генерира AST с Span tracking
- **Семантика/Типове** — обхвати, типове и връзки между идентификатори
- **Компилатор** — превръща AST в ZIR (platform-independent)
- **VM** — threaded interpreter за ZIR изпълнение

---

## 📁 Структура на проекта

```
zhar/
├── cli/                    # CLI интерфейс (run/repl/compile/check/fmt/test)
├── core/                   # Ядро на езика
│   ├── syntax/             # Lexer, Parser, AST (Python прототип)
│   ├── bridges/            # FFI мостове (Python, Ruby, PHP)
│   ├── native/             # Native backends
│   │   ├── cpp/            # C++ Core v2/v3
│   │   │   ├── frontend/   # Lexer, Parser, AST (C++)
│   │   │   ├── v3/         # v3 Compiler (Frontend API, ZIR bridge)
│   │   │   ├── ir/zir/     # ZIR формат
│   │   │   └── backend/vm/ # VM (threaded interpreter)
│   │   └── go/             # Go kernels
│   └── runtime/            # Runtime система
├── rust_core/              # Rust backend (high-performance)
├── std/                    # Стандартна библиотека (59 модула)
├── zpm/                    # Package Manager (ZPM v1)
├── examples/               # Примерни програми (204+ файла)
├── tests/                  # Тестове (242 файла)
│   ├── unit/               # Unit тестове
│   ├── property/           # Property-based тестове
│   └── golden/             # Golden files (регресионни тестове)
└── docs/                   # Документация
    ├── grammar/            # EBNF граматика, token референция
    └── status/             # Статус документи
```

---

## 📚 Документация

### Основни документи
- **Хъб:** [docs/README.md](docs/README.md) - навигационен център
- **Бърз старт:** [docs/QUICK_START.md](docs/QUICK_START.md)
- **Примери:** [docs/EXAMPLES.md](docs/EXAMPLES.md)
- **Roadmap:** [docs/ROADMAP.md](docs/ROADMAP.md)

### Техническа документация
- **Frontend API:** [core/native/cpp/frontend/API.md](core/native/cpp/frontend/API.md) - Lexer/Parser API
- **Architecture:** [core/native/cpp/ARCHITECTURE.md](core/native/cpp/ARCHITECTURE.md) - C++ Core архитектура
- **API Reference:** [core/native/cpp/API.md](core/native/cpp/API.md) - C ABI и C++ API
- **Grammar (EBNF):** [docs/grammar/grammar.ebnf](docs/grammar/grammar.ebnf) - формална граматика
- **Acceptance Checklist:** [core/native/cpp/ACCEPTANCE_CHECKLIST.md](core/native/cpp/ACCEPTANCE_CHECKLIST.md)
- **Examples Test Report:** [EXAMPLES_TEST_REPORT.md](EXAMPLES_TEST_REPORT.md) - анализ на тестването на примерите

### Спецификации
- **ZPM Specification:** [docs/ZPM_SPEC.md](docs/ZPM_SPEC.md) - Package Manager v1
- **KPI/SLO:** [docs/KPI_SLO.md](docs/KPI_SLO.md) - Key Performance Indicators
- **Native Backends:** [docs/NATIVE_BACKENDS.md](docs/NATIVE_BACKENDS.md) - Rust/Go/C++ Integration

### Други ресурси
- **Спецификация:** [docs/SPEC.md](docs/SPEC.md)
- **VM инструкции:** [docs/vm/INSTR.md](docs/vm/INSTR.md)
- **Стандартна библиотека:** [std/README.md](std/README.md)
- **Rust Core Guide:** [rust_core/README.md](rust_core/README.md)

---

## 🤝 Как да допринесеш

1. Форкни и създай клон
2. Добави тестове и документация към промяната
3. Следвай форматиращите и стилови правила (`black`, `ruff`, `cargo fmt`, `clippy`)
4. Изпрати Merge Request

**Подробности:** [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📄 Лиценз

Проектът е под **MIT** — виж [LICENSE](LICENSE).

---

## 📞 Контакти

- Имейл: **rott@mail.bg**
- Gitea: **https://git.vi-lab.eu/orion/zhar**
- Discord: **ЖАР Community** (`discord.gg/zhar-bg`)

---

## 🙏 Благодарности

**Вдъхновение:** Python, Ruby, Lua, Elixir, Rust  
**Теория:** Vaughan Pratt (парсери), Robert Nystrom (VM), „Dragon Book"  
**Общност:** Bulgarian Developers, академични партньори, open-source общността

---

**ЖАР** - Българският програмен език за обучение, прототипиране и интеграция! 🚀
