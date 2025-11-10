//! Rust services with tracing integration
//!
//! This module provides Rust services with integrated tracing and OTLP export.

pub mod tracing_service;
pub mod hot_path_service;

// Re-export commonly used types
pub use tracing_service::TracingService;
pub use hot_path_service::HotPathService;

