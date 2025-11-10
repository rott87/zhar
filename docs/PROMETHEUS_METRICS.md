# Prometheus Metrics Guide

Пълно ръководство за Prometheus метрики в ЖАР.

## Преглед

Prometheus метрики предоставят:
- **Latency** - latency на операции (lexer/parser/vm)
- **Allocations** - брой алокации
- **Opcodes/sec** - throughput на opcodes

## Метрики

### Latency Metrics

```rust
use metrics::histogram;

// VM step latency
histogram!("vm_step_latency_seconds", latency).record(latency);

// Parser latency
histogram!("parser_latency_seconds", latency).record(latency);

// Lexer latency
histogram!("lexer_latency_seconds", latency).record(latency);
```

### Allocation Metrics

```rust
use metrics::gauge;

// VM allocations
gauge!("vm_allocations_total", allocations).set(allocations as f64);

// Parser allocations
gauge!("parser_allocations_total", allocations).set(allocations as f64);
```

### Opcodes/sec Metrics

```rust
use metrics::counter;

// Opcodes per second
counter!("vm_opcodes_total", "opcode" => opcode_name).increment(1);
counter!("vm_opcodes_per_second", opcodes_per_sec).increment(opcodes_per_sec);
```

## Exporter

### Prometheus Exporter

```rust
use metrics_exporter_prometheus::PrometheusBuilder;

// Initialize Prometheus exporter
let builder = PrometheusBuilder::new();
builder.install()?;

// Metrics are now available at /metrics endpoint
```

### HTTP Endpoint

```rust
use axum::{Router, routing::get};

// Create metrics endpoint
let app = Router::new()
    .route("/metrics", get(|| async { metrics::gather() }));
```

## Използване

### Enable Metrics

```bash
# Enable Prometheus metrics
export METRICS_ENDPOINT=:9090

# Run with metrics
python cli/zhar.py run program.zhar
```

### View Metrics

```bash
# Prometheus metrics
curl http://localhost:9090/metrics
```

## Метрики по подразбиране

Следните метрики се записват автоматично:

- `vm_step_latency_seconds` - VM step latency
- `parser_latency_seconds` - Parser latency
- `lexer_latency_seconds` - Lexer latency
- `vm_allocations_total` - VM allocations
- `parser_allocations_total` - Parser allocations
- `vm_opcodes_total` - VM opcodes
- `vm_opcodes_per_second` - VM opcodes/sec

