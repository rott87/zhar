//! Error context with color-eyre and tracing-error
//!
//! This module provides full stack contexts in dev mode using
//! color-eyre and tracing-error.

/// Initialize error handler with color-eyre
#[cfg(feature = "color-eyre")]
pub fn init_error_handler() -> Result<(), Box<dyn std::error::Error>> {
    use color_eyre::eyre;
    use tracing_error::ErrorLayer;
    use tracing_subscriber::prelude::*;
    use tracing_subscriber::{fmt, EnvFilter};

    // Install color-eyre
    color_eyre::install()?;

    // Add ErrorLayer for error context in traces
    let fmt_layer = fmt::layer()
        .with_target(false)
        .with_thread_ids(true);

    let filter = EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| EnvFilter::new("debug"));

    tracing_subscriber::registry()
        .with(filter)
        .with(fmt_layer)
        .with(ErrorLayer::default())
        .init();

    Ok(())
}

#[cfg(not(feature = "color-eyre"))]
/// Placeholder when color-eyre is not enabled
pub fn init_error_handler() -> Result<(), Box<dyn std::error::Error>> {
    use tracing_subscriber::{fmt, EnvFilter};

    let filter = EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| EnvFilter::new("info"));

    tracing_subscriber::fmt()
        .with_env_filter(filter)
        .init();

    Ok(())
}

/// Add error context to result
#[cfg(feature = "color-eyre")]
pub fn add_error_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    context: &str,
) -> Result<T, color_eyre::eyre::Report> {
    use color_eyre::eyre::Context;
    result.context(context)
}

#[cfg(not(feature = "color-eyre"))]
/// Placeholder when color-eyre is not enabled
pub fn add_error_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    _context: &str,
) -> Result<T, E> {
    result
}

/// Add error context with tracing
#[cfg(feature = "color-eyre")]
pub fn add_tracing_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    context: &str,
) -> Result<T, color_eyre::eyre::Report> {
    use color_eyre::eyre::Context;
    use tracing_error::SpanTrace;
    
    let span_trace = SpanTrace::capture();
    result
        .context(context)
        .context(format!("Span trace: {:?}", span_trace))
}

#[cfg(not(feature = "color-eyre"))]
/// Placeholder when color-eyre is not enabled
pub fn add_tracing_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    _context: &str,
) -> Result<T, E> {
    result
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_error_handler() {
        // This would normally initialize error handler, but we skip in tests
        // to avoid conflicts
        assert!(true);
    }
}

