# EDA Test Stand Guide

Пълно ръководство за EDA тестов стенд с mini-pipeline (Kafka/NATS) + replay на събития.

## Преглед

EDA тестов стенд предоставя:
- **Mini-pipeline** - Kafka/NATS/Pulsar брокери
- **Event replay** - replay на събития през Rust Core (eda/)
- **Backpressure tests** - тестове за backpressure
- **Circuit breaker tests** - тестове за circuit breaker

## Mini-Pipeline

### Kafka Pipeline

```bash
# Start Kafka broker (requires Kafka running)
python scripts/eda_replay.py --broker kafka --events tests/eda/events.json
```

### NATS Pipeline

```bash
# Start NATS broker (requires NATS running)
python scripts/eda_replay.py --broker nats --events tests/eda/events.json
```

### Pulsar Pipeline

```bash
# Start Pulsar broker (requires Pulsar running)
python scripts/eda_replay.py --broker pulsar --events tests/eda/events.json
```

## Event Replay

### Replay Events

```bash
# Replay events through Rust Core
python scripts/eda_replay.py --events tests/eda/events.json
```

### Event Format

```json
[
  {
    "event_type": "test.event",
    "payload": "dGVzdCBwYXlsb2Fk",
    "correlation_id": "corr-1",
    "event_id": "event-1",
    "timestamp": 1234567890
  }
]
```

## Backpressure Tests

### Test Backpressure

```bash
# Test backpressure with high event rate
python scripts/eda_replay.py --test-backpressure --events tests/eda/events.json
```

### Backpressure Configuration

- **Max queue size**: 1000 events
- **Backpressure threshold**: 80% of max queue size
- **Recovery threshold**: 50% of max queue size

## Circuit Breaker Tests

### Test Circuit Breaker

```bash
# Test circuit breaker with error simulation
python scripts/eda_replay.py --test-circuit-breaker --events tests/eda/events.json
```

### Circuit Breaker Configuration

- **Error threshold**: 5 errors
- **Timeout**: 60 seconds
- **Success threshold**: 2 successes

## Rust Core Integration

### Event Processing

```rust
use zhar_core::eda::{EventBroker, GenericEvent};

// Create broker
let broker = KafkaBroker::new(config)?;

// Publish event
let event = GenericEvent::new(
    "test.event".to_string(),
    b"payload".to_vec(),
    "correlation-1".to_string(),
);
broker.publish("test-topic", event)?;
```

### Event Replay

```rust
use zhar_core::eda::{EventBroker, GenericEvent};

// Load events from file
let events = load_events_from_file("events.json")?;

// Replay events
for event in events {
    broker.publish("test-topic", event)?;
}
```

## Tests

### EDA Pipeline Tests

```bash
# Run EDA pipeline tests
pytest tests/eda/test_eda_pipeline.py -v -m eda
```

### Backpressure Tests

```bash
# Run backpressure tests
pytest tests/eda/test_eda_pipeline.py::TestBackpressure -v
```

### Circuit Breaker Tests

```bash
# Run circuit breaker tests
pytest tests/eda/test_eda_pipeline.py::TestCircuitBreaker -v
```

## CI Integration

```yaml
# .github/workflows/eda.yml
- name: 🧪 Run EDA tests
  run: |
    pytest tests/eda/ -v -m eda
    
- name: 🔄 Test event replay
  run: |
    python scripts/eda_replay.py --events tests/eda/events.json
```

## Best Practices

1. **Use correlation_id** - винаги използвайте correlation_id за tracing
2. **Test backpressure** - тествайте backpressure с висок event rate
3. **Test circuit breaker** - тествайте circuit breaker с error simulation
4. **Event replay** - използвайте event replay за regression testing

