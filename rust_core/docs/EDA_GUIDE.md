# Event-Driven Architecture (EDA) Guide

This guide explains how to use the Event-Driven Architecture (EDA) support in ЖАР Core.

## Table of Contents

1. [Events](#events)
2. [Event Brokers](#event-brokers)
3. [Schemas and Serialization](#schemas-and-serialization)
4. [Idempotency and Ordering](#idempotency-and-ordering)
5. [Observability](#observability)
6. [Best Practices](#best-practices)

## Events

### Event Metadata

Events include metadata for correlation and idempotency:

```rust
use zhar_core::eda::{EventMetadata, GenericEvent};

// Create event with metadata
let metadata = EventMetadata::new(
    "event-1".to_string(),
    "correlation-1".to_string(),
);

// Create event with causation
let event = GenericEvent::with_causation(
    "test.event".to_string(),
    b"payload".to_vec(),
    "correlation-1".to_string(),
    "causation-1".to_string(),
);
```

### Event Types

- `event_id`: Unique event identifier
- `causation_id`: ID of event that caused this event
- `correlation_id`: For tracing across services
- `timestamp`: When event was created
- `version`: Event version for schema evolution

## Event Brokers

### Kafka

Kafka with transactions for at-least-once → effectively-once:

```rust
use zhar_core::eda::brokers::{KafkaBroker, EventBroker};
use std::collections::HashMap;

// Create Kafka broker
let mut config = HashMap::new();
config.insert("bootstrap.servers".to_string(), "localhost:9092".to_string());
let mut broker = KafkaBroker::new(config)?;

// Enable transactions for effectively-once
broker.enable_transactions()?;

// Publish event
let event = GenericEvent::new(
    "test.event".to_string(),
    b"payload".to_vec(),
    "correlation-1".to_string(),
);
broker.publish("test-topic", event)?;
```

### NATS

NATS for lightweight messaging:

```rust
use zhar_core::eda::brokers::{NatsBroker, EventBroker};

// Create NATS broker
let broker = NatsBroker::new("nats://localhost:4222").await?;

// Publish event
let event = GenericEvent::new(
    "test.event".to_string(),
    b"payload".to_vec(),
    "correlation-1".to_string(),
);
broker.publish("test.subject", event)?;
```

### Pulsar

Pulsar for cloud-native messaging:

```rust
use zhar_core::eda::brokers::{PulsarBroker, EventBroker};

// Create Pulsar broker
let broker = PulsarBroker::new("pulsar://localhost:6650").await?;

// Publish event
let event = GenericEvent::new(
    "test.event".to_string(),
    b"payload".to_vec(),
    "correlation-1".to_string(),
);
broker.publish("test-topic", event)?;
```

## Schemas and Serialization

### Protobuf

Use Protobuf for efficient serialization:

```rust
use zhar_core::eda::schemas::{ProtobufSerializer, SchemaSerializer, EventSchema, SchemaFormat};

let serializer = ProtobufSerializer;
let schema = EventSchema::new(
    SchemaFormat::Protobuf,
    "schema-1".to_string(),
    1,
    b"schema content".to_vec(),
    "test.event".to_string(),
);

let serialized = serializer.serialize(&event, &schema)?;
let deserialized: GenericEvent = serializer.deserialize(&serialized, &schema)?;
```

### Avro

Use Avro with Schema Registry:

```rust
use zhar_core::eda::schemas::{AvroSerializer, SchemaSerializer};

let serializer = AvroSerializer;
let serialized = serializer.serialize(&event, &schema)?;
let deserialized: GenericEvent = serializer.deserialize(&serialized, &schema)?;
```

### Versioned Serialization

Use versioned serialization for schema evolution:

```rust
use zhar_core::eda::schemas::{VersionedEventSerializer, ProtobufSerializer};

let mut serializer = VersionedEventSerializer::new(Box::new(ProtobufSerializer));
serializer.register_schema("test.event".to_string(), schema);

let serialized = serializer.serialize(&event, "test.event")?;
let deserialized: GenericEvent = serializer.deserialize(&serialized, "test.event")?;
```

## Idempotency and Ordering

### Deduplication Store

Use deduplication store for idempotency:

```rust
use zhar_core::eda::idempotency::{InMemoryDeduplicationStore, IdempotentEventProcessor, DeduplicationStore};
use std::sync::Arc;

// Create deduplication store
let store = Arc::new(InMemoryDeduplicationStore::new());
let processor = IdempotentEventProcessor::new(store.clone());

// Process event with idempotency
processor.process(event, |e| {
    // Handle event
    Ok(())
})?;
```

### RocksDB Store

Use RocksDB for persistent deduplication:

```rust
use zhar_core::eda::idempotency::RocksDBDeduplicationStore;

let store = Arc::new(RocksDBDeduplicationStore::new("/path/to/rocksdb")?);
let processor = IdempotentEventProcessor::new(store);
```

### Redis Store

Use Redis with TTL for deduplication:

```rust
use zhar_core::eda::idempotency::RedisDeduplicationStore;

let store = Arc::new(RedisDeduplicationStore::new("redis://localhost:6379").await?);
let processor = IdempotentEventProcessor::new(store);
```

### Business Identifier Hashing

Use business identifier hashing for ordering:

```rust
let business_id = event.metadata().business_id();
let hash = processor.get_business_id_hash(&business_id)?;
```

## Observability

### Tracing

Use tracing spans for event processing:

```rust
use zhar_core::eda::observability::{EventObservability, ObservableEventHandler};

let observability = EventObservability::new(
    event.event_type(),
    &event.metadata().event_id,
    &event.metadata().correlation_id,
);

let _guard = observability.enter();
// Process event within span
```

### Observable Event Handler

Use observable event handler:

```rust
use zhar_core::eda::observability::ObservableEventHandler;

let handler = ObservableEventHandler::new(|event| {
    // Handle event
    Ok(())
});

handler.handle(event)?;
```

### Metrics

Use Prometheus metrics:

```rust
use zhar_core::eda::observability::{init_metrics_exporter, record_event_metrics};

// Initialize metrics exporter
init_metrics_exporter()?;

// Record event metrics
record_event_metrics("test.event", 100.0, true);
```

### OpenTelemetry Export

Export traces to OpenTelemetry Collector:

```rust
use zhar_core::eda::observability::export_otel_traces;

// Export traces
export_otel_traces()?;
```

## Best Practices

### 1. Always Include Metadata

Always include event metadata for correlation:

```rust
let event = GenericEvent::with_causation(
    event_type,
    payload,
    correlation_id,
    causation_id,
);
```

### 2. Use Transactions for Kafka

Enable transactions for effectively-once delivery:

```rust
broker.enable_transactions()?;
```

### 3. Use Deduplication

Always use deduplication for idempotency:

```rust
let processor = IdempotentEventProcessor::new(store);
processor.process(event, handler)?;
```

### 4. Use Business Identifier Hashing

Use business identifier hashing for ordering:

```rust
let hash = processor.get_business_id_hash(&business_id)?;
```

### 5. Use Observability

Always use observability for event processing:

```rust
let handler = ObservableEventHandler::new(handler);
handler.handle(event)?;
```

### 6. Use Versioned Schemas

Use versioned schemas for schema evolution:

```rust
let mut serializer = VersionedEventSerializer::new(serializer);
serializer.register_schema(event_type, schema);
```

### 7. Use TTL for Deduplication

Use TTL for deduplication stores:

```rust
store.mark_processed(event_id, Some(Duration::from_secs(3600)))?;
```

## Examples

### Complete Event Processing

```rust
use zhar_core::eda::*;
use std::sync::Arc;

// Create broker
let broker = KafkaBroker::new(config)?;
broker.enable_transactions()?;

// Create deduplication store
let store = Arc::new(InMemoryDeduplicationStore::new());
let processor = IdempotentEventProcessor::new(store);

// Create observable handler
let handler = ObservableEventHandler::new(|event| {
    // Process event
    Ok(())
});

// Process event
processor.process(event, |e| {
    handler.handle(e)
})?;
```

### Event Publishing with Observability

```rust
use zhar_core::eda::*;

// Create event
let event = GenericEvent::with_causation(
    "test.event".to_string(),
    b"payload".to_vec(),
    "correlation-1".to_string(),
    "causation-1".to_string(),
);

// Publish with observability
let observability = EventObservability::new(
    event.event_type(),
    &event.metadata().event_id,
    &event.metadata().correlation_id,
);
let _guard = observability.enter();

broker.publish("test-topic", event)?;
```

## Further Reading

- [Kafka Transactions](https://kafka.apache.org/documentation/#transactions)
- [NATS Documentation](https://docs.nats.io/)
- [Pulsar Documentation](https://pulsar.apache.org/docs/)
- [OpenTelemetry](https://opentelemetry.io/)
- [Prometheus Metrics](https://prometheus.io/docs/concepts/metric_types/)

