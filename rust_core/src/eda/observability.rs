//! Event-Driven Architecture - Observability
//!
//! This module provides observability for events using tracing and metrics.

use crate::eda::events::Event;
use tracing::{span, Level, Span};
use std::collections::HashMap;

/// Event observability context
pub struct EventObservability {
    span: Option<Span>,
    metrics: HashMap<String, f64>,
}

impl EventObservability {
    /// Create new event observability context
    pub fn new(event_type: &str, event_id: &str, correlation_id: &str) -> Self {
        let span = span!(
            Level::INFO,
            "event",
            event_type = event_type,
            event_id = event_id,
            correlation_id = correlation_id,
        );

        Self {
            span: Some(span),
            metrics: HashMap::new(),
        }
    }

    /// Enter span
    pub fn enter(&self) -> tracing::span::Entered<'_> {
        self.span.as_ref().unwrap().enter()
    }

    /// Record metric
    pub fn record_metric(&mut self, name: String, value: f64) {
        self.metrics.insert(name, value);
    }

    /// Record event processing time
    pub fn record_processing_time(&mut self, duration_ms: f64) {
        self.record_metric("event.processing_time_ms".to_string(), duration_ms);
    }
}

/// Event handler with observability
pub struct ObservableEventHandler<E: Event> {
    handler: Box<dyn Fn(E) -> Result<(), Box<dyn std::error::Error + Send + Sync>> + Send + Sync>,
}

impl<E: Event> ObservableEventHandler<E> {
    /// Create new observable event handler
    pub fn new<F>(handler: F) -> Self
    where
        F: Fn(E) -> Result<(), Box<dyn std::error::Error + Send + Sync>> + Send + Sync + 'static,
    {
        Self {
            handler: Box::new(handler),
        }
    }

    /// Handle event with observability
    pub fn handle(&self, event: E) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
        let start = std::time::Instant::now();
        let observability = EventObservability::new(
            event.event_type(),
            &event.metadata().event_id,
            &event.metadata().correlation_id,
        );

        let _guard = observability.enter();

        // Record event metadata
        tracing::info!(
            event_type = event.event_type(),
            event_id = event.metadata().event_id.as_str(),
            correlation_id = event.metadata().correlation_id.as_str(),
            causation_id = event.metadata().causation_id.as_deref(),
            "Processing event"
        );

        // Handle event
        let result = (self.handler)(event);

        // Record processing time
        let duration = start.elapsed();
        tracing::info!(
            processing_time_ms = duration.as_millis() as f64,
            "Event processed"
        );

        // Record metrics
        #[cfg(feature = "prometheus")]
        {
            use metrics::counter;
            counter!("events_processed_total", "event_type" => observability.span.as_ref().unwrap().name()).increment(1);
        }

        result
    }
}

/// Initialize metrics exporter
#[cfg(feature = "prometheus")]
pub fn init_metrics_exporter() -> Result<(), Box<dyn std::error::Error>> {
    use metrics_exporter_prometheus::PrometheusBuilder;

    PrometheusBuilder::new()
        .install()
        .map_err(|e| format!("Failed to install Prometheus exporter: {}", e))?;

    Ok(())
}

/// Record event metrics
#[cfg(feature = "prometheus")]
pub fn record_event_metrics(event_type: &str, processing_time_ms: f64, success: bool) {
    use metrics::{counter, histogram};

    counter!("events_total", "event_type" => event_type, "status" => if success { "success" } else { "error" }).increment(1);
    histogram!("event_processing_time_ms", "event_type" => event_type).record(processing_time_ms);
}

/// Export OpenTelemetry traces
#[cfg(feature = "tracing-subscriber")]
pub fn export_otel_traces() -> Result<(), Box<dyn std::error::Error>> {
    use crate::tracing_logging::init_tracing_with_otel;
    init_tracing_with_otel()
}

#[cfg(not(feature = "tracing-subscriber"))]
/// Placeholder when tracing-subscriber is not enabled
pub fn export_otel_traces() -> Result<(), Box<dyn std::error::Error>> {
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::eda::events::{GenericEvent, EventMetadata};

    #[test]
    fn test_event_observability() {
        let metadata = EventMetadata::new(
            "event-1".to_string(),
            "correlation-1".to_string(),
        );
        let event = GenericEvent {
            metadata,
            event_type: "test.event".to_string(),
            payload: vec![],
        };

        let observability = EventObservability::new(
            event.event_type(),
            &event.metadata().event_id,
            &event.metadata().correlation_id,
        );
        assert!(observability.span.is_some());
    }
}

