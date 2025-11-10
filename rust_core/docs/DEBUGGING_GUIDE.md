# Debugging and Error Diagnosis Guide

This guide explains how to use debugging and error diagnosis features in ЖАР Core.

## Table of Contents

1. [Error Context](#error-context)
2. [Repro Tests](#repro-tests)
3. [Loom Tests](#loom-tests)
4. [Fuzz Testing](#fuzz-testing)
5. [Best Practices](#best-practices)

## Error Context

### Color-Eyre for Colorful Error Reports

Use color-eyre for colorful error reports in dev mode:

```rust
use zhar_core::debugging::error_context::init_error_handler;

// Initialize error handler
init_error_handler()?;
```

### Tracing-Error for Error Context in Traces

Use tracing-error to add error context to traces:

```rust
use zhar_core::debugging::error_context::{add_error_context, add_tracing_context};

// Add error context
let result = add_error_context(operation(), "Failed to perform operation")?;

// Add tracing context
let result = add_tracing_context(operation(), "Failed to perform operation")?;
```

## Repro Tests

### Fixed Seed Tests

Use fixed seed tests for deterministic testing:

```rust
use zhar_core::debugging::repro_tests::{FixedSeedTest, ReproTest};

#[tokio::test]
async fn test_repro_with_fixed_seed() {
    let test = FixedSeedTest::new(42);
    let seed = test.seed();
    
    // Set seed for deterministic testing
    println!("Running repro test with seed {}", seed);
    
    // Test should be deterministic
    let r1 = test.random();
    let r2 = test.random();
    assert_eq!(r1, r2);
}
```

### Repro Test Macro

Use the repro_test macro for easier repro test creation:

```rust
use zhar_core::repro_test;

repro_test!(
    test_my_repro,
    42  // Fixed seed
);
```

## Loom Tests

### Async Race Condition Tests

Use loom to exhaustively test async race conditions:

```rust
#[cfg(feature = "loom-test")]
#[test]
fn test_async_race_condition() {
    use loom::sync::{Arc, Mutex};
    use loom::thread;
    
    loom::model(|| {
        let data = Arc::new(Mutex::new(0));
        let data_clone = Arc::clone(&data);
        
        let t1 = thread::spawn(move || {
            let mut guard = data_clone.lock().unwrap();
            *guard += 1;
        });
        
        let t2 = thread::spawn(move || {
            let mut guard = data.lock().unwrap();
            *guard += 1;
        });
        
        t1.join().unwrap();
        t2.join().unwrap();
        
        let final_value = data.lock().unwrap();
        assert_eq!(*final_value, 2);
    });
}
```

### Loom Repro Test Macro

Use the loom_repro_test macro for easier loom repro test creation:

```rust
use zhar_core::loom_repro_test;

loom_repro_test!(
    test_my_loom_repro,
    42  // Fixed seed
);
```

## Fuzz Testing

### JSON Parser Fuzz Target

Fuzz test JSON parser:

```rust
use zhar_core::debugging::fuzz_targets::JsonParserFuzzTarget;

let target = JsonParserFuzzTarget;
target.fuzz(input)?;
```

### Protobuf Decoder Fuzz Target

Fuzz test Protobuf decoder:

```rust
use zhar_core::debugging::fuzz_targets::ProtobufDecoderFuzzTarget;

let target = ProtobufDecoderFuzzTarget;
target.fuzz(input)?;
```

### Avro Decoder Fuzz Target

Fuzz test Avro decoder:

```rust
use zhar_core::debugging::fuzz_targets::AvroDecoderFuzzTarget;

let target = AvroDecoderFuzzTarget;
target.fuzz(input)?;
```

### State Machine Fuzz Target

Fuzz test state machine:

```rust
use zhar_core::debugging::fuzz_targets::StateMachineFuzzTarget;

let target = StateMachineFuzzTarget;
target.fuzz(input)?;
```

### Combined Fuzz Target

Fuzz test all targets:

```rust
use zhar_core::debugging::fuzz_targets::CombinedFuzzTarget;

let target = CombinedFuzzTarget::new();
target.fuzz_all(input)?;
```

### Running Fuzz Tests

```bash
# Install cargo-fuzz
cargo install cargo-fuzz

# Run JSON parser fuzz test
cargo fuzz run json_parser_fuzz

# Run Protobuf decoder fuzz test
cargo fuzz run protobuf_decoder_fuzz

# Run Avro decoder fuzz test
cargo fuzz run avro_decoder_fuzz

# Run state machine fuzz test
cargo fuzz run state_machine_fuzz
```

## Best Practices

### 1. Always Use Error Context in Dev

Always use color-eyre and tracing-error in dev mode:

```rust
#[cfg(debug_assertions)]
init_error_handler()?;
```

### 2. Use Fixed Seed for Repro Tests

Always use fixed seed for repro tests:

```rust
let test = FixedSeedTest::new(42);
```

### 3. Use Loom for Async Race Conditions

Always use loom for testing async race conditions:

```rust
#[cfg(feature = "loom-test")]
loom::model(|| {
    // Test async race condition
});
```

### 4. Fuzz Test Parsers/Decoders

Always fuzz test parsers and decoders:

```bash
cargo fuzz run json_parser_fuzz
cargo fuzz run protobuf_decoder_fuzz
cargo fuzz run avro_decoder_fuzz
```

### 5. Fuzz Test State Machines

Always fuzz test state machines:

```bash
cargo fuzz run state_machine_fuzz
```

### 6. Use Combined Fuzz Target

Use combined fuzz target for comprehensive testing:

```rust
let target = CombinedFuzzTarget::new();
target.fuzz_all(input)?;
```

## Examples

### Complete Example

```rust
use zhar_core::debugging::*;

// Initialize error handler
init_error_handler()?;

// Create repro test
let test = FixedSeedTest::new(42);

// Create fuzz target
let fuzz_target = CombinedFuzzTarget::new();

// Fuzz test
fuzz_target.fuzz_all(input)?;
```

### Error Context Example

```rust
use zhar_core::debugging::error_context::{add_error_context, add_tracing_context};

// Add error context
let result = add_error_context(
    operation(),
    "Failed to perform operation"
)?;

// Add tracing context
let result = add_tracing_context(
    operation(),
    "Failed to perform operation"
)?;
```

## Further Reading

- [Color-Eyre Documentation](https://docs.rs/color-eyre/)
- [Tracing-Error Documentation](https://docs.rs/tracing-error/)
- [Loom Documentation](https://github.com/tokio-rs/loom)
- [libFuzzer Documentation](https://llvm.org/docs/LibFuzzer.html)

