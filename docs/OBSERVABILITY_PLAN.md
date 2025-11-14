# Наблюдаемост по дизайн (Tracing, Метрики, Логове)

## 1. Цел
ЖАР да предоставя вградени примитиви за наблюдаемост – структурирани логове, трасета и метрики, достъпни директно от езика и runtime-а.

---

## 2. Езикови конструкции

| Конструкция | Описание | Пример |
|-------------|----------|--------|
| `наблюдавай { ... }` | Създава span, измерва време/памет, логира контекст | `наблюдавай { обработи(заявка) }`
| `@профилирай` | Анотация за функции – автоматично генерира span | `@профилирай("service.handler") функция обработи(...)`
| `@ограничи_ресурс(cpu=50ms, памет=64MB)` | Инструмент за enforcement + telemetry при прехвърляне | `@ограничи_ресурс(cpu=100ms) функция изчисли(...)`
| `логирай(level="info", контекст)` | Структуриран лог с ключ/стойност | `логирай("info", {"user": id})`
| `метрика.инк("requests_total", labels)` | Metics API | `метрика.инк("gpu_jobs", {"cluster": "north"})`

### Синтаксис
```
наблюдавай "tag" с контекст { ключ: стойност } {
    ... код ...
}
```
Компилаторът вкарва instrumentation (Rust runtime), а DSL-ът генерира span + log entries.

---

## 3. Runtime архитектура

1. **Tracing Service** (`rust_core/src/services/tracing_service.rs`)
   - Абстракция върху OpenTelemetry (spans, baggage).
   - Интеграция с `HybridScheduler` и distributed executor.
2. **Metrics Service** (`metrics_service.rs`)
   - Prometheus exporter (counters, histograms, gauges).
   - In-process aggregation + optional OTLP export.
3. **Logging Service**
   - Структурирани JSON логове (stdout/file) + OTLP Logs (опция).
4. **Python API** (`core/observability.py`)
   - `наблюдавай`, `логирай`, `метрика.*` – обвивки към Rust services.

---

## 4. OpenTelemetry/Prometheus интеграция

| Feature | Детайли |
|---------|---------|
| OTLP Tracing | Конфигурация чрез `OTEL_EXPORTER_OTLP_ENDPOINT` или `zhar.toml`.
| Prometheus endpoint | `zhar run --prometheus-port 9464` → Rust runtime експортира `/metrics`.
| Resource attributes | `service.name=app`, `cluster=node-id`, `deployment.environment`.
| Sampling | параметри в config (`always_on`, `probabilistic`, `parent`).

---

## 5. Езиков API (пример)

```zhar
@профилирай("handlers.process")
@ограничи_ресурс(cpu=50ms, памет=32MB)
функция обработи(заявка) {
    наблюдавай "обработка" с контекст {"user": заявка.потребител} {
        логирай("info", {"event": "start", "req_id": заявка.id})
        метрика.инк("requests_total", {"endpoint": "обработи"})
        връщай услугa.изпълни(заявка)
    }
}
```

---

## 6. План за имплементация

1. **DSL & компилатор**
   - Нови ключови думи/анотации + AST/IR метаданни.
   - Генериране на `ObservabilityInstruction` в Typed IR.
2. **Rust Services**
   - `metrics_service.rs`, разширен `tracing_service.rs`, logging sink.
   - API: `SpanHandle`, `MetricHandle`, `ResourceLimiter`.
3. **Python слой**
   - `core/observability.py` с функции `наблюдавай`, `логирай`, `метрика.*` (PyO3 bindings).
4. **CLI + Config**
   - `zhar run --otel-endpoint`, `--prometheus-port`, `--log-format json`.
   - `zhar.toml` -> `[observability]` секция.
5. **Telemetry от runtime**
   - HybridScheduler, distributed executor, JIT, discovery → emit spans/metrics.

---

## 7. Открити задачи

- [ ] Language grammar updates (наблюдавай, анотации).
- [ ] Typed IR support (`observability` metadata).
- [ ] Rust services (metrics exporter, structured logging).
- [ ] Python API + bindings.
- [ ] CLI/config интеграция.
- [ ] Docs + примери (`examples/observability/`).

