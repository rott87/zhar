<!--
  Modern, minimal README for ЖАР (Bulgarian)
  Focus: clear, scannable, and actionable for new visitors.
-->

# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=2.1.0&color=blue)

**ЖАР** е модерен експериментален програмен език с акцент върху писането на код на български език. Подходящ е за обучение, прототипиране и интеграция с native backends и FFI мостове.

## 📦 Последни промени (v2.1.0)

### Package Manager ZPM v1
- ✅ ZPM спецификация (manifest, semver, vendor cache)
- ✅ ZPM команди: `init`, `add`, `update`, `lock`, `vendor`
- ✅ Сигнатури/хешове (ed25519, SHA256)
- ✅ Интеграция със `std/zharlibs` разграничение

### Native Backends
- ✅ Стабилен C-ABI слой (`rust_core/src/c_abi.rs`)
- ✅ Criterion бенчове автоматично в CI
- ✅ Cargo profiles матрица (lto/panic/target-cpu) с документация

### Grammar/Spec
- ✅ Формална граматика (EBNF) в `docs/grammar/grammar.ebnf`
- ✅ Fuzz targets (cargo-fuzz/py-Hypothesis) за парсера

### KPI/SLO за затваряне на модул
- ✅ Стабилност: crash-free ≥99.9% на smoke тестове и REPL
- ✅ Качество: ≥85% покритие в `core.syntax`, `core.compiler`, `core.vm`
- ✅ Производителност: ≥3–10× ускорение на горещите пътеки с Rust
- ✅ DX: `импортирай std/...` работи без обходни пътища
- ✅ QUICKSTART минава чисто

Виж [docs/KPI_SLO.md](docs/KPI_SLO.md) за пълна документация.

## Бърз преглед

- Пълна поддръжка на български ключови думи и идентификатори
- Байткод VM и AST интерпретатор за бързо и ефективно изпълнение
- FFI мостове: Python, Ruby, PHP; native backends: **C++ / Go / Rust**
- CLI, REPL, formatter, пакетен мениджър `zpm` и тестова инфраструктура

## Как работи

Основен pipeline (опростено):

```
Изходен код (.zhar)
        ↓
      Лексер
        ↓
      Парсер
        ↓
       AST
        ↓
  Семантика / Типова проверка
        ↓
   Компилатор → Байткод (.zbc)
        ↓
       VM / Изпълнение
```

> Диаграма: `docs/architecture.svg`

Кратко пояснение:
- **Лексер** — превръща символите в токени и прилага базова валидация
- **Парсер** — изгражда синтактичното дърво (AST)
- **Семантика/Типове** — обхвати, типове и връзки между идентификатори
- **Компилатор** — превръща AST в оптимизиран байткод за VM
- **VM** — изпълнява байткода (stack-based), управлява временни структури и интеграции с native backends

## Инсталация и бърз старт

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
# ЖАР 2.1.0

# Hello World
cat > hello.zhar <<'EOF'
печат "Здравей, свят!"
EOF
python cli/zhar.py hello.zhar
```

**Повече детайли:** [Бърз старт](docs/QUICK_START.md)

## Език: бързи примери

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

## Структура на проекта

- `cli/` — команден интерфейс (`run/repl/compile/check/fmt/test/doc/pkg`)
- `core/` — лексер, парсер, компилатор, VM, мостове и native backends
- `std/` — стандартна библиотека
- `rust_core/` — **Rust-powered core** с високопроизводителни оптимизации
- `zpm/` — **Package Manager** (ZPM v1) с manifest, semver, vendor cache
- `examples/`, `tests/`, `docs/`, `web/` — ресурси и tooling

За подробности: `pyproject.toml`, `CHANGELOG.md`, `docs/`.

## Документация

- **Хъб:** [docs/README.md](docs/README.md)
- **Бърз старт:** [docs/QUICK_START.md](docs/QUICK_START.md)
- **Примери:** [docs/EXAMPLES.md](docs/EXAMPLES.md)
- **Ключови особености:** [docs/FEATURES.md](docs/FEATURES.md)
- **FFI мостове:** [docs/BRIDGES.md](docs/BRIDGES.md) | [Пълно ръководство](docs/FFI_BRIDGES_COMPLETE.md)
- **Roadmap:** [docs/ROADMAP.md](docs/ROADMAP.md)
- **Статистики:** [docs/STATISTICS.md](docs/STATISTICS.md)
- **Първи стъпки:** [docs/tutorials/ПЪРВИ_СТЪПКИ.md](docs/tutorials/ПЪРВИ_СТЪПКИ.md)
- **Спецификация:** [docs/SPEC.md](docs/SPEC.md)
- **VM инструкции:** [docs/vm/INSTR.md](docs/vm/INSTR.md)
- **Стандартна библиотека:** [std/README.md](std/README.md)
- **Performance:** [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- **Rust Core Guide:** [rust_core/README.md](rust_core/README.md) | [Rust Build](docs/RUST_BUILD.md)
- **Native Backends:** [docs/NATIVE_BACKENDS.md](docs/NATIVE_BACKENDS.md) | Rust/Go/C++ Integration
- **ZPM Specification:** [docs/ZPM_SPEC.md](docs/ZPM_SPEC.md) - Package Manager v1
- **KPI/SLO:** [docs/KPI_SLO.md](docs/KPI_SLO.md) - Key Performance Indicators
- **Cargo Profiles:** [docs/CARGO_PROFILES.md](docs/CARGO_PROFILES.md) - Build profiles matrix
- **Grammar (EBNF):** [docs/grammar/grammar.ebnf](docs/grammar/grammar.ebnf) - Formal grammar specification

## Как да допринесеш

1. Форкни и създай клон
2. Добави тестове и документация към промяната
3. Следвай форматиращите и стилови правила (`black`, `ruff`, `cargo fmt`, `clippy`)
4. Изпрати Merge Request

**Подробности:** [CONTRIBUTING.md](CONTRIBUTING.md)

## Лиценз

Проектът е под **MIT** — виж [LICENSE](LICENSE).

## Контакти

- Имейл: **rott@mail.bg**
- Gitea: **https://git.vi-lab.eu/orion/zhar**
- Discord: **ЖАР Community** (`discord.gg/zhar-bg`)

## Благодарности

Вдъхновение: Python, Ruby, Lua, Elixir, Rust.  
Теория: Vaughan Pratt (парсери), Robert Nystrom (VM), „Dragon Book“.  
Общност: Bulgarian Developers, академични партньори, open-source общността.
