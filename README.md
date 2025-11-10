<!--
  Modern, minimal README for ЖАР (Bulgarian)
  Focus: clear, scannable, and actionable for new visitors.
-->

<a name="top"></a>

# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/static/v1?label=version&message=2.1.0&color=blue)

**ЖАР** е модерен експериментален програмен език с акцент върху писането на код на български език. Подходящ е за обучение, прототипиране и интеграция с native backends и FFI мостове.

---

## Бърз преглед

- Пълна поддръжка на български ключови думи и идентификатори.
- Байткод VM и AST интерпретатор за бързо и ефективно изпълнение.
- FFI мостове: Python, Ruby, PHP; native backends: **C++ / Go / Rust**.
- CLI, REPL, formatter, пакетен мениджър `zpm` и тестова инфраструктура.

---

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
- **Лексер** — превръща символите в токени и прилага базова валидация.  
- **Парсер** — изгражда синтактичното дърво (AST).  
- **Семантика/Типове** — обхвати, типове и връзки между идентификатори.  
- **Компилатор** — превръща AST в оптимизиран байткод за VM.  
- **VM** — изпълнява байткода (stack-based), управлява временни структури и интеграции с native backends.

---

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

REPL:

```bash
python -m cli.zhar
» печат "ЖАР е готов!"
```

---

## Структура на проекта (скелет)

- `cli/` — команден интерфейс (`run/repl/compile/check/fmt/test/doc/pkg`)
- `core/` — лексер, парсер, компилатор, VM, мостове и native backends
- `std/` — стандартна библиотека
- `examples/`, `tests/`, `docs/`, `web/` — ресурси и tooling
- `rust_core/` — **Rust-powered core** с високопроизводителни оптимизации

За подробности: `pyproject.toml`, `CHANGELOG.md`, `docs/`.

---

## Език: бързи примери

### Променливи и операции
```zhar
нека x = 10
нека y = 20
нека сума = x плюс y
печат "Сумата е:", сума
```

### Условия и цикли
```zhar
нека възраст = 18
ако възраст по_голямо_или_равно_на 18 тогава
    печат "Пълнолетен"
иначе
    печат "Непълнолетен"
край

нека брояч = 0
докато брояч по_малко_от 5
    печат "Стойност:", брояч
    нека брояч = брояч плюс 1
край
```

### Функции
```zhar
функция удвои(х: число) -> число
    връщай х умножено_по 2
край

печат удвои(21)  # 42
```

### Индексация, срезове и итерация
```zhar
нека масив = [1, 2, 3, 4, 5]
печат масив[0]
печат масив[1:4]
за елемент в масив
    печат елемент
край
```

### Оператори и константи
- **Natural Language Operators:** `плюс`, `минус`, `умножено_по`, `по_голямо_от`, `по_малко_от`, `равно_на`, `по_голямо_или_равно_на`  
- **Булеви константи:** `истина`, `лъжа`  
- **Ключови думи:** `печат`, `нека`, `ако/иначе/край`, `докато`, `за`, `функция`, `връщай`, `импортирай`

---

Native backends (in-process – висока производителност)

C++ – VM интеграции, SIMD където е уместно.

Go – паралелни числови/масивни изчисления.

Rust – високопроизводителен core (PyO3/C-ABI), tracing/OTel.


---

## Пакетен мениджър (`zpm`)
```bash
zhar pkg init
zhar pkg add std/math/Математика
zhar pkg install
zhar pkg lock
zhar pkg vendor
```

---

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

Локално изпълнение:
```bash
# Python
ruff check .
black --check .
pytest -v --cov=core --cov=cli

# Rust Core (PyO3/C-ABI)
# Install maturin for building Python extensions
pip install maturin
# Or install with rust extra: pip install -e .[rust]

# Build and install Rust core in development mode
cd rust_core
maturin develop --release --features python-bindings

# Or build wheel for distribution
maturin build --release --features python-bindings
pip install target/wheels/zhar_core-*.whl

# For production builds with all features
maturin build --release --features python-bindings,prometheus,otlp

# Rust code quality checks
cargo fmt -- --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-features
cargo llvm-cov --workspace --fail-under-lines 70
cargo audit
```

---

## Производителност и Rust интеграция

- **Rust Core**: високопроизводителни модули (PyO3/C-ABI), `tracing` + OpenTelemetry/Prometheus.  
- **Профилиране**: `cargo flamegraph`, `criterion`, `pprof-rs` endpoint.  
- **Оптимизации (release)**:
  ```toml
  # Cargo.toml
  [profile.release]
  opt-level = 3
  lto = "thin"
  codegen-units = 1
  panic = "abort"
  debug = 1
  ```
- **Безопасен паралелизъм**: `tokio` с ограничени канали, `spawn_blocking` за CPU-интензивни задачи, `loom` тестове за race сценарии.

---

## Примери

**Основни** – `examples/basic/`  
**FFI & advanced** – `examples/advanced/`  
**Обектни (историческа 1.9.1)** – `examples/1.9.1/`

Изпълнение:
```bash
python cli/zhar.py examples/basic/hello.zhar
python cli/zhar.py repl
```

---

## Документация

- **Хъб:** `docs/README.md`
- **Първи стъпки:** `docs/tutorials/ПЪРВИ_СТЪПКИ.md`
- **Спецификация:** `docs/SPEC.md`
- **VM инструкции:** `docs/vm/INSTR.md`
- **Стандартна библиотека:** `std/README.md`
- **FFI мостове:** `docs/BRIDGES.md`
- **Performance:** `docs/PERFORMANCE.md`
- **Rust Core Guide:** `rust_core/README.md`

---

## Как да допринесеш

1. Форкни и създай клон.  
2. Добави тестове и документация към промяната.  
3. Следвай форматиращите и стилови правила (`black`, `ruff`, `cargo fmt`, `clippy`).  
4. Изпрати Merge Request.

Подробности: `CONTRIBUTING.md`.

---

## Лиценз

Проектът е под **MIT** — виж `LICENSE`.

---

## Контакти

- Имейл: **rott@mail.bg**
- Gitea: **https://git.vi-lab.eu/orion/zhar**
- Discord: **ЖАР Community** (`discord.gg/zhar-bg`)
- 

---

## Благодарности

Вдъхновение: Python, Ruby, Lua, Elixir, Rust.  
Теория: Vaughan Pratt (парсери), Robert Nystrom (VM), „Dragon Book“.  
Общност: Bulgarian Developers, академични партньори, open-source общността.

---

[⬆ Обратно нагоре](#top)
