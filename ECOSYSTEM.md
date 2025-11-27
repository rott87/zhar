# ЖАР Ecosystem

Архитектурна карта на проекта, организирана по слоеве.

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

