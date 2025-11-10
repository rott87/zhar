//! Instrumentation helpers for async functions
//!
//! This module provides helpers for instrumenting async functions with tracing.

use tracing::instrument;

/// Instrument async function with tracing
///
/// This macro adds `tracing::instrument` to async functions,
/// automatically creating spans with correlation_id.
#[macro_export]
macro_rules! instrument_async {
    (
        $(#[$meta:meta])*
        $vis:vis async fn $name:ident($($arg:ident: $arg_type:ty),*) -> $ret:ty
        $body:block
    ) => {
        $(#[$meta])*
        #[tracing::instrument(
            name = stringify!($name),
            skip_all,
            fields(
                correlation_id = tracing::field::Empty,
            )
        )]
        $vis async fn $name($($arg: $arg_type),*) -> $ret {
            // Inject correlation_id from current span
            let span = tracing::Span::current();
            if let Some(correlation_id) = span.field("correlation_id") {
                span.record("correlation_id", correlation_id);
            } else {
                // Generate new correlation_id if not present
                let correlation_id = uuid::Uuid::new_v4().to_string();
                span.record("correlation_id", correlation_id.as_str());
            }
            
            $body
        }
    };
}

/// Helper for instrumenting async functions with correlation
pub async fn with_instrumentation<F, R>(
    name: &str,
    correlation_id: Option<String>,
    f: F,
) -> R
where
    F: std::future::Future<Output = R>,
{
    let correlation_id = correlation_id.unwrap_or_else(|| uuid::Uuid::new_v4().to_string());
    
    let span = tracing::span!(
        tracing::Level::INFO,
        name,
        correlation_id = correlation_id.as_str(),
    );
    
    let _guard = span.enter();
    f.await
}

/// Helper for instrumenting async functions with full context
pub async fn with_full_instrumentation<F, R>(
    name: &str,
    correlation_id: Option<String>,
    causation_id: Option<String>,
    f: F,
) -> R
where
    F: std::future::Future<Output = R>,
{
    let correlation_id = correlation_id.unwrap_or_else(|| uuid::Uuid::new_v4().to_string());
    
    let span = if let Some(causation_id) = causation_id {
        tracing::span!(
            tracing::Level::INFO,
            name,
            correlation_id = correlation_id.as_str(),
            causation_id = causation_id.as_str(),
        )
    } else {
        tracing::span!(
            tracing::Level::INFO,
            name,
            correlation_id = correlation_id.as_str(),
        )
    };
    
    let _guard = span.enter();
    f.await
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn test_with_instrumentation() {
        let result = with_instrumentation("test", None, async {
            42
        }).await;
        
        assert_eq!(result, 42);
    }

    #[tokio::test]
    async fn test_with_full_instrumentation() {
        let result = with_full_instrumentation(
            "test",
            Some("correlation-1".to_string()),
            Some("causation-1".to_string()),
            async {
                42
            },
        ).await;
        
        assert_eq!(result, 42);
    }
}

