//! Correlation middleware for tracing
//!
//! This module provides middleware for injecting correlation_id into spans
//! and adding it to all logs and metrics.

use tracing::{span, Level, Span};
use std::sync::Arc;
use tokio::sync::RwLock;
use uuid::Uuid;

/// Correlation context
#[derive(Debug, Clone)]
pub struct CorrelationContext {
    /// Correlation ID for tracing across services
    pub correlation_id: String,
    /// Causation ID (ID of event that caused this)
    pub causation_id: Option<String>,
    /// Additional metadata
    pub metadata: std::collections::HashMap<String, String>,
}

impl CorrelationContext {
    /// Create new correlation context
    pub fn new(correlation_id: String) -> Self {
        Self {
            correlation_id,
            causation_id: None,
            metadata: std::collections::HashMap::new(),
        }
    }

    /// Create new correlation context with causation
    pub fn with_causation(correlation_id: String, causation_id: String) -> Self {
        Self {
            correlation_id,
            causation_id: Some(causation_id),
            metadata: std::collections::HashMap::new(),
        }
    }

    /// Generate new correlation ID
    pub fn generate() -> Self {
        Self::new(Uuid::new_v4().to_string())
    }

    /// Get correlation ID
    pub fn correlation_id(&self) -> &str {
        &self.correlation_id
    }

    /// Get causation ID
    pub fn causation_id(&self) -> Option<&str> {
        self.causation_id.as_deref()
    }
}

/// Correlation middleware for injecting correlation_id into spans
pub struct CorrelationMiddleware {
    context: Arc<RwLock<Option<CorrelationContext>>>,
}

impl CorrelationMiddleware {
    /// Create new correlation middleware
    pub fn new() -> Self {
        Self {
            context: Arc::new(RwLock::new(None)),
        }
    }

    /// Set correlation context
    pub async fn set_context(&self, context: CorrelationContext) {
        let mut ctx = self.context.write().await;
        *ctx = Some(context);
    }

    /// Get correlation context
    pub async fn get_context(&self) -> Option<CorrelationContext> {
        let ctx = self.context.read().await;
        ctx.clone()
    }

    /// Create span with correlation context
    pub async fn create_span(&self, name: &str, level: Level) -> Span {
        let ctx = self.context.read().await;
        
        if let Some(ref context) = *ctx {
            span!(
                level,
                name,
                correlation_id = context.correlation_id.as_str(),
                causation_id = context.causation_id.as_deref(),
            )
        } else {
            // Generate new correlation ID if not set
            let correlation_id = Uuid::new_v4().to_string();
            span!(
                level,
                name,
                correlation_id = correlation_id.as_str(),
            )
        }
    }

    /// Inject correlation context into current span
    pub async fn inject_into_span(&self) {
        let ctx = self.context.read().await;
        
        if let Some(ref context) = *ctx {
            let span = tracing::Span::current();
            span.record("correlation_id", context.correlation_id.as_str());
            
            if let Some(ref causation_id) = context.causation_id {
                span.record("causation_id", causation_id.as_str());
            }
        }
    }

    /// Extract correlation context from current span
    pub async fn extract_from_span() -> Option<CorrelationContext> {
        // Note: Span fields are not directly accessible
        // In practice, correlation_id should be stored in a context or thread-local
        // This is a placeholder - real implementation would use a context store
        None
    }
}

impl Default for CorrelationMiddleware {
    fn default() -> Self {
        Self::new()
    }
}

/// Helper for creating correlation-aware spans
pub async fn with_correlation<F, R>(correlation_id: String, f: F) -> R
where
    F: std::future::Future<Output = R>,
{
    let span = span!(
        Level::INFO,
        "correlation",
        correlation_id = correlation_id.as_str(),
    );
    
    let _guard = span.enter();
    f.await
}

/// Helper for creating correlation-aware spans with causation
pub async fn with_correlation_and_causation<F, R>(
    correlation_id: String,
    causation_id: String,
    f: F,
) -> R
where
    F: std::future::Future<Output = R>,
{
    let span = span!(
        Level::INFO,
        "correlation",
        correlation_id = correlation_id.as_str(),
        causation_id = causation_id.as_str(),
    );
    
    let _guard = span.enter();
    f.await
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn test_correlation_context() {
        let context = CorrelationContext::generate();
        assert!(!context.correlation_id().is_empty());
    }

    #[tokio::test]
    async fn test_correlation_middleware() {
        let middleware = CorrelationMiddleware::new();
        let context = CorrelationContext::generate();
        middleware.set_context(context).await;
        
        let retrieved = middleware.get_context().await;
        assert!(retrieved.is_some());
    }
}

