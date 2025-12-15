# Матрица за стабилност и роли

Този документ дефинира кои компоненти са задължителни за първа стабилна версия (v1.0) и кои остават експериментални.

---

## 🎯 Must-Have Stable (v1.0 Release)

Компоненти, които **ТРЯБВА** да са стабилни преди публична версия.

### Език и Компилатор

| Компонент | Статус | Критерий за стабилност |
|-----------|--------|------------------------|
| Лексер | ✅ Ready | Всички токени, UTF-8, кирилица |
| Парсер | ✅ Ready | Пълна граматика, error recovery |
| Type Checker | ✅ Ready | Градуална типизация, inference |
| IR Generator | ✅ Ready | ZIR v3 генерация |
| Bytecode Compiler | ✅ Ready | Стабилен формат |

### Virtual Machine

| Компонент | Статус | Критерий за стабилност |
|-----------|--------|------------------------|
| Python VM | ✅ Ready | Референтна имплементация |
| Rust VM | ✅ Ready | Performance backend |
| GC | ✅ Ready | Reference counting + cycle detection |
| Memory Safety | ✅ Ready | Sandbox, лимити |
| Builtins | ✅ Ready | Пълен набор от вградени функции |

### CLI Команди

| Команда | Статус | Описание |
|---------|--------|----------|
| `zhar run` | ✅ Ready | Изпълнение на .zhar файлове |
| `zhar check` | ✅ Ready | Type checking без изпълнение |
| `zhar fmt` | ✅ Ready | Code formatting |
| `zhar test` | ✅ Ready | Изпълнение на тестове |
| `zhar repl` | ✅ Ready | Interactive REPL |
| `zhar build` | ✅ Ready | Компилация до bytecode |

### Package Manager (ZPM)

| Функция | Статус | Описание |
|---------|--------|----------|
| `zpm init` | ✅ Ready | Създаване на проект |
| `zpm add/remove` | ✅ Ready | Управление на зависимости |
| `zpm install` | ✅ Ready | Инсталиране от lock файл |
| `zpm publish` | ✅ Ready | Публикуване в registry |
| `zpm search` | ✅ Ready | Търсене на пакети |
| Lock файл | ✅ Ready | Reproducible builds |
| Semver валидация | ✅ Ready | Пълна Semver 2.0.0 |
| Security policies | ✅ Ready | Signing, trust store |

### LSP (Basic)

| Функция | Статус | Описание |
|---------|--------|----------|
| LSP Server | ✅ Ready | tower-lsp в Rust |
| Document Sync | ✅ Ready | Full и incremental |
| Completions | ✅ Ready | Keywords, symbols |
| Hover | ✅ Ready | Type info, docs |
| Diagnostics | ✅ Ready | Real-time errors |
| Go-to Definition | ✅ Ready | Symbol resolution |

### Стандартна библиотека

| Модул | Статус | Описание |
|-------|--------|----------|
| `мат` | ✅ Ready | Математически функции |
| `текст` | ✅ Ready | String операции |
| `списък` | ✅ Ready | List utilities |
| `речник` | ✅ Ready | Dict utilities |
| `файл` | ✅ Ready | File I/O |
| `json` | ✅ Ready | JSON parse/stringify |
| `време` | ✅ Ready | Date/time |
| `случайни` | ✅ Ready | Random numbers |

---

## ⚠️ Advanced / Beta

Функционални, но може да има промени в API.

| Компонент | Път | Причина за Beta |
|-----------|-----|-----------------|
| Web Playground | `playground_v3/` | UI/UX подобрения |
| Registry Server | `registry/` | Scaling, auth |
| Docker Setup | `docker-compose.yml` | Production config |
| Python Bridge | `core/python_bridge.py` | Interop edge cases |
| Debugger | `core/debugger.py` | Breakpoints, stepping |
| Profiler | `core/vm_profiled.py` | Performance overhead |

---

## 🆕 Backend v2 API (backend-full-update)

Нов backend API с подобрена диагностика и error handling.

| Компонент | Път | Статус | Описание |
|-----------|-----|--------|----------|
| BackendResult | `core/backend/result.py` | ✅ Stable | Структуриран резултат |
| BackendError | `core/backend/result.py` | ✅ Stable | Типизирани грешки |
| compile_with_result() | `core/backend/compiler.py` | ✅ Stable | Нов v2 метод |
| serialize_ir | `core/backend/utils.py` | ✅ Stable | IR с версия |
| compile_aot_v2 | `core/rust_integration.py` | ⚠️ Beta | Rust AOT v2 |
| backend-compile CLI | `cli/zhar.py` | ⚠️ Beta | Нова CLI команда |

### Миграция от v1 към v2

```python
# v1 (legacy - запазен)
bytecode, native_code, error = compiler.compile(ir, target)

# v2 (нов - препоръчан)
result = compiler.compile_with_result(ir, target)
if result.success:
    # използвай result.bytecode или result.native_code
else:
    print(result.error, result.error_code)
```

---

## 🧪 Experimental

В активна разработка. **НЕ** използвайте в production.

| Компонент | Път | Статус | Бележки |
|-----------|-----|--------|---------|
| Go Core | `core/backend/go/` | 🧪 Inactive | Алтернативен backend |
| AI Assistant | `assistant/` | 🧪 Early | Код помощник |
| ML Integration | `core/ml/` | 🧪 Prototype | ML inference |
| MLX Backend | `core/mlx/` | 🧪 Prototype | Apple Silicon ML |
| Native FFI | `core/native/` | 🧪 WIP | C/C++ bindings |
| PHP Bridge | `core/bridges/php_bridge.py` | 🧪 Partial | PHP interop |
| Ruby Bridge | `core/bridges/ruby_bridge.py` | 🧪 Partial | Ruby interop |
| Hero: IoT | `hero_projects/iot_sensor_simulator/` | 🧪 Demo | Showcase only |

---

## 📊 Release Gate Checklist

### За v1.0.0 Release

```
✅ Must-Have Stable
├── ✅ Език: Лексер, Парсер, Type Checker
├── ✅ VM: Python + Rust backends
├── ✅ CLI: run, check, fmt, test, repl, build
├── ✅ ZPM: Пълна функционалност
├── ✅ LSP: Basic features
└── ✅ Std: Core модули

⚠️ Beta (може да влезе в v1.0)
├── ⚠️ Playground: Ако е стабилен
├── ⚠️ Registry: Ако има production instance
└── ⚠️ Debugger: Ако има достатъчно тестове

🧪 Experimental (НЕ влиза в v1.0)
├── 🧪 Go Core
├── 🧪 AI Assistant
├── 🧪 ML/MLX
└── 🧪 Native FFI
```

---

## 🔄 Преход към Stable

| Етап | Критерии |
|------|----------|
| **Experimental → Beta** | Базова функционалност, няма критични бъгове |
| **Beta → Stable** | API freeze, >80% test coverage, документация |
| **Stable → Deprecated** | Заменен от по-нов компонент, 6 месеца предупреждение |

---

## 📅 Timeline

| Milestone | Дата | Статус |
|-----------|------|--------|
| Core Stable | Q4 2024 | ✅ Done |
| ZPM Stable | Q1 2025 | ✅ Done |
| LSP Stable | Q1 2025 | ✅ Done |
| **Language Spec v1.0** | **Декември 2025** | ✅ Complete |
| **Runtime/Toolchain v3.1.0** | **Декември 2025** | ✅ Stable |
| Beta features promotion | Q1 2026 | Planned |
| Runtime v4.0.0 (breaking) | Q2 2026 | Planned |

---

## 📝 Терминология

### Language Specification vs Runtime

- **Language Spec v1.0**: Спецификация на езика (стабилна, дефинирана)
- **Runtime v3.1.0**: Имплементация и tooling (еволюираща, подобряваща се)

### Release Channels

- **Stable**: Production-ready, препоръчително за всички
- **RC (Release Candidate)**: Почти готово, финални тестове
- **Beta**: Нови features, може да има бъгове
- **Alpha**: Експериментално, не за production

---

*Последна актуализация: 15.12.2025*

