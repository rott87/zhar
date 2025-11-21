# Обход на проекта ЖАР (Zhar)

**Дата:** 2025-01-10  
**Версия:** 3.0.0-beta.1

---

## 📋 Резюме

**ЖАР** (Zhar) е модерен програмен език с акцент върху писането на код на български език. Проектът е подходящ за обучение, прототипиране и интеграция с native backends и FFI мостове.

**Основни характеристики:**
- Български програмен език с Unicode-first поддръжка
- Многоезична архитектура (Python фронтенд, Rust/C++/Go бекенди)
- Статична типизация по подразбиране
- Пълна поддръжка на кирилица и фразови ключови думи
- LSP поддръжка за IDE интеграция
- Package Manager (ZPM) за управление на зависимости

---

## 🏗️ Архитектура на проекта

### Обща структура

```
zhar/
├── cli/                    # CLI интерфейс
├── core/                   # Ядро на езика
│   ├── syntax/             # Lexer, Parser, AST
│   ├── vm/                 # VM подсистеми
│   ├── bridges/            # FFI мостове (Python, Ruby, PHP)
│   ├── native/             # Native backends (C++, Go)
│   ├── frontend/           # Фронтенд компилатор (Python)
│   └── backend/            # Бекенд компилатор
├── rust_core/              # Rust backend (high-performance)
├── std/                    # Стандартна библиотека (59 модула)
├── zpm/                    # Package Manager
├── examples/               # Примери (204+ .zhar файла)
├── tests/                  # Тестове (242 файла)
├── docs/                   # Документация
├── lsp/                    # Language Server Protocol
└── playground_v3/          # Web IDE
```

### Компилационен pipeline

```
ЖАР код (.zhar)
    ↓
[Лексер] → Токени (Unicode-first, фразови ключови думи)
    ↓
[Парсер] → AST (с Span tracking)
    ↓
[Семантика/Типова проверка] → Типизиран AST
    ↓
[IR Generator] → Типизиран IR
    ↓
[Backend Compiler] → Байткод или Native код
    ↓
[VM / Изпълнение] → Резултат
```

---

## 🔑 Ключови компоненти

### 1. CLI (`cli/zhar.py`)

**Основни команди:**
- `zhar run <file>` - Изпълнява ЖАР файл
- `zhar compile` - Компилира до байткод
- `zhar check` - Проверява синтаксис и типове
- `zhar repl` - Интерактивна конзола
- `zhar profile` - Performance profiling
- `zhar memory` - Memory analysis
- `zhar builtins` - Списък с вградени функции
- `zhar cpp` - C++ Core операции

**Поддържани engines:**
- `vm` (по подразбиране) - Python VM
- `v3` - C++ Core v3
- `rust` - Rust backend

### 2. Фронтенд (`core/frontend/`)

**Отговорности:**
- Парсиране на ЖАР код → AST
- Типова проверка → Типизиран AST
- Генериране на типизиран IR

**Основни модули:**
- `compiler.py` - FrontendCompiler клас
- `ir_generator.py` - IR Generator
- `typed_ir.py` - Типизиран IR структури

**Пример:**
```python
from core.frontend import compile_to_typed_ir

typed_ir, errors = compile_to_typed_ir(
    source_code,
    filename="program.zhar",
    strict_types=True
)
```

### 3. Бекенд (`core/backend/`)

**Отговорности:**
- Компилира типизиран IR → байткод или native код
- Поддръжка за различни целеви платформи

**Основни модули:**
- `compiler.py` - BackendCompiler клас
- `targets.py` - CompilationTarget enum

**Целеви платформи:**
- `VM_BYTECODE` - байткод за ЖАР-VM
- `NATIVE_EXE/SO/DLL` - native код (AOT)

### 4. VM (`core/vm/`)

**Рефакторирани подсистеми:**
- `frame.py` - Frame управление
- `builtins.py` - BuiltinsRegistry (~500 реда)
- `profiler.py` - VMProfiler за профилиране
- `imports.py` - VMImports с capability проверки
- `rust_backend.py` - RustBackend интеграция

**Основни класове:**
- `VM` - Основна виртуална машина
- `ProfiledVM` - VM с интегрирано профилиране
- `OptimizedVM` - Оптимизиран VM

### 5. Syntax (`core/syntax/`)

**Компоненти:**
- `lexer.py` - Unicode-first tokenization
- `parser.py` - Recursive descent parser
- `ast.py` - AST структури
- `error_handler.py` - Структурирани грешки
- `operator_precedence.py` - Операторна прецедентност

**Особености:**
- Пълна поддръжка на кирилица
- Фразови ключови думи (`иначе ако`, `край функция`)
- NFC нормализация
- Span tracking за грешки

### 6. Типова система (`core/type_system.py`)

**Характеристики:**
- 16 регистрирани типа (основни + колекции)
- Поддръжка за записи/структури
- Типови alias-и
- Generics с унификация
- Иерархия на типове

**Модули:**
- `type_system.py` - Централизирана типова система
- `enhanced_type_checker.py` - Подобрен тип проверявач
- `type_integration.py` - Интеграция с компилатора
- `static_type_checker.py` - Статична типова проверка

### 7. Bridges (`core/bridges/`)

**Многоезична платформа:**
- `python_bridge.py` - Python bridge
- `ruby_bridge.py` - Ruby bridge
- `php_bridge.py` - PHP bridge
- `base.py` - BaseBridge унифициран API
- `security.py` - Security profiles
- `code_transpiler.py` - Автоматично преобразуване на код

**Security profiles:**
- `strict` - Строг режим
- `sandboxed` - Sandbox режим
- `open` - Отворен режим

### 8. Native Backends

#### C++ Core (`core/native/cpp/`)
- **v2**: Векторни операции, OpenMP паралелизация
- **v3**: Пълна компилаторна архитектура
  - Frontend (Lexer, Parser, AST)
  - ZIR формат (platform-independent)
  - VM (threaded interpreter)
  - C ABI интерфейс

#### Rust Core (`rust_core/`)
- High-performance backend
- PyO3 интеграция
- SIMD операции
- Без GIL, истински паралелизъм

#### Go Backends (`core/native/go/`)
- Goroutines паралелизация
- CGO интеграция

### 9. Стандартна библиотека (`std/`)

**59 модула:**
- Математика (алгебра, геометрия, статистика)
- Низове и структури от данни
- Тестове и мрежа
- Regex и I/O

**Структура:**
- `std/math/` - Математически модули
- `std/io/` - I/O операции
- `std/testing/` - Тестови утилити
- `std/bridges/` - Bridge модули

### 10. Package Manager (`zpm/`)

**Команди:**
- `zpm init` - Инициализира проект
- `zpm add <package>` - Добавя пакет
- `zpm update` - Обновява зависимости
- `zpm lock` - Генерира lock файл
- `zpm vendor` - Vendor cache

**Особености:**
- Semver поддръжка
- ed25519 подписване
- SHA256 хешове
- Lock file (`zpm.lock`)

### 11. LSP (`lsp/`)

**Функционалности:**
- Autocomplete (контекстно-осъзнат)
- Hover информация
- Diagnostics (грешки)
- Code actions (quick fix)
- Go-to definition
- Find references

**Технологии:**
- Rust (tower-lsp)
- VS Code extension
- Neovim поддръжка

### 12. Playground (`playground_v3/`)

**Web IDE:**
- Run API (`/api/run`)
- Format API (`/api/format`)
- Doc API (`/api/doc`)
- HTML/CSS/JavaScript frontend

---

## 📊 Статистика

### Кодова база
- **204+ .zhar файла** - реален код и примери
- **121 примера** в `examples/`
- **10,536+ реда** ЖАР код
- **242 тест файла**
- **59 std модула**

### Производителност
- **≥3-10× ускорение** с Rust
- **~50-70% по-висока производителност** с оптимизации
- **~90-95% по-бързо** парсиране/компилиране (кеширане)
- **~30-40% по-малко използване на памет**

### Качество
- **≥99.9% crash-free** на smoke тестове
- **≥85% покритие** в критични модули
- **29/121 успешни примери** (24.0%)

---

## 🔧 Технологии и зависимости

### Python
- **Версия:** 3.10+
- **Основни библиотеки:**
  - `babel` - Форматиране на дати/числа
  - `regex` - Unicode операции
  - `pytest` - Тестване
  - `black`, `ruff` - Форматиране и linting
  - `mypy` - Типова проверка

### Rust
- **Toolchain:** `rust-toolchain.toml`
- **Основни crates:**
  - `unicode-xid` - Unicode идентификатори
  - `unicode-normalization` - NFC/NFKC
  - `tower-lsp` - LSP server
  - `pyo3` - Python интеграция

### C++
- **Стандарт:** C++20/23
- **Библиотеки:**
  - ICU4C - Unicode поддръжка
  - {fmt} - Форматиране
  - PCRE2/ICU regex - Regex

### Go
- **Версия:** Go 1.21+
- **Особености:**
  - Goroutines паралелизация
  - CGO интеграция

---

## 📁 Важни директории

### `core/` - Ядро на езика
- `syntax/` - Lexer, Parser, AST
- `vm/` - Виртуална машина
- `frontend/` - Фронтенд компилатор
- `backend/` - Бекенд компилатор
- `bridges/` - FFI мостове
- `native/` - Native backends

### `examples/` - Примери
- `golden/` - Golden файлове за регресия
- `parser_tests/` - Parser тестове
- `quickstart/` - Quickstart примери
- `tests/` - Функционални тестове
- `basic/` - Основни примери
- `bridges/` - Bridge примери

### `tests/` - Тестове
- `unit/` - Unit тестове
- `property/` - Property-based тестове
- `golden/` - Golden files тестове
- `lsp/` - LSP тестове
- `integration/` - Integration тестове

### `docs/` - Документация
- `grammar/` - EBNF граматика
- `core/` - Core документация
- `stdlib/` - Stdlib документация
- `guides/` - Ръководства

---

## 🚀 Команди за разработка

### Инсталация
```bash
# Development
pip install -e .[dev]

# Production
pip install -e .
```

### Тестване
```bash
# Всички тестове
pytest tests/ -v

# С coverage
pytest tests/ --cov=core --cov=cli --cov-report=html

# Golden тестове
pytest tests/golden/ -v

# LSP тестове
pytest tests/lsp/ -v
```

### Форматиране и linting
```bash
# Форматиране
black core cli tests
isort core cli tests

# Linting
ruff check .

# Типова проверка
mypy core cli
```

### Build
```bash
# Python package
python -m build

# C++ Core
cd core/native/cpp && cmake -B build && cmake --build build

# Rust Core
cd rust_core && cargo build --release

# Go Core
cd core/native/go && go build
```

---

## 📚 Документация

### Основни документи
- `README.md` - Главен README
- `docs/QUICK_START_GUIDE.md` - Бърз старт
- `docs/ARCHITECTURE_OVERVIEW.md` - Архитектурен преглед
- `docs/FRONTEND_BACKEND_ARCHITECTURE.md` - Фронтенд/Бекенд архитектура

### Спецификации
- `docs/ZPM_SPEC.md` - ZPM спецификация
- `docs/ABI_POLICY.md` - ABI политика
- `docs/BRIDGE_STANDARDS.md` - Bridge стандарти

### Ръководства
- `docs/PERFORMANCE.md` - Производителност
- `docs/CODING_STANDARD.md` - Стандарт за кодиране
- `docs/UNICODE_SPECIFICS.md` - Unicode специфики

---

## 🎯 Текущо състояние

### Версия: 3.0.0-beta.1

**Приоритет 1: Критични поправки** ✅
- Всички ImportError проблеми решени
- Pytest маркери добавени
- Alias-и добавени за обратна съвместимост

**Приоритет 2: Semantic Analyzer** ✅
- SemanticResult тип въведен
- Lenient type inference режим
- Function parameter types fallback

**Приоритет 3: Release Engineering** ✅
- Формален release процес
- ABI/FFI стабилност
- ZPM v1 поддръжка

---

## 🔮 Roadmap

### Краткосрочно
- Интеграция на playground с C++ Core v3
- Довършване на LSP функционалности
- Публикуване на ZPM registry

### Средносрочно
- JIT компилация (LLVM)
- SIMD поддръжка
- GPU поддръжка (CUDA/OpenCL/Vulkan)

### Дългосрочно
- Версия 1.0 stable
- Публичен playground
- Пълна stdlib документация

---

## 📞 Контакти

- **Имейл:** rott@mail.bg
- **Gitea:** https://git.vi-lab.eu/orion/zhar
- **Discord:** ЖАР Community

---

## 📄 Лиценз

Проектът е под **MIT License** - виж `LICENSE`.

---

**ЖАР** - Българският програмен език за обучение, прототипиране и интеграция! 🚀

