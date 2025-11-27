# ЖАР Ecosystem

Архитектурна карта на проекта, организирана по слоеве и семейства.

---

## Семейства проекти

### 🔥 Основен проект: ЖАР (Език + Ядра + CLI)

Сърцето на екосистемата - езикът и неговите runtime-и.

| Компонент | Път | Описание | Технология |
|-----------|-----|----------|------------|
| **Език** | `core/syntax/` | Лексер, парсер, AST | Python |
| **Python VM** | `core/vm/` | Референтна имплементация | Python 3.11+ |
| **Rust Core** | `rust_core/` | High-performance backend | Rust + PyO3 |
| **C++ Core** | `core/native/cpp/` | Native backend v3 | C++17 |
| **Type System** | `core/typecheck*.py` | Градуална типизация | Python |
| **Std Library** | `std/` | 88 модула на български | ЖАР |
| **CLI** | `cli/zhar.py` | run/check/fmt/test/repl | Python |

```
┌─────────────────────────────────────────┐
│           ЖАР Source (.zhar)            │
└──────────────────┬──────────────────────┘
                   ▼
┌─────────────────────────────────────────┐
│     Фронтенд (Lexer → Parser → AST)     │
└──────────────────┬──────────────────────┘
                   ▼
┌─────────────────────────────────────────┐
│   Type Checker + Semantic Analysis      │
└──────────────────┬──────────────────────┘
                   ▼
┌─────────────────────────────────────────┐
│          ZIR (Intermediate Rep)         │
└────────┬─────────┬─────────┬────────────┘
         ▼         ▼         ▼
    ┌─────────┐ ┌─────────┐ ┌─────────┐
    │Python VM│ │Rust Core│ │ C++ VM  │
    └─────────┘ └─────────┘ └─────────┘
```

---

### 🛠️ Инструменти: LSP, ZPM, Playground, Assistant

Инструменти за разработчици и IDE интеграция.

| Инструмент | Път | Описание | Статус |
|------------|-----|----------|--------|
| **LSP Server** | `lsp/` | Language Server Protocol | ✅ Stable |
| | | Autocomplete, hover, diagnostics | Rust + tower-lsp |
| | | Go-to definition, code actions | |
| **ZPM** | `zpm/` | Package Manager v2.1 | ✅ Stable |
| | | Registry client, semver, security | Python |
| | | Lock files, vendor cache | |
| **Playground** | `playground_v3/` | Web IDE | ⚠️ Beta |
| | | Run, format, documentation | Flask + JS |
| **Assistant** | `assistant/` | AI код помощник | 🧪 Experimental |
| | | Context-aware suggestions | Python |
| **Tools** | `tools/` | Помощни скриптове | ⚠️ Beta |
| | | doc_generator, linters, converters | Python |

#### LSP функции

| Функция | Статус | Описание |
|---------|--------|----------|
| Document Sync | ✅ | Full + incremental |
| Completions | ✅ | Keywords, symbols, snippets |
| Hover | ✅ | Type info, documentation |
| Diagnostics | ✅ | Real-time errors, warnings |
| Code Actions | ✅ | Quick fix, refactor |
| Go-to Definition | ✅ | Symbol resolution |
| Find References | ✅ | All usages |

#### ZPM команди

| Команда | Описание |
|---------|----------|
| `zpm init` | Създава `zhar.toml` |
| `zpm add <pkg>` | Добавя зависимост |
| `zpm install` | Инсталира от lock файл |
| `zpm publish` | Публикува в registry |
| `zpm verify` | Проверява подписи |
| `zpm bump` | Увеличава версия |

---

### 🌐 Сайтове и Сервиси: Docs, Registry, Hero Gallery, Community

Онлайн ресурси и инфраструктура.

| Сервис | Път / URL | Описание | Статус |
|--------|-----------|----------|--------|
| **Документация** | `docs/` | 450+ MD файла | ✅ Ready |
| | MkDocs сайт | BG/EN stdlib docs | |
| **Registry Server** | `registry/` | Централен пакет registry | ⚠️ Beta |
| | `/api/packages` | REST API за пакети | |
| **Hero Gallery** | `hero_projects/` | Showcase проекти | ✅ Ready |
| | CLI Task Manager | Демо CLI приложение | |
| | Web Calculator | Уеб калкулатор | |
| | IoT Simulator | IoT демонстрация | |
| **Examples** | `examples/` | 200+ примера | ✅ Ready |
| | Golden tests | Regression тестове | |
| **Community** | Discord | ЖАР Community | 🔜 Planned |
| | GitHub/Gitea | Issue tracker, PRs | ✅ Active |

#### Документация структура

```
docs/
├── README.md              # Навигация
├── QUICK_START.md         # Бърз старт
├── grammar/
│   └── grammar.ebnf       # Официална граматика
├── stdlib/
│   ├── bg/                # Български docs (86 модула)
│   └── en/                # English docs (86 модула)
├── architecture/          # Техническа документация
└── tutorials/             # Стъпка по стъпка guides
```

#### Hero Projects

| Проект | Директория | Технологии |
|--------|------------|------------|
| CLI Task Manager | `hero_projects/cli_task_manager/` | ЖАР + файлове |
| Web Calculator | `hero_projects/web_calculator/` | ЖАР + HTML/JS |
| IoT Simulator | `hero_projects/iot_sensor_simulator/` | ЖАР + async |

---

## Слоеве

```
┌─────────────────────────────────────────────────────────┐
│                    ОБРАЗОВАНИЕ                          │
│         examples/ · hero_projects/ · docs/              │
├─────────────────────────────────────────────────────────┤
│                   ДИСТРИБУЦИИ                           │
│      releases/ · versions/ · docker-compose.yml         │
├─────────────────────────────────────────────────────────┤
│                    ИНСТРУМЕНТИ                          │
│   cli/ · lsp/ · zpm/ · playground/ · tools/ · scripts/  │
├─────────────────────────────────────────────────────────┤
│                       ЯДРО                              │
│     core/ · rust_core/ · std/ · zhar_lib/ · objects/    │
└─────────────────────────────────────────────────────────┘
```

---

## Директории по слоеве

### 🔴 Ядро (Core)

| Директория | Описание | Стабилност |
|------------|----------|------------|
| `core/` | Python VM, lexer, parser, type checker | ✅ Stable |
| `rust_core/` | Rust backend с PyO3 интеграция | ✅ Stable |
| `std/` | Стандартна библиотека | ✅ Stable |
| `zhar_lib/` | Runtime helpers и utilities | ✅ Stable |
| `objects/` | Обектен модел (ZharObject) | ✅ Stable |
| `langpacks/` | Езикови пакети (bg, en) | ✅ Stable |
| `locales/` | Gettext преводи | ✅ Stable |

### 🟡 Инструменти (Tooling)

| Директория | Описание | Стабилност |
|------------|----------|------------|
| `cli/` | Command-line интерфейс | ✅ Stable |
| `lsp/` | Language Server Protocol (Rust) | ✅ Stable |
| `zpm/` | Package Manager | ✅ Stable |
| `playground/` | Web playground (legacy) | ⚠️ Beta |
| `playground_v3/` | Web playground с v3 ядро | ⚠️ Beta |
| `tools/` | Помощни инструменти | ⚠️ Beta |
| `scripts/` | Build и automation скриптове | ✅ Stable |
| `registry/` | Package registry server | ⚠️ Beta |
| `benchmarks/` | Performance benchmarks | ✅ Stable |

### 🟢 Дистрибуции (Distribution)

| Директория | Описание | Стабилност |
|------------|----------|------------|
| `releases/` | Release артефакти | ✅ Stable |
| `versions/` | Version scripts | ✅ Stable |
| `docker-compose.yml` | Docker конфигурация | ⚠️ Beta |
| `config/` | Sample конфигурации | ✅ Stable |

### 🔵 Образование (Education)

| Директория | Описание | Стабилност |
|------------|----------|------------|
| `docs/` | Документация (450+ файла) | ✅ Stable |
| `examples/` | Примери (200+ .zhar файла) | ✅ Stable |
| `hero_projects/` | Showcase проекти | ✅ Stable |
| `templates/` | Starter templates | ✅ Stable |

---

## Матрица на стабилност

| Статус | Значение | Компоненти |
|--------|----------|------------|
| ✅ **Stable** | Production-ready, API замразено | core, rust_core, std, cli, lsp, zpm |
| ⚠️ **Beta** | Функционално, възможни промени | playground, registry, tools, docker |
| 🧪 **Experimental** | В разработка, нестабилно | assistant, ml, mlx |

---

## Експериментални модули

| Модул | Път | Статус |
|-------|-----|--------|
| AI Assistant | `assistant/` | 🧪 Experimental |
| ML Integration | `core/ml/` | 🧪 Experimental |
| MLX Backend | `core/mlx/` | 🧪 Experimental |
| Native FFI | `core/native/` | 🧪 Experimental |
| Bridges | `core/bridges/` | ⚠️ Beta |

---

## Зависимости между слоеве

```
Образование ──▶ Инструменти ──▶ Ядро
     │               │            │
     └───────────────┴────────────┘
              Дистрибуции
```

- **Ядро** е независимо и не зависи от други слоеве
- **Инструменти** зависят само от Ядро
- **Дистрибуции** пакетират Ядро + Инструменти
- **Образование** използва всички слоеве за демонстрация

---

## Версии

| Компонент | Версия | Python | Rust |
|-----------|--------|--------|------|
| Core VM | 3.3.0 | 3.11+ | - |
| Rust Core | 0.5.0 | - | 1.75+ |
| LSP | 0.4.0 | - | 1.75+ |
| ZPM | 2.1.0 | 3.11+ | - |
| Std Lib | 1.0.0 | 3.11+ | 1.75+ |

---

*Последна актуализация: Ноември 2025*

