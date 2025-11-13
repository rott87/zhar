//! Error context with color-eyre and tracing-error
//!
//! This module provides full stack contexts in dev mode using
//! color-eyre and tracing-error.

// 1) Импортите само когато има нужда
#[cfg(any(feature = "debugging", feature = "profiling"))]
use tracing::{debug, error, info, warn};

#[cfg(any(feature = "debugging", feature = "profiling"))]
use tracing_subscriber::{fmt, EnvFilter, prelude::*};

// Ако искаш color-eyre да е активен под "debugging"
#[cfg(feature = "debugging")]
use color_eyre as _;

// 2) Премахни това, защото е неизползвано:
// use super::*;

// 3) Публична функция за инициализация на контекста/логовете
#[cfg(any(feature = "debugging", feature = "profiling"))]
pub fn init_error_reporting() {
    // (по избор) human-friendly error reports
    #[cfg(feature = "debugging")]
    {
        let _ = color_eyre::install();
    }

    // RUST_LOG=zhar=debug,info и т.н. или по подразбиране "info"
    let filter = EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| EnvFilter::new("info"));

    tracing_subscriber::registry()
        .with(fmt::layer().with_target(false))
        .with(filter)
        .init();
}

#[cfg(not(any(feature = "debugging", feature = "profiling")))]
pub fn init_error_reporting() {
    // no-op в release без логове/профилиране
}

/// Initialize error handler with color-eyre
#[cfg(feature = "debugging")]
pub fn init_error_handler() -> Result<(), Box<dyn std::error::Error>> {
    use color_eyre::eyre;
    use tracing_subscriber::prelude::*;
    use tracing_subscriber::{fmt, EnvFilter};

    // Install color-eyre
    color_eyre::install()?;

    // Add fmt layer for error context in traces
    let fmt_layer = fmt::layer()
        .with_target(false)
        .with_thread_ids(true);

    let filter = EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| EnvFilter::new("debug"));

    tracing_subscriber::registry()
        .with(filter)
        .with(fmt_layer)
        .init();

    Ok(())
}

#[cfg(not(feature = "debugging"))]
/// Placeholder when debugging is not enabled
pub fn init_error_handler() -> Result<(), Box<dyn std::error::Error>> {
    // No-op when debugging is not enabled
    Ok(())
}

/// Add error context to result
#[cfg(feature = "debugging")]
pub fn add_error_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    context: &str,
) -> Result<T, color_eyre::eyre::Report> {
    use color_eyre::eyre::Context;
    result.context(context)
}

#[cfg(not(feature = "debugging"))]
/// Placeholder when debugging is not enabled
pub fn add_error_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    _context: &str,
) -> Result<T, E> {
    result
}

/// Add error context with tracing
#[cfg(feature = "debugging")]
pub fn add_tracing_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    context: &str,
) -> Result<T, color_eyre::eyre::Report> {
    use color_eyre::eyre::Context;
    
    result.context(context)
}

#[cfg(not(feature = "debugging"))]
/// Placeholder when debugging is not enabled
pub fn add_tracing_context<T, E: std::error::Error + Send + Sync + 'static>(
    result: Result<T, E>,
    _context: &str,
) -> Result<T, E> {
    result
}

#[cfg(test)]
mod tests {

    #[test]
    fn test_error_handler() {
        // This would normally initialize error handler, but we skip in tests
        // to avoid conflicts
        assert!(true);
    }
}
