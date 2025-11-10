<!--
  Modern, minimal README for ЖАР (Bulgarian)
  Focus: clear, scannable, and actionable for new visitors.
-->

# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=2.1.0&color=blue)

**ЖАР** е модерен експериментален програмен език с акцент върху писането на код на български език. Подходящ е за обучение, прототипиране и интеграция с native backends и FFI мостове.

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
- `examples/`, `tests/`, `docs/`, `web/` — ресурси и tooling

За подробности: `pyproject.toml`, `CHANGELOG.md`, `docs/`.

## Native backends

- **C++** — VM интеграции, SIMD където е уместно
- **Go** — паралелни числови/масивни изчисления
- **Rust** — високопроизводителен core (PyO3/C-ABI), tracing/OTel

**Rust Core Build:** [Rust Build Guide](docs/RUST_BUILD.md)

## Пакетен мениджър (`zpm`)

```bash
zhar pkg init
zhar pkg add std/math/Математика
zhar pkg install
zhar pkg lock
zhar pkg vendor
```

## Качество и CI

Инструменти и quality gates, активни за проекта:

| Инструмент | Роля | Минимални изисквания |
|---|---|---|
| **pre-commit** | Автоматични проверки при commit | активен |
| **ruff, black, isort** | Lint/форматиране | без грешки |
| **pytest + coverage** | Unit тестове | ≥ 85% покритие |
| **mypy** | Type checking | препоръчително |
| **ЖАР syntax check** | Валидация на `.zhar` | без грешки |
| **cargo fmt / clippy** | Rust формат/линт | без warnings |
| **cargo test / llvm-cov** | Rust тестове/покритие | ≥ 70% линии |
| **cargo audit / deny** | Rust SCA | без критични уязвимости |

**Локално изпълнение:**
```bash
# Python
ruff check .
black --check .
pytest -v --cov=core --cov=cli

# Rust Core
cd rust_core
cargo fmt -- --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-features
```

## Производителност и Rust интеграция

- **Rust Core**: високопроизводителни модули (PyO3/C-ABI), `tracing` + OpenTelemetry/Prometheus
- **Профилиране**: `cargo flamegraph`, `criterion`, `pprof-rs` endpoint
- **Оптимизации**: LTO, panic=abort, target-cpu=native в release профила
- **Безопасен паралелизъм**: `tokio` с ограничени канали, `spawn_blocking` за CPU-интензивни задачи

**Повече детайли:** [Rust Build Guide](docs/RUST_BUILD.md)

## Документация

- **Хъб:** [docs/README.md](docs/README.md)
- **Бърз старт:** [docs/QUICK_START.md](docs/QUICK_START.md)
- **Примери:** [docs/EXAMPLES.md](docs/EXAMPLES.md)
- **Първи стъпки:** [docs/tutorials/ПЪРВИ_СТЪПКИ.md](docs/tutorials/ПЪРВИ_СТЪПКИ.md)
- **Спецификация:** [docs/SPEC.md](docs/SPEC.md)
- **VM инструкции:** [docs/vm/INSTR.md](docs/vm/INSTR.md)
- **Стандартна библиотека:** [std/README.md](std/README.md)
- **FFI мостове:** [docs/BRIDGES.md](docs/BRIDGES.md)
- **Performance:** [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- **Rust Core Guide:** [rust_core/README.md](rust_core/README.md)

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
