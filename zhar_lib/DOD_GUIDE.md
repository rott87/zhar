# Definition of Done (DoD) Ръководство

## Преглед

Системата за проверка на Definition of Done имплементира препоръките от екипа за качество и стабилност на проекта.

## Критерии

### 1. Стабилност

**Цели:**
- Crash-free rate ≥ 99.9%
- Error budget по услуга

**Проверка:**
```python
from zhar_lib import DoDChecker

checker = DoDChecker(crash_free_threshold=99.9, error_budget_percent=0.1)
result = checker.check_stability()

if result.passed:
    print("✅ Стабилността е в норма")
else:
    print(f"❌ Проблем: {result.message}")
```

**Метрики:**
- `crash_free_rate`: Процент на успешни заявки
- `error_budget_remaining`: Оставащ error budget
- `crash_count`: Брой crashes
- `error_count`: Брой грешки

### 2. Ефективност

**Цели:**
- P95 latency под X ms (по подразбиране: 100ms)
- CPU/RAM бюджет по компонент
- Queue lag < Y

**Проверка:**
```python
checker = DoDChecker(
    p95_latency_threshold_ms=100.0,
    cpu_budget_mb=512.0,
    ram_budget_mb=1024.0,
)
result = checker.check_efficiency()
```

**Метрики:**
- `p50_latency_ms`: 50-ти перцентил latency
- `p95_latency_ms`: 95-ти перцентил latency
- `p99_latency_ms`: 99-ти перцентил latency
- `cpu_usage_percent`: CPU използване
- `ram_usage_mb`: RAM използване
- `queue_lag_ms`: Queue lag

### 3. Качество на кода

**Цели:**
- Статичен анализ без "високи"/"критични" грешки
- Покритие ≥ цел (70% unit, 90% critical paths)

**Проверка:**
```python
checker = DoDChecker(
    unit_coverage_target=70.0,
    critical_coverage_target=90.0,
)
result = checker.check_code_quality()
```

**Метрики:**
- `critical_issues`: Брой критични проблеми
- `high_issues`: Брой високи проблеми
- `unit_coverage`: Unit тестове покритие
- `critical_paths_coverage`: Critical paths покритие

### 4. Контракти (Schema Compatibility)

**Цели:**
- Schema compatibility тестове (Avro/Proto) задължителни за merge

**Проверка:**
```python
result = checker.check_schema_compatibility()
```

**Статус:** В процес на имплементация

## Използване

### Python API

```python
from zhar_lib import DoDChecker, check_dod

# Създаване на checker
checker = DoDChecker()

# Проверка на всички критерии
results = checker.check_all()
overall_passed = checker.is_dod_compliant()

# Проверка на конкретна категория
stability_result = checker.check_stability()
efficiency_result = checker.check_efficiency()
code_quality_result = checker.check_code_quality()

# Генериране на отчет
report = checker.generate_report("dod_report.json")
```

### CLI интерфейс

```bash
# Проверка на всички критерии
python -m zhar_lib.cli_dod check

# Проверка на конкретна категория
python -m zhar_lib.cli_dod check --category stability

# С custom thresholds
python -m zhar_lib.cli_dod check \
    --crash-free-threshold 99.9 \
    --p95-latency-threshold 100.0 \
    --unit-coverage 70.0 \
    --critical-coverage 90.0

# С подробен изход и отчет
python -m zhar_lib.cli_dod check --verbose --output dod_report.json
```

### Интеграция в CI/CD

```yaml
# .github/workflows/dod-check.yml
name: DoD Check
on: [push, pull_request]

jobs:
  dod-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - run: pip install -e .[dev]
      - run: python -m zhar_lib.cli_dod check
```

## Метрики

### Събиране на метрики

```python
from zhar_lib import get_metrics_collector

collector = get_metrics_collector()

# Записване на latency
collector.record_latency(50.0)  # в ms

# Записване на грешка
collector.record_error("ValueError", "component_name")

# Записване на crash
collector.record_crash("component_name", "Error message")

# Изчисляване на метрики
perf_metrics = collector.calculate_performance_metrics()
stability_metrics = collector.calculate_stability_metrics()

# Обобщение
summary = collector.get_metrics_summary()
```

### SLA проверки

```python
# Проверка на performance SLA
perf_sla = collector.check_performance_sla(
    p95_threshold_ms=100.0,
    cpu_budget_mb=512.0,
    ram_budget_mb=1024.0,
)

# Проверка на stability SLA
stability_sla = collector.check_stability_sla(
    crash_free_threshold=99.9,
    error_budget_percent=0.1,
)
```

## Конфигурация

### Default стойности

```python
DoDChecker(
    crash_free_threshold=99.9,      # 99.9% crash-free rate
    error_budget_percent=0.1,       # 0.1% error budget
    p95_latency_threshold_ms=100.0, # 100ms P95 latency
    cpu_budget_mb=512.0,            # 512MB CPU budget
    ram_budget_mb=1024.0,           # 1024MB RAM budget
    unit_coverage_target=70.0,      # 70% unit coverage
    critical_coverage_target=90.0,  # 90% critical paths coverage
)
```

### Персонализиране

```python
# За по-строги критерии
strict_checker = DoDChecker(
    crash_free_threshold=99.99,
    p95_latency_threshold_ms=50.0,
    unit_coverage_target=80.0,
    critical_coverage_target=95.0,
)

# За по-леки критерии
lenient_checker = DoDChecker(
    crash_free_threshold=99.0,
    p95_latency_threshold_ms=200.0,
    unit_coverage_target=60.0,
    critical_coverage_target=80.0,
)
```

## Отчети

### JSON формат

```json
{
  "timestamp": "2025-11-10T08:00:00",
  "overall_passed": true,
  "results": {
    "stability": {
      "passed": true,
      "category": "stability",
      "checks": {...},
      "details": {...}
    },
    "efficiency": {...},
    "code_quality": {...},
    "schema_compatibility": {...}
  },
  "summary": {...}
}
```

## Best Practices

1. **Регулярни проверки**: Проверявайте DoD критериите преди всеки merge
2. **Мониторинг**: Следете метриките в production
3. **Алерти**: Настройте алерти при нарушаване на SLA
4. **Документация**: Документирайте промените в thresholds
5. **Автоматизация**: Интегрирайте в CI/CD pipeline

## Troubleshooting

### Проблем: Crash-free rate под threshold

**Решение:**
- Проверете crash logs
- Анализирайте error patterns
- Подобрете error handling

### Проблем: P95 latency над threshold

**Решение:**
- Оптимизирайте критични пътища
- Проверете за bottlenecks
- Разгледайте caching стратегии

### Проблем: Coverage под target

**Решение:**
- Добавете unit тестове
- Покрийте critical paths
- Използвайте coverage reports за идентификация

