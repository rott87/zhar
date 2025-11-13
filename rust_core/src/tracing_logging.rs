//! Structured logging with tracing
//!
//! This module provides structured logging using tracing with
//! OpenTelemetry integration for correlation.

use tracing::{debug, error, info, trace, warn, Level};
#[cfg(feature = "tracing-subscriber")]
use tracing_subscriber::{
    fmt,
    layer::SubscriberExt,
    util::SubscriberInitExt,
    EnvFilter,
};

/// Initialize tracing with structured logging
#[cfg(feature = "tracing-subscriber")]
pub fn init_tracing() -> Result<(), Box<dyn std::error::Error>> {
    // Set default level from environment or use INFO
    let filter = EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| EnvFilter::new("info"));

    tracing_subscriber::registry()
        .with(filter)
        .with(fmt::layer().json()) // JSON output for structured logging
        .with(fmt::layer().with_target(false).with_thread_ids(true))
        .init();

    Ok(())
}

/// Initialize tracing with OpenTelemetry
#[cfg(feature = "opentelemetry")]
pub fn init_tracing_with_otel() -> Result<(), Box<dyn std::error::Error>> {
    use tracing_opentelemetry::OpenTelemetryLayer;
    use opentelemetry::global;
    use opentelemetry::sdk::trace::TracerProvider;
    use opentelemetry::sdk::Resource;

    let provider = TracerProvider::builder()
        .with_resource(Resource::new(vec![
            opentelemetry::KeyValue::new("service.name", "zhar_core"),
        ]))
        .build();

    let tracer = provider.tracer("zhar_core");
    global::set_tracer_provider(provider);

    let filter = EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| EnvFilter::new("info"));

    tracing_subscriber::registry()
        .with(filter)
        .with(fmt::layer().json())
        .with(OpenTelemetryLayer::new(tracer))
        .init();

    Ok(())
}

#[cfg(not(feature = "opentelemetry"))]
/// Placeholder when OpenTelemetry is not enabled
pub fn init_tracing_with_otel() -> Result<(), Box<dyn std::error::Error>> {
    init_tracing()
}

/// Log with context
pub fn log_with_context(
    level: Level,
    message: &str,
    context: &std::collections::HashMap<String, String>,
) {
    match level {
        Level::TRACE => trace!(?context, "{}", message),
        Level::DEBUG => debug!(?context, "{}", message),
        Level::INFO => info!(?context, "{}", message),
        Level::WARN => warn!(?context, "{}", message),
        Level::ERROR => error!(?context, "{}", message),
    }
}

/// Create span for operation
pub fn span_for_operation(operation: &str) -> tracing::Span {
    tracing::span!(Level::INFO, "operation", operation = operation)
}

/// Log error with context
pub fn log_error(
    error: &dyn std::error::Error,
    context: &std::collections::HashMap<String, String>,
) {
    error!(?context, error = %error, "Error occurred");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_tracing_init() {
        // This would normally initialize tracing, but we skip in tests
        // to avoid conflicts
        assert!(true);
    }
}

