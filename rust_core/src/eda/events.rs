//! Event-Driven Architecture - Events
//!
//! This module provides event types and metadata for EDA.

use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::time::{SystemTime, UNIX_EPOCH};

/// Event metadata for correlation and idempotency
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EventMetadata {
    /// Unique event ID
    pub event_id: String,
    /// Causation ID (ID of event that caused this event)
    pub causation_id: Option<String>,
    /// Correlation ID (for tracing across services)
    pub correlation_id: String,
    /// Timestamp when event was created
    pub timestamp: u64,
    /// Event version for schema evolution
    pub version: u32,
    /// Additional metadata
    pub metadata: HashMap<String, String>,
}

impl EventMetadata {
    /// Create new event metadata
    pub fn new(event_id: String, correlation_id: String) -> Self {
        let timestamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_millis() as u64;

        Self {
            event_id,
            causation_id: None,
            correlation_id,
            timestamp,
            version: 1,
            metadata: HashMap::new(),
        }
    }

    /// Create event metadata with causation
    pub fn with_causation(
        event_id: String,
        correlation_id: String,
        causation_id: String,
    ) -> Self {
        let mut metadata = Self::new(event_id, correlation_id);
        metadata.causation_id = Some(causation_id);
        metadata
    }

    /// Get business identifier for hashing
    pub fn business_id(&self) -> String {
        // Use correlation_id as business identifier
        self.correlation_id.clone()
    }
}

/// Base event trait
pub trait Event: Send + Sync {
    /// Get event type name
    fn event_type(&self) -> &str;

    /// Get event metadata
    fn metadata(&self) -> &EventMetadata;

    /// Get event payload as bytes
    fn payload(&self) -> Vec<u8>;
}

/// Generic event wrapper
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GenericEvent {
    pub metadata: EventMetadata,
    pub event_type: String,
    pub payload: Vec<u8>,
}

impl Event for GenericEvent {
    fn event_type(&self) -> &str {
        &self.event_type
    }

    fn metadata(&self) -> &EventMetadata {
        &self.metadata
    }

    fn payload(&self) -> Vec<u8> {
        self.payload.clone()
    }
}

impl GenericEvent {
    /// Create new generic event
    pub fn new(event_type: String, payload: Vec<u8>, correlation_id: String) -> Self {
        let event_id = uuid::Uuid::new_v4().to_string();
        let metadata = EventMetadata::new(event_id, correlation_id);

        Self {
            metadata,
            event_type,
            payload,
        }
    }

    /// Create event with causation
    pub fn with_causation(
        event_type: String,
        payload: Vec<u8>,
        correlation_id: String,
        causation_id: String,
    ) -> Self {
        let event_id = uuid::Uuid::new_v4().to_string();
        let metadata = EventMetadata::with_causation(event_id, correlation_id, causation_id);

        Self {
            metadata,
            event_type,
            payload,
        }
    }
}

/// Event handler trait
pub trait EventHandler<E: Event>: Send + Sync {
    /// Handle event
    fn handle(&self, event: E) -> Result<(), Box<dyn std::error::Error + Send + Sync>>;
}

/// Event publisher trait
pub trait EventPublisher: Send + Sync {
    /// Publish event
    fn publish<E: Event>(&self, event: E) -> Result<(), Box<dyn std::error::Error + Send + Sync>>;
}

/// Event subscriber trait
pub trait EventSubscriber: Send + Sync {
    /// Subscribe to event type
    fn subscribe<E: Event, H: EventHandler<E>>(
        &self,
        event_type: &str,
        handler: H,
    ) -> Result<(), Box<dyn std::error::Error + Send + Sync>>;
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_event_metadata() {
        let metadata = EventMetadata::new(
            "event-1".to_string(),
            "correlation-1".to_string(),
        );
        assert_eq!(metadata.event_id, "event-1");
        assert_eq!(metadata.correlation_id, "correlation-1");
    }

    #[test]
    fn test_generic_event() {
        let event = GenericEvent::new(
            "test.event".to_string(),
            b"payload".to_vec(),
            "correlation-1".to_string(),
        );
        assert_eq!(event.event_type(), "test.event");
    }
}

