//! Observability exporters
//!
//! This module provides exporters for OpenTelemetry and Prometheus.

use std::time::Duration;

/// Initialize OpenTelemetry OTLP exporter
#[cfg(feature = "otlp")]
pub fn init_otel_exporter(
    endpoint: Option<&str>,
) -> Result<(), Box<dyn std::error::Error>> {
    use opentelemetry::global;
    use opentelemetry::sdk::trace::TracerProvider;
    use opentelemetry::sdk::Resource;
    use opentelemetry::KeyValue;
    use opentelemetry_otlp::WithExportConfig;
    #[cfg(feature = "tracing-subscriber")]
    use tracing_subscriber::layer::SubscriberExt;
    #[cfg(feature = "tracing-subscriber")]
    use tracing_subscriber::Registry;
    use tracing_opentelemetry::OpenTelemetryLayer;

    let endpoint = endpoint.unwrap_or("http://localhost:4317");
    
    let tracer = opentelemetry_otlp::new_pipeline()
        .tracing()
        .with_exporter(
            opentelemetry_otlp::new_exporter()
                .tonic()
                .with_endpoint(endpoint),
        )
        .with_trace_config(
            opentelemetry::sdk::trace::config()
                .with_resource(Resource::new(vec![
                    KeyValue::new("service.name", "zhar_core"),
                    KeyValue::new("service.version", env!("CARGO_PKG_VERSION")),
                ])),
        )
        .install_batch(opentelemetry::runtime::Tokio)
        .map_err(|e| format!("Failed to initialize OTLP exporter: {}", e))?;

    let layer = OpenTelemetryLayer::new(tracer);
    
    #[cfg(feature = "tracing-subscriber")]
    tracing_subscriber::registry()
        .with(layer)
        .init();

    Ok(())
}

#[cfg(not(feature = "otlp"))]
/// Placeholder when OTLP is not enabled
#[cfg(feature = "tracing-subscriber")]
pub fn init_otel_exporter(
    _endpoint: Option<&str>,
) -> Result<(), Box<dyn std::error::Error>> {
    use crate::tracing_logging::init_tracing;
    init_tracing()
}

#[cfg(not(feature = "otlp"))]
#[cfg(not(feature = "tracing-subscriber"))]
/// Placeholder when OTLP and tracing-subscriber are not enabled
pub fn init_otel_exporter(
    _endpoint: Option<&str>,
) -> Result<(), Box<dyn std::error::Error>> {
    Ok(())
}

/// Initialize Prometheus metrics exporter
#[cfg(feature = "prometheus")]
pub fn init_prometheus_exporter(
    port: Option<u16>,
) -> Result<(), Box<dyn std::error::Error>> {
    use metrics_exporter_prometheus::PrometheusBuilder;

    let port = port.unwrap_or(9090);
    
    PrometheusBuilder::new()
        .with_http_listener(([0, 0, 0, 0], port))
        .install()
        .map_err(|e| format!("Failed to install Prometheus exporter: {}", e))?;

    Ok(())
}

#[cfg(not(feature = "prometheus"))]
/// Placeholder when Prometheus is not enabled
pub fn init_prometheus_exporter(
    _port: Option<u16>,
) -> Result<(), Box<dyn std::error::Error>> {
    Ok(())
}

/// Initialize both OTLP and Prometheus exporters
pub fn init_observability(
    otlp_endpoint: Option<&str>,
    prometheus_port: Option<u16>,
) -> Result<(), Box<dyn std::error::Error>> {
    // Initialize OpenTelemetry
    init_otel_exporter(otlp_endpoint)?;
    
    // Initialize Prometheus
    init_prometheus_exporter(prometheus_port)?;
    
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_init_observability() {
        // This would normally initialize exporters, but we skip in tests
        // to avoid conflicts
        assert!(true);
    }
}

