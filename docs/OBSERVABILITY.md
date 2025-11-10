# Observability Guide - Tracing IDs from Lexer to VM

Пълно ръководство за observability в ЖАР с tracing IDs от лексер до VM.

## Преглед

Observability системата в ЖАР предоставя:
- **Tracing IDs** - correlation_id от лексер до VM
- **Prometheus метрики** - latency/allocs/opcodes/sec
- **Canary runs** - автоматично тестване на примери

## Tracing IDs от Лексер до VM

### Correlation Middleware

Correlation middleware инжектира correlation_id в spans и го добавя към всички логове/метрики:

```rust
use zhar_core::odd::correlation::{CorrelationMiddleware, CorrelationContext};

// Create middleware
let middleware = CorrelationMiddleware::new();

// Set correlation context
let context = CorrelationContext::generate();
middleware.set_context(context).await;

// Create span with correlation
let span = middleware.create_span("lexer", tracing::Level::INFO).await;
let _guard = span.enter();

// All logs and metrics will include correlation_id
tracing::info!("Lexing input");
```

### Tracing Instrumentation

Използвайте `tracing::instrument` на публични async граници:

```rust
use tracing::instrument;

#[instrument(
    name = "parse",
    skip(self),
    fields(
        correlation_id = tracing::field::Empty,
    )
)]
pub async fn parse(&self, input: &str) -> Result<AST, Error> {
    // Inject correlation_id from current span
    let span = tracing::Span::current();
    if let Some(correlation_id) = span.field("correlation_id") {
        span.record("correlation_id", correlation_id);
    } else {
        let correlation_id = uuid::Uuid::new_v4().to_string();
        span.record("correlation_id", correlation_id.as_str());
    }
    
    // Parse input
    Ok(self.parse_impl(input)?)
}
```

### Pipeline Tracing

Tracing IDs се пренасят през целия pipeline:

```
Lexer (correlation_id: abc-123)
  ↓
Parser (correlation_id: abc-123)
  ↓
Semantic Check (correlation_id: abc-123)
  ↓
Compiler (correlation_id: abc-123)
  ↓
VM (correlation_id: abc-123)
```

## Prometheus Метрики

### Latency Metrics

```rust
use metrics::histogram;

// Record latency
histogram!("vm_step_latency_seconds", latency).record(latency);
histogram!("parser_latency_seconds", latency).record(latency);
histogram!("lexer_latency_seconds", latency).record(latency);
```

### Allocation Metrics

```rust
use metrics::gauge;

// Record allocations
gauge!("vm_allocations_total", allocations).set(allocations as f64);
gauge!("parser_allocations_total", allocations).set(allocations as f64);
```

### Opcodes/sec Metrics

```rust
use metrics::counter;

// Record opcodes
counter!("vm_opcodes_total", "opcode" => opcode_name).increment(1);
counter!("vm_opcodes_per_second", opcodes_per_sec).increment(opcodes_per_sec);
```

### Prometheus Exporter

```rust
use metrics_exporter_prometheus::PrometheusBuilder;

// Initialize Prometheus exporter
let builder = PrometheusBuilder::new();
builder.install()?;

// Metrics are now available at /metrics endpoint
```

## Canary Runs за Примери

### Canary Test Runner

```python
# scripts/canary_runner.py
import subprocess
import json
from pathlib import Path

def run_canary_tests():
    """Run canary tests on examples."""
    examples_dir = Path("examples")
    results = {}
    
    for example_file in examples_dir.glob("**/*.zhar"):
        try:
            result = subprocess.run(
                ["python", "cli/zhar.py", "run", str(example_file)],
                capture_output=True,
                timeout=30
            )
            results[str(example_file)] = {
                "status": "success" if result.returncode == 0 else "failed",
                "stdout": result.stdout.decode(),
                "stderr": result.stderr.decode(),
            }
        except subprocess.TimeoutExpired:
            results[str(example_file)] = {
                "status": "timeout",
                "stdout": "",
                "stderr": "Timeout after 30s",
            }
    
    return results
```

### CI Integration

```yaml
# .github/workflows/canary.yml
- name: 🧪 Run canary tests
  run: |
    python scripts/canary_runner.py
    # Fail on canary failures
```

## Използване

### Enable Observability

```bash
# Enable tracing
export RUST_LOG=info
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317

# Enable Prometheus metrics
export METRICS_ENDPOINT=:9090

# Run with observability
python cli/zhar.py run program.zhar
```

### View Metrics

```bash
# Prometheus metrics
curl http://localhost:9090/metrics

# Tracing spans
# View in Jaeger or other tracing backend
```

## Best Practices

1. **Always use correlation_id** - инжектирайте correlation_id във всички spans
2. **Record metrics** - записвайте latency/allocs/opcodes/sec метрики
3. **Canary tests** - изпълнявайте canary тестове на примери
4. **Tracing IDs** - пренасяйте correlation_id през целия pipeline

