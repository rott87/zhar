//! Observability-Driven Development (ODD)
//!
//! This module provides observability-driven development support for ЖАР Core.

pub mod correlation;
pub mod exporters;
pub mod instrumentation;

// Re-export commonly used types
pub use correlation::CorrelationMiddleware;
pub use exporters::{init_otel_exporter, init_prometheus_exporter};
pub use instrumentation::instrument_async;

