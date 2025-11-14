<!--
  ЖАР - Български програмен език
  Консолидиран README с история, архитектура и практически ръководства
-->

# 🇧🇬 ЖАР (Zhar)

![MIT](https://img.shields.io/badge/license-MIT-brightgreen)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Rust backend](https://img.shields.io/badge/rust-backend-orange)
![Version](https://img.shields.io/static/v1?label=version&message=2.2.20&color=blue)
![Status](https://img.shields.io/badge/status-active%20development-green)
![CI](https://img.shields.io/badge/CI-passing-brightgreen)
![Tests](https://img.shields.io/badge/tests-92%20passing-brightgreen)

**ЖАР** е модерна платформа за програмиране на български език. Комбинира Python фронтенд, Rust/C++ бекенди, VM, AOT/JIT/PGO pipeline, пълна observability поддръжка, AI асистент и богата документация. Използва се за обучение, прототипиране и реални backend/edge сценарии с FFI мостове към Rust, C/C++, Go, PHP и Python.

---

## 📚 Съдържание

1. [Накратко и визия](#-накратко-и-визия)
2. [Основни акценти](#-основни-акценти)
3. [История и версияции](#-история-и-версияции)
4. [Текущо състояние и приоритети](#-текущо-състояние-и-приоритети)
5. [Архитектура и pipeline](#-архитектура-и-pipeline)
6. [Проектни компоненти](#-проектни-компоненти)
7. [Бърз старт](#-бърз-старт)
8. [Езикови примери](#-езикови-примери)
9. [Структура на репото](#-структура-на-репото)
10. [Документация и ресурси](#-документация-и-ресурси)
11. [Производителност и инструменти](#-производителност-и-инструменти)
12. [Принос и контакт](#-принос-и-контакт)

---

## 🚀 Накратко и визия

- **Език на български** с Unicode-first лексер, фразови ключови думи и богата стандартна библиотека (59+ модула).
- **Безопасен runtime** – Rust ядро без GIL, Hybrid Scheduler, sandbox и capability-based imports.
- **Наблюдаемост по дизайн** – `наблюдавай`, `@профилирай`, `@ограничи_ресурс`, OpenTelemetry/Prometheus интеграция.
- **Разпределени DSL конструкции** – `кластер`, `възел`, `изпълни_на`, reliable messaging и discovery услуги.
- **Интегриран AI асистент** – `zhar assistant`, AST/IR/git контекст, roadmap към IDE actions.
- **Екосистема** – CLI, ZPM пакетен мениджър, LSP, playground, hero проекти и пълна документация на български/английски.

---

## ⭐ Основни акценти

| Категория | Ключови точки |
|-----------|---------------|
| **Compiler** | Python фронтенд + Rust/C++ бекенди, Typed IR, ZIR формат, AOT/JIT/PGO pipeline |
| **Runtime** | Hybrid Scheduler (OS нишки + async), VM refactor, sandbox, Rust backend, Cranelift AOT |
| **Observability** | Tracing/metrics/logs, езикови директиви, resource limits, OTLP export |
| **Distributed** | Discovery registry, messaging с ack/retry/idempotency, DSL за клъстери |
| **AI Assistant** | CLI (`zhar assistant`), контекст агрегатор, runtime с различни провайдъри |
| **Tooling** | CLI команди, ZPM, LSP, Playground, doc генератори, cSpell речници |
| **Docs & Metrics** | 340+ markdown файла, roadmap-и, KPI/SLO, тестови отчети, hero проекти |

---

## 🗓️ История и версияции

### v1.0.0a1 – v1.0.3 (май 2025)
- REPL, import loader, VM builtins, CLI подкоманди, първи std skeleton.

### v0.1.4 – v0.1.9 (юни–юли 2025)
- Lexer/Parser/AST, бърз executor, арифметика, рекурсия, ранна типова система, първи байткод + VM.

### v1.8 – v2.0.0 (октомври–ноември 2025)
- Модулна система, VM оптимизации, debugger, 59 std модула, стабилизирано C++ ядро.

### v2.1.0 – v2.1.1
- C++ Core v3: Unicode-first лексер, recursive descent parser, ZIR, C ABI, ZIR VM, comprehensive тестове.

### v2.2.0 – v2.2.20
- Unicode стандарт (UTF-8/NFC, keywords.yaml, локализации), типови анотации, фразови ключови думи.
- Parser подобрения (`иначе ако`, `импортирай()` expression), стандартна библиотека fix-ове, VM безопасност.
- Пълна компилаторна архитектура (Typed IR, разделен фронтенд/бекенд, AOT/Cranelift) и doc automation.

---

## 🎯 Текущо състояние и приоритети

| Приоритет | Статус | Акценти |
|-----------|--------|---------|
| Пълна компилаторна архитектура (C++ Core v3) | ✅ Завършено | Unicode-first lexer, parser, ZIR, VM, C ABI |
| Unicode стандарт и локализация | ✅ Завършено | UTF-8/NFC, централизирани ключови думи, десетични разделители, CI локализация |
| Тестване и качество | ✅ Завършено | Lexer/parser/VM suites, property tests, golden files, examples runner |
| CI/CD и бенчмаркинг | ✅ Завършено | GitHub/Forgjo workflows, Google Benchmark, regression gates |
| Native backends | ✅ Активно | Rust core, C++ Core v2/v3, Go kernels, C ABI |
| ZPM registry | 🟡 В процес | CLI команди готови, нужда от централен registry и политики |
| LSP | 🟡 В процес | Structure готова, остава завършване на diagnostics/code actions/go-to definition |
| Playground v3 | 🟡 В процес | Run/format/doc API skeleton, нужда от пълна интеграция с v3 ядро |
| Stdlib docs (BG/EN) | 🟡 В процес | Generator готов, търси се финално публикуване и типови анотации |

---

## 🧠 Архитектура и pipeline

```
.zhar код → Лексер → Парсер → AST + Span → Семантика/Типове → Typed IR
              ↓
         BackendCompiler (Rust/C++) → байткод / native (Cranelift)
              ↓
        VM / AOT артефакти / distributed runtime
```

- **Фронтенд (Python)** – Unicode-first lexer/parser, статична типизация по подразбиране, Typed IR generator.
- **Бекенд (Rust/C++)** – компилация към VM байткод или native (`VM_BYTECODE`, `NATIVE_EXE/SO/DLL`).
- **Runtime** – Hybrid Scheduler, sandbox/capabilities, observability hooks.
- **Distributed слой** – discovery registry, messaging с ack/retry, DSL конструкции в езика.
- **Observability** – `core/observability.py`, Rust услуги, OTLP export, езикови директиви.
- **AI assistant** – CLI + runtime (`assistant/`), контекст агрегатор, планирани IDE actions.

---

## 🧩 Проектни компоненти

| Път | Описание |
|-----|----------|
| `cli/` | `zhar run/repl/check/compile/build/assistant`, observability флагове |
| `core/` | Език, syntax, VM подсистеми, bridges, native backends |
| `core/native/cpp/` | C++ Core v2/v3, frontend, ZIR, VM, benchmarks |
| `rust_core/` | Rust backend, services, scheduler, sandbox |
| `zpm/` | Package Manager (manifest, semver, locks, vendor cache) |
| `examples/` | 200+ примера (golden, parser tests, quickstart, hero) |
| `tests/` | Python/Rust/CPP unit, property, golden suites |
| `docs/` | 340+ markdown файла (roadmap, specs, status, tutorials) |
| `playground_v3/` | Web IDE (Flask server, run/fmt/doc API) |
| `lsp/` | Rust-based Language Server |
| `hero_projects/` | Showcase решения (CLI manager, Web calculator, IoT simulator) |

---

## ⚡ Бърз старт

### Инсталация
```bash
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar
python -m venv .venv && source .venv/bin/activate
pip install -e .[dev]
python cli/zhar.py --version  # ЖАР 2.2.20
```

### Hello World
```bash
cat > hello.zhar <<'EOF'
печат "Здравей, свят!"
EOF
python cli/zhar.py hello.zhar              # VM engine (default)
python cli/zhar.py hello.zhar --engine=v3  # C++ Core v3
```

### PyPI вариант
```bash
pip install zhar
zhar init пример && cd пример
zhar run main.zhar
```

Повече: `docs/QUICK_START.md`.

---

## 💡 Езикови примери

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

### Функции и типове
```zhar
функция удвои(х: число) -> число
    връщай х * 2
край

печат удвои(21)
```

### Фразови ключови думи
```zhar
ако условие тогава
    печат "Условие е изпълнено"
иначе ако друго_условие тогава
    печат "Друго условие"
край ако

функция пример()
    печат "Функция"
край функция
```

Повече: `docs/EXAMPLES.md` и `examples/`.

---

## 🗂️ Структура на репото

```
zhar/
├── cli/                    # CLI инструменти
├── core/
│   ├── syntax/             # Lexer, Parser, AST (Python)
│   ├── vm/                 # Frame, builtins, profiler, imports, rust_backend
│   ├── bridges/            # FFI мостове (Python, Ruby, PHP, Go)
│   ├── native/cpp/         # C++ Core v2/v3, ZIR, backend
│   ├── native/go/          # Go kernels
│   └── runtime/            # Runtime услуги
├── rust_core/              # Rust backend, scheduler, sandbox
├── std/                    # Стандартна библиотека
├── zpm/                    # Package Manager
├── examples/               # Примери (basic, golden, parser_tests, hero)
├── tests/                  # Unit/property/golden suites
├── data/keywords.yaml      # Централизирани ключови думи
├── locales/ (bg_BG, en_US) # gettext локализации
├── docs/                   # Архитектура, планове, статус, tutorial-и
└── playground_v3/, lsp/, hero_projects/, tools/, scripts/
```

---

## 📘 Документация и ресурси

- **Главен хъб:** `docs/README.md`
- **Roadmap:** `docs/updates/2.3.0_NEW_UPDATE_PLAN.md`, `docs/ROADMAP.md`
- **Observability:** `docs/OBSERVABILITY_PLAN.md`
- **Distributed:** `docs/DISTRIBUTED_EXECUTION_PLAN.md`, `docs/DISTRIBUTED_DISCOVERY_DESIGN.md`
- **AI Assistant:** `docs/AI_ASSISTANT_PLAN.md`
- **Performance:** `docs/PERFORMANCE.md`, `docs/RUST_JIT_PGO_PLAN.md`, `docs/NO_GIL_ARCHITECTURE.md`, `docs/PARALLELISM_GUIDE.md`
- **Unicode/i18n:** `docs/IMPLEMENTATION_CHECKLIST.md`, `docs/CODING_STANDARD.md`, `docs/I18N_STANDARD.md`, `docs/LEXER_IDENTIFIERS_IMPLEMENTATION.md`
- **Package Manager:** `docs/ZPM_SPEC.md`
- **Compiler pipeline:** `docs/COMPILATION_PIPELINE.md`, `core/native/cpp/ARCHITECTURE.md`
- **Hero проекти:** `hero_projects/README.md`
- **Demo видеа:** `docs/DEMO_VIDEOS.md`
- **Playground:** `docs/PLAYGROUND.md`
- **VS Code/LSP:** `docs/VSCODE_LSP_INSTALL.md`, `lsp/README.md`

---

## ⚙️ Производителност и инструменти

- **Hybrid Scheduler** – `rust_core/src/scheduler.rs`, OS нишки + Tokio executor.
- **JIT/AOT/PGO** – `docs/RUST_JIT_PGO_PLAN.md`, `rust_core/scripts/pgo_build.sh`.
- **Observability** – `core/observability.py`, `rust_core/src/services/metrics_service.rs`, OTLP export.
- **Distributed runtime** – `core/discovery/registry.py`, `rust_core/src/services/discovery_service.rs`, `core/distributed/messaging.py`.
- **cSpell** – `.cspell.json`, `cspell.json`, централен речник с български/технически термини.
- **Pre-commit** – `.pre-commit-config.yaml` (black, ruff, mypy, clang-format, cargo fmt/clippy).
- **Benchmarks** – `core/native/cpp/tests/bench`, `benchmarks/`, `coverage.xml`, `tests/golden/test_golden_performance.py`.

---

## 🤝 Принос и контакт

1. Форк / клон → `feature/...`
2. Форматиране и lint: `black`, `ruff`, `cargo fmt`, `clang-format`, `cspell`.
3. Добави тестове и документация.
4. PR/merge request с описание на промяната.

**Документи:** `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `LICENSE`.

**Контакти:**
- Имейл: `rott@mail.bg`
- Gitea: https://git.vi-lab.eu/orion/zhar
- Discord: **ЖАР Community** (`discord.gg/zhar-bg`)

---

## 🙏 Благодарности

Вдъхновение: Python, Ruby, Lua, Elixir, Rust. Теория: Vaughan Pratt, Robert Nystrom, "Dragon Book". Общност: Bulgarian Developers, академични партньори и всички contributors.

**ЖАР** – Българският програмен език за обучение, прототипиране и интеграция! 🚀
