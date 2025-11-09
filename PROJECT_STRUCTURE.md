# 📁 Структура на проекта ЖАР

## 🗂️ Организация на директориите

### Core Directories

```
zhar/
├── cli/                    # CLI интерфейс и команди
├── core/                   # Ядро на езика
│   ├── syntax/             # Lexer, Parser, AST
│   ├── bridges/            # FFI мостове (Python, Ruby, PHP)
│   ├── native/             # Native backends (Go, C++)
│   ├── runtime/            # Runtime система
│   └── ml/                  # Machine Learning модули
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
│   ├── time/                 # Време
│   ├── net/                # Мрежа
│   └── async/              # Асинхронност
├── examples/               # Примерни програми (120+)
├── tests/                  # Тестове (50+ файла)
├── docs/                   # Документация
├── tools/                  # Инструменти за разработка
└── scripts/                # Скриптове за автоматизация
```

### Documentation Files

```
Root Level:
├── README.md               # Главен README (професионален дизайн)
├── CHANGELOG.md            # История на промените
├── CONTRIBUTING.md         # Ръководство за принос
├── BULGARIAN_INTEGRATION_PLAN.md  # План за българска интеграция
├── QUICKSTART.md           # Бърз старт
└── PROJECT_STRUCTURE.md    # Този файл

docs/
├── README.md               # Документационен хъб
├── SPEC.md                 # Спецификация на езика
├── BRIDGES.md              # FFI мостове
├── SECURITY.md             # Безопасност
└── tutorials/              # Уроци
```

### Configuration Files

```
├── pyproject.toml          # Python packaging конфигурация
├── pytest.ini              # Pytest конфигурация
├── mypy.ini                 # MyPy конфигурация
├── Makefile                # Make команди
├── zhar.toml               # ЖАР конфигурация
└── .github/
    └── workflows/          # CI/CD workflows
```

### Build Artifacts (ignored in git)

```
├── .venv/                  # Python виртуална среда
├── __pycache__/            # Python bytecode cache
├── .pytest_cache/          # Pytest cache
├── .mypy_cache/            # MyPy cache
├── htmlcov/                # Coverage HTML reports
├── target/                 # Rust build artifacts
└── *.egg-info/             # Python package info
```

## 📊 Статистики по директории

| Директория | Файлове | Редове код | Описание |
|------------|---------|------------|----------|
| `core/` | 78 | ~25,000 | Ядро на езика |
| `rust_core/` | 27 | ~7,000 | Rust backend |
| `std/` | 59 | ~5,000 | Стандартна библиотека |
| `examples/` | 120+ | ~10,000 | Примерни програми |
| `tests/` | 50+ | ~5,000 | Тестове |
| `docs/` | 84 | ~10,000 | Документация |

## 🔍 Файлове по категории

### Python Files
- **Core:** `core/*.py` (78 файла)
- **CLI:** `cli/*.py` (1 файл)
- **Tests:** `tests/*.py` (50+ файла)
- **Tools:** `tools/*.py` (7 файла)

### Rust Files
- **Core:** `rust_core/src/*.rs` (27 файла)
- **Tests:** `rust_core/src/*.rs` (unit тестове в модулите)

### ЖАР Files
- **Examples:** `examples/*.zhar` (120+ файла)
- **Standard Library:** `std/*/*.zhar` (59 файла)
- **Tests:** `tests/*.zhar` (10+ файла)

### Documentation
- **Markdown:** `*.md` (84 файла)
- **Specs:** `docs/SPEC.md`
- **Tutorials:** `docs/tutorials/`

## 🎯 Приоритети на файловете

### High Priority (Core)
- `core/lexer.py` - Lexer
- `core/parser.py` - Parser
- `core/vm.py` - Virtual Machine
- `core/compiler_bc.py` - Compiler
- `rust_core/src/lib.rs` - Rust core entry point

### Medium Priority (Libraries)
- `std/*/*.zhar` - Standard library modules
- `core/modules.py` - Module system
- `core/typecheck_v3.py` - Type system

### Low Priority (Utilities)
- `tools/*.py` - Development tools
- `scripts/*.py` - Automation scripts
- `examples/*.zhar` - Example programs

## 📝 Best Practices

### File Naming
- **Python:** `snake_case.py`
- **Rust:** `snake_case.rs`
- **ЖАР:** `snake_case.zhar`
- **Documentation:** `UPPER_CASE.md` или `Title Case.md`

### Directory Organization
- **Core code:** `core/`
- **Standard library:** `std/`
- **Examples:** `examples/`
- **Tests:** `tests/`
- **Documentation:** `docs/`
- **Tools:** `tools/`

### File Size Guidelines
- **Python modules:** < 1000 реда
- **Rust modules:** < 500 реда
- **ЖАР examples:** < 200 реда
- **Documentation:** < 500 реда

## 🔄 Maintenance

### Regular Tasks
- ✅ Clean up backup files (`.bak`, `.backup`)
- ✅ Remove unused imports
- ✅ Update documentation
- ✅ Run tests regularly
- ✅ Check for dead code

### File Organization
- ✅ Group related files
- ✅ Use consistent naming
- ✅ Document file purposes
- ✅ Keep directories focused

