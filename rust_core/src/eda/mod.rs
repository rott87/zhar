//! Event-Driven Architecture (EDA)
//!
//! This module provides event-driven architecture support for ЖАР Core.

pub mod events;
pub mod schemas;
pub mod brokers;
pub mod idempotency;
pub mod observability;

// Re-export commonly used types
pub use events::{Event, EventMetadata, GenericEvent, EventHandler, EventPublisher, EventSubscriber};
pub use schemas::{SchemaFormat, EventSchema, SchemaRegistry, SchemaSerializer};
pub use brokers::EventBroker;
pub use idempotency::{DeduplicationStore, IdempotentEventProcessor};
pub use observability::{EventObservability, ObservableEventHandler};

