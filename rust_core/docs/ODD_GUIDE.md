# Observability-Driven Development (ODD) Guide

This guide explains how to use Observability-Driven Development (ODD) in ЖАР Core.

## Table of Contents

1. [Instrumentation](#instrumentation)
2. [Correlation](#correlation)
3. [Exporters](#exporters)
4. [Best Practices](#best-practices)

## Instrumentation

### Tracing Instrument on Public Async Boundaries

Use `tracing::instrument` on all public async functions:

```rust
use tracing::instrument;

#[instrument(
    name = "my_async_function",
    skip(self, arg),
    fields(
        correlation_id = tracing::field::Empty,
    )
)]
pub async fn my_async_function(&self, arg: String) -> Result<(), Error> {
    // Inject correlation_id from current span
    let span = tracing::Span::current();
    if let Some(correlation_id) = span.field("correlation_id") {
        span.record("correlation_id", correlation_id);
    } else {
        let correlation_id = uuid::Uuid::new_v4().to_string();
        span.record("correlation_id", correlation_id.as_str());
    }
    
    // Function body
    Ok(())
}
```

### Helper Macros

Use helper macros for easier instrumentation:

```rust
use zhar_core::odd::instrumentation::with_instrumentation;

let result = with_instrumentation("my_function", None, async {
    // Function body
    42
}).await;
```

## Correlation

### Correlation Middleware

Use correlation middleware to inject correlation_id into spans:

```rust
use zhar_core::odd::correlation::{CorrelationMiddleware, CorrelationContext};

// Create middleware
let middleware = CorrelationMiddleware::new();

// Set correlation context
let context = CorrelationContext::generate();
middleware.set_context(context).await;

// Create span with correlation
let span = middleware.create_span("my_operation", tracing::Level::INFO).await;
let _guard = span.enter();

// All logs and metrics will include correlation_id
tracing::info!("Processing request");
```

### Extract Correlation from Span

Extract correlation context from current span:

```rust
use zhar_core::odd::correlation::CorrelationMiddleware;

let context = CorrelationMiddleware::extract_from_span().await;
if let Some(context) = context {
    let correlation_id = context.correlation_id();
    // Use correlation_id
}
```

### Correlation Helpers

Use helper functions for correlation-aware operations:

```rust
use zhar_core::odd::correlation::{with_correlation, with_correlation_and_causation};

// With correlation only
let result = with_correlation("correlation-1".to_string(), async {
    // Operation
    42
}).await;

// With correlation and causation
let result = with_correlation_and_causation(
    "correlation-1".to_string(),
    "causation-1".to_string(),
    async {
        // Operation
        42
    },
).await;
```

## Exporters

### OpenTelemetry OTLP Exporter

Export traces to OpenTelemetry Collector:

```rust
use zhar_core::odd::exporters::init_otel_exporter;

// Initialize OTLP exporter
init_otel_exporter(Some("http://localhost:4317"))?;
```

### Prometheus Metrics Exporter

Export metrics to Prometheus:

```rust
use zhar_core::odd::exporters::init_prometheus_exporter;

// Initialize Prometheus exporter
init_prometheus_exporter(Some(9090))?;
```

### Initialize Both Exporters

Initialize both OTLP and Prometheus exporters:

```rust
use zhar_core::odd::exporters::init_observability;

// Initialize both exporters
init_observability(
    Some("http://localhost:4317"),  // OTLP endpoint
    Some(9090),                      // Prometheus port
)?;
```

## Best Practices

### 1. Always Instrument Public Async Functions

Always use `tracing::instrument` on public async functions:

```rust
#[instrument(
    name = "public_async_function",
    skip(self),
    fields(
        correlation_id = tracing::field::Empty,
    )
)]
pub async fn public_async_function(&self) -> Result<(), Error> {
    // Function body
    Ok(())
}
```

### 2. Inject Correlation ID

Always inject correlation_id into spans:

```rust
let span = tracing::Span::current();
if let Some(correlation_id) = span.field("correlation_id") {
    span.record("correlation_id", correlation_id);
} else {
    let correlation_id = uuid::Uuid::new_v4().to_string();
    span.record("correlation_id", correlation_id.as_str());
}
```

### 3. Use Correlation Middleware

Use correlation middleware for consistent correlation handling:

```rust
let middleware = CorrelationMiddleware::new();
let context = CorrelationContext::generate();
middleware.set_context(context).await;
```

### 4. Export to OpenTelemetry

Always export traces to OpenTelemetry Collector:

```rust
init_otel_exporter(Some("http://localhost:4317"))?;
```

### 5. Export Metrics to Prometheus

Always export metrics to Prometheus:

```rust
init_prometheus_exporter(Some(9090))?;
```

### 6. Include Correlation in All Logs

All logs should include correlation_id:

```rust
tracing::info!(
    correlation_id = correlation_id.as_str(),
    "Processing request"
);
```

### 7. Include Correlation in All Metrics

All metrics should include correlation_id:

```rust
use metrics::counter;

counter!(
    "requests_total",
    "correlation_id" => correlation_id.as_str(),
).increment(1);
```

## Examples

### Complete Example

```rust
use zhar_core::odd::*;
use tracing::instrument;

// Initialize exporters
init_observability(
    Some("http://localhost:4317"),
    Some(9090),
)?;

// Create correlation middleware
let middleware = CorrelationMiddleware::new();
let context = CorrelationContext::generate();
middleware.set_context(context).await;

// Instrumented async function
#[instrument(
    name = "process_request",
    skip(self),
    fields(
        correlation_id = tracing::field::Empty,
    )
)]
pub async fn process_request(&self, data: String) -> Result<(), Error> {
    // Inject correlation_id
    let span = tracing::Span::current();
    if let Some(correlation_id) = span.field("correlation_id") {
        span.record("correlation_id", correlation_id);
    } else {
        let correlation_id = uuid::Uuid::new_v4().to_string();
        span.record("correlation_id", correlation_id.as_str());
    }

    // Process request
    tracing::info!("Processing request");
    
    // Record metrics
    #[cfg(feature = "prometheus")]
    {
        use metrics::counter;
        counter!("requests_total").increment(1);
    }

    Ok(())
}
```

### Correlation-Aware Handler

```rust
use zhar_core::odd::correlation::{with_correlation, CorrelationContext};

async fn handle_request(request: Request) -> Result<Response, Error> {
    // Extract or generate correlation_id
    let correlation_id = request.headers()
        .get("X-Correlation-ID")
        .and_then(|v| v.to_str().ok())
        .map(|s| s.to_string())
        .unwrap_or_else(|| uuid::Uuid::new_v4().to_string());

    // Process with correlation
    with_correlation(correlation_id, async {
        // Process request
        tracing::info!("Handling request");
        
        // All logs and metrics will include correlation_id
        Ok(Response::new())
    }).await
}
```

## Further Reading

- [Tracing Documentation](https://docs.rs/tracing/)
- [OpenTelemetry](https://opentelemetry.io/)
- [Prometheus](https://prometheus.io/)
- [OTLP Protocol](https://opentelemetry.io/docs/specs/otlp/)

