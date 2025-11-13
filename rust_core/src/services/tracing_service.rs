//! Tracing service with OTLP integration
//!
//! This module provides a tracing service with OTLP exporter integration.

use crate::odd::exporters::init_otel_exporter;
#[cfg(feature = "tracing-subscriber")]
use crate::tracing_logging::init_tracing;
use tracing::{info, instrument};

/// Tracing service with OTLP integration
pub struct TracingService {
    otlp_endpoint: Option<String>,
    initialized: bool,
}

impl TracingService {
    /// Create new tracing service
    pub fn new(otlp_endpoint: Option<String>) -> Self {
        Self {
            otlp_endpoint,
            initialized: false,
        }
    }

    /// Initialize tracing with OTLP
    #[cfg(feature = "tracing-subscriber")]
    #[instrument(skip(self))]
    pub fn init(&mut self) -> Result<(), Box<dyn std::error::Error>> {
        if self.initialized {
            return Ok(());
        }

        info!("Initializing tracing service");

        // Initialize OTLP exporter if endpoint is provided
        if let Some(ref endpoint) = self.otlp_endpoint {
            info!(endpoint = endpoint.as_str(), "Initializing OTLP exporter");
            init_otel_exporter(Some(endpoint.as_str()))?;
        } else {
            info!("Initializing tracing without OTLP");
            init_tracing()?;
        }

        self.initialized = true;
        info!("Tracing service initialized");

        Ok(())
    }

    /// Check if service is initialized
    pub fn is_initialized(&self) -> bool {
        self.initialized
    }

    /// Get OTLP endpoint
    pub fn otlp_endpoint(&self) -> Option<&str> {
        self.otlp_endpoint.as_deref()
    }
}

impl Default for TracingService {
    fn default() -> Self {
        Self::new(None)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_tracing_service() {
        let service = TracingService::new(None);
        assert!(!service.is_initialized());
    }
}

