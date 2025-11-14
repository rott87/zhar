# ЖАР (Zhar)

![License](https://img.shields.io/badge/license-MIT-brightgreen)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Status](https://img.shields.io/badge/status-active%20development-green)
![CI](https://img.shields.io/badge/CI-passing-brightgreen)

ЖАР е програмен език на български с пълна екосистема: компилатор, VM, Rust backend, FFI мостове и инструменти за наблюдаемост и automation. Използва се както за обучение, така и за продукционни backend-и и distributed сценарии.

## Основни акценти
- **Език на български** – синтаксис, ключови думи и стандартна библиотека с разбираеми имена.
- **Hybrid Scheduler + JIT/AOT + PGO** – `rust_core/src/scheduler.rs` и `docs/RUST_JIT_PGO_PLAN.md` описват многоядрен изпълнител с tiered JIT и AOT билдинг.
- **Наблюдаемост по дизайн** – `docs/OBSERVABILITY_PLAN.md`, `core/observability.py` и `rust_core/src/services/*` предоставят tracing, метрики и ресурсни лимити.
- **Разпределени конструкции** – `docs/DISTRIBUTED_EXECUTION_PLAN.md` + `core/discovery` и `core/distributed` добавят `кластер`, `възел`, `отдалечен_актьор`, `изпълни_на`.
- **AI асистент** – `docs/AI_ASSISTANT_PLAN.md`, `assistant/` и `zhar assistant` CLI дават контекстно-aware предложения (lint, refactor, документация).

## Бърз старт
1. **Инсталация**
   ```bash
   pip install zhar
   ```
2. **Проверка**
   ```bash
   zhar run -e 'Печат("Здравей, ЖАР!")'
   ```
3. **Проект**
   ```bash
   zhar init my_app
   cd my_app
   zhar run main.zhar
   ```

## Език и инструменти
### Български синтаксис
- Поддръжка на Unicode, фразови ключови думи и широк набор от структурирани типове.
- Typed IR (`core/frontend/typed_ir.py`) осигурява богата метаинформация за tooling и оптимизации.

### CLI и toolchain
- `zhar run|repl|check|compile|build|assistant` – виж `cli/zhar.py` за пълна справка.
- `zhar build` генерира байткод или native артефакти (AOT), `zhar compile` работи върху VM байткод.
- Observability флагове: `zhar --otel-endpoint ...` и `--prometheus-port ...` активират tracing/метрики.

### Тестове и документация
- `pytest` покрива Python слоя (виж `tests/`).
- Rust частта използва `cargo test` (пример: `cargo test discovery_service`).
- Документацията е в `docs/` (Markdown), а автоматизирани отчети се намират в `docs/status/` и `docs/updates/`.

## Runtime и производителност
### Hybrid Scheduler
- Реализиран в `rust_core/src/scheduler.rs` – OS нишки + Tokio executor, фонова компилация и безопасно разпределяне на задачи.

### JIT/AOT + PGO
- Планът в `docs/RUST_JIT_PGO_PLAN.md` описва instrument → profile → rebuild pipeline.
- `rust_core/scripts/pgo_build.sh` и `Cargo.toml.pgo` подготвят профилиран билд.

### Наблюдаемост
- `core/observability.py` + `rust_core/src/services/tracing_service.rs` и `metrics_service.rs` осигуряват spans, структурирани логове и метрики.
- Езиковите анотации (`наблюдавай`, `@профилирай`, `@ограничи_ресурс`) са описани в `docs/OBSERVABILITY_PLAN.md` и се интегрират в AST/IR.

### Native и FFI
- Bridge-ове към Python, Ruby, PHP, C/Rust, Go (`core/bridges`, `core/native`, `rust_core/src/ffi_adapter.rs`).
- Manifest форматът (`docs/FFI_MODULE_SPEC.md`, `registry/ffi/`) + loader (`core/ffi_manifest.py`) позволяват compile-time валидация.

## Разпределени сценарии
- `docs/DISTRIBUTED_EXECUTION_PLAN.md` дефинира DSL за `кластер`, `възел`, `изпълни_на`.
- `core/discovery/registry.py` и `rust_core/src/services/discovery_service.rs` поддържат in-memory registry.
- Messaging слой (`core/distributed/messaging.py`) осигурява ack/retry/idempotency; предвиден е Rust транспорт за production.

## AI Асистент
- `zhar assistant "lintни този модул" --file path/to/file.zhar` – събира AST/git контекст (`assistant/context.py`) и връща предложения чрез `assistant/runtime.py`.
- Планът в `docs/AI_ASSISTANT_PLAN.md` описва бъдещите provider-и (локални/отдалечени LLM-и), actions и IDE интеграция.

## Документация и ресурси
- `docs/updates/2.3.0_NEW_UPDATE_PLAN.md` – текущ roadmap.
- `docs/OBSERVABILITY_PLAN.md`, `docs/DISTRIBUTED_DISCOVERY_DESIGN.md`, `docs/RUST_JIT_PGO_PLAN.md`, `docs/AI_ASSISTANT_PLAN.md` – детайлни дизайни.
- `CHANGELOG.md` и `RELEASE_NOTES.md` – исторически промени и release информация.

## История в кратце
- **v1.x** – REPL, CLI, първи VM и модулна система.
- **v2.0** – стабилизирано C++ ядро и богата стандартна библиотека.
- **v2.1** – Unicode-first фронтенд и C ABI.
- **v2.2** – Typed IR, разделение на фронтенд/бекенд, sandbox и строга типизация.
- **2.3.0 draft** – наблюдаемост по дизайн, distributed изпълнение, AI асистент и многоядрен JIT/AOT/PGO.

ЖАР продължава да се развива активно. Следете `docs/updates/` и `CHANGELOG.md` за последни новини или отворете issue/PR, ако имате идеи за подобрение.
