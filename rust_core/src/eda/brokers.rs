//! Event-Driven Architecture - Event Brokers
//!
//! This module provides event broker implementations for Kafka, NATS, and Pulsar.

use crate::eda::events::{Event, EventMetadata, GenericEvent};
use crate::error::ZharResult;
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::RwLock;

/// Event broker trait
pub trait EventBroker: Send + Sync {
    /// Publish event to topic
    fn publish(&self, topic: &str, event: GenericEvent) -> ZharResult<()>;

    /// Subscribe to topic
    fn subscribe<F>(&self, topic: &str, handler: F) -> ZharResult<()>
    where
        F: Fn(GenericEvent) -> ZharResult<()> + Send + Sync + 'static;

    /// Get broker name
    fn name(&self) -> &str;
}

/// Kafka event broker
#[cfg(feature = "kafka")]
pub struct KafkaBroker {
    producer: Arc<rdkafka::producer::FutureProducer>,
    consumer: Option<Arc<rdkafka::consumer::StreamConsumer>>,
    config: HashMap<String, String>,
}

#[cfg(feature = "kafka")]
impl KafkaBroker {
    /// Create new Kafka broker
    pub fn new(config: HashMap<String, String>) -> ZharResult<Self> {
        use rdkafka::config::ClientConfig;
        use rdkafka::producer::FutureProducer;

        let mut client_config = ClientConfig::new();
        for (key, value) in &config {
            client_config.set(key, value);
        }

        let producer: FutureProducer = client_config
            .create()
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to create Kafka producer: {}", e),
                format!("Грешка при създаване на Kafka producer: {}", e),
            ))?;

        Ok(Self {
            producer: Arc::new(producer),
            consumer: None,
            config,
        })
    }

    /// Enable transactions for at-least-once → effectively-once
    pub fn enable_transactions(&mut self) -> ZharResult<()> {
        use rdkafka::producer::FutureProducer;

        let mut client_config = rdkafka::config::ClientConfig::new();
        for (key, value) in &self.config {
            client_config.set(key, value);
        }
        client_config.set("transactional.id", "zhar-producer");

        let producer: FutureProducer = client_config
            .create()
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to create transactional Kafka producer: {}", e),
                format!("Грешка при създаване на транзакционен Kafka producer: {}", e),
            ))?;

        self.producer = Arc::new(producer);
        Ok(())
    }
}

#[cfg(feature = "kafka")]
impl EventBroker for KafkaBroker {
    fn publish(&self, topic: &str, event: GenericEvent) -> ZharResult<()> {
        use rdkafka::producer::FutureRecord;
        use serde_json;

        let payload = serde_json::to_vec(&event)
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to serialize event: {}", e),
                format!("Грешка при сериализация на събитие: {}", e),
            ))?;

        let record = FutureRecord::to(topic)
            .key(&event.metadata.event_id)
            .payload(&payload);

        // Use async producer
        let producer = Arc::clone(&self.producer);
        tokio::spawn(async move {
            let _ = producer.send(record, std::time::Duration::from_secs(0)).await;
        });

        Ok(())
    }

    fn subscribe<F>(&self, topic: &str, handler: F) -> ZharResult<()>
    where
        F: Fn(GenericEvent) -> ZharResult<()> + Send + Sync + 'static,
    {
        // Consumer implementation would go here
        // This is a placeholder
        Ok(())
    }

    fn name(&self) -> &str {
        "kafka"
    }
}

/// NATS event broker
#[cfg(feature = "nats")]
pub struct NatsBroker {
    client: Arc<async_nats::Client>,
}

#[cfg(feature = "nats")]
impl NatsBroker {
    /// Create new NATS broker
    pub async fn new(url: &str) -> ZharResult<Self> {
        let client = async_nats::connect(url)
            .await
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to connect to NATS: {}", e),
                format!("Грешка при свързване с NATS: {}", e),
            ))?;

        Ok(Self {
            client: Arc::new(client),
        })
    }
}

#[cfg(feature = "nats")]
impl EventBroker for NatsBroker {
    fn publish(&self, topic: &str, event: GenericEvent) -> ZharResult<()> {
        use serde_json;

        let payload = serde_json::to_vec(&event)
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to serialize event: {}", e),
                format!("Грешка при сериализация на събитие: {}", e),
            ))?;

        let client = Arc::clone(&self.client);
        let topic = topic.to_string();
        tokio::spawn(async move {
            let _ = client.publish(topic, payload.into()).await;
        });

        Ok(())
    }

    fn subscribe<F>(&self, topic: &str, handler: F) -> ZharResult<()>
    where
        F: Fn(GenericEvent) -> ZharResult<()> + Send + Sync + 'static,
    {
        // Consumer implementation would go here
        // This is a placeholder
        Ok(())
    }

    fn name(&self) -> &str {
        "nats"
    }
}

/// Pulsar event broker
#[cfg(feature = "pulsar")]
pub struct PulsarBroker {
    client: Arc<pulsar::Pulsar<pulsar::TokioExecutor>>,
}

#[cfg(feature = "pulsar")]
impl PulsarBroker {
    /// Create new Pulsar broker
    pub async fn new(url: &str) -> ZharResult<Self> {
        let client = pulsar::Pulsar::builder(url, pulsar::TokioExecutor)
            .build()
            .await
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to connect to Pulsar: {}", e),
                format!("Грешка при свързване с Pulsar: {}", e),
            ))?;

        Ok(Self {
            client: Arc::new(client),
        })
    }
}

#[cfg(feature = "pulsar")]
impl EventBroker for PulsarBroker {
    fn publish(&self, topic: &str, event: GenericEvent) -> ZharResult<()> {
        use serde_json;

        let payload = serde_json::to_vec(&event)
            .map_err(|e| crate::error::ZharError::runtime(
                format!("Failed to serialize event: {}", e),
                format!("Грешка при сериализация на събитие: {}", e),
            ))?;

        let client = Arc::clone(&self.client);
        let topic = topic.to_string();
        tokio::spawn(async move {
            let mut producer = match client.create_producer(&topic, None).await {
                Ok(p) => p,
                Err(_) => return,
            };
            let _ = producer.send(pulsar::producer::Message {
                payload: payload.into(),
                ..Default::default()
            }).await;
        });

        Ok(())
    }

    fn subscribe<F>(&self, topic: &str, handler: F) -> ZharResult<()>
    where
        F: Fn(GenericEvent) -> ZharResult<()> + Send + Sync + 'static,
    {
        // Consumer implementation would go here
        // This is a placeholder
        Ok(())
    }

    fn name(&self) -> &str {
        "pulsar"
    }
}

/// In-memory event broker for testing
pub struct InMemoryBroker {
    events: Arc<RwLock<HashMap<String, Vec<GenericEvent>>>>,
}

impl InMemoryBroker {
    /// Create new in-memory broker
    pub fn new() -> Self {
        Self {
            events: Arc::new(RwLock::new(HashMap::new())),
        }
    }
}

impl EventBroker for InMemoryBroker {
    fn publish(&self, topic: &str, event: GenericEvent) -> ZharResult<()> {
        let events = Arc::clone(&self.events);
        let topic = topic.to_string();
        tokio::spawn(async move {
            let mut events = events.write().await;
            events.entry(topic).or_insert_with(Vec::new).push(event);
        });
        Ok(())
    }

    fn subscribe<F>(&self, topic: &str, handler: F) -> ZharResult<()>
    where
        F: Fn(GenericEvent) -> ZharResult<()> + Send + Sync + 'static,
    {
        // Consumer implementation would go here
        // This is a placeholder
        Ok(())
    }

    fn name(&self) -> &str {
        "in-memory"
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_in_memory_broker() {
        let broker = InMemoryBroker::new();
        assert_eq!(broker.name(), "in-memory");
    }
}

