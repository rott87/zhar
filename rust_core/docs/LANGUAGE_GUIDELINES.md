# Rust Language Guidelines

This guide explains language-level best practices for the ЖАР Rust Core.

## Table of Contents

1. [Error Handling](#error-handling)
2. [Logging and Tracing](#logging-and-tracing)
3. [Stable API Design](#stable-api-design)
4. [Safety and Concurrency](#safety-and-concurrency)
5. [Fuzz and Property Testing](#fuzz-and-property-testing)
6. [Best Practices](#best-practices)

## Error Handling

### Library Errors: thiserror

For library code, use `thiserror` for structured error types:

```rust
use thiserror::Error;

#[derive(Error, Debug)]
pub enum ZharLibraryError {
    #[error("Memory error: {message}")]
    Memory {
        message: String,
        #[source]
        source: Option<Box<dyn std::error::Error + Send + Sync>>,
    },
}
```

### Binary Errors: anyhow

For binary applications, use `anyhow` for error handling:

```rust
use anyhow::{Context, Result};

fn main() -> Result<()> {
    let result = do_something()
        .context("Failed to do something")?;
    Ok(())
}
```

### Never Use unwrap() in Critical Paths

**Never use `unwrap()` or `expect()` in critical paths.** Always handle errors properly:

```rust
// ❌ Bad: unwrap() in critical path
let value = result.unwrap();

// ✅ Good: proper error handling
let value = result.map_err(|e| ZharError::runtime(
    format!("Operation failed: {}", e),
    format!("Грешка при операция: {}", e),
))?;

// ✅ Good: use safe_unwrap helper
let value = result.safe_unwrap("operation")?;
```

### Safe Error Handling Helpers

Use the provided safe error handling helpers:

```rust
use zhar_core::safe_error_handling::{SafeUnwrap, SafeUnwrapOption};

// Safe unwrap for Result
let value = result.safe_unwrap("context")?;

// Safe unwrap for Option
let value = option.safe_unwrap("context")?;
```

## Logging and Tracing

### Structured Logging with tracing

Use `tracing` for structured logging:

```rust
use tracing::{debug, error, info, warn};

// Simple logging
info!("Operation completed");
error!("Operation failed: {}", error);

// Logging with context
let mut context = std::collections::HashMap::new();
context.insert("operation".to_string(), "test".to_string());
zhar_core::tracing_logging::log_with_context(
    tracing::Level::INFO,
    "Operation completed",
    &context,
);
```

### OpenTelemetry Integration

For distributed tracing, use OpenTelemetry:

```rust
use zhar_core::tracing_logging::init_tracing_with_otel;

// Initialize with OpenTelemetry
init_tracing_with_otel()?;

// Use spans for correlation
let span = zhar_core::tracing_logging::span_for_operation("operation");
let _guard = span.enter();
// Operations within span are correlated
```

### Log Levels

- `trace!`: Very detailed debugging
- `debug!`: Debugging information
- `info!`: General information
- `warn!`: Warnings
- `error!`: Errors

## Stable API Design

### Never Export async fn in ABI

**Never export async functions in ABI.** Use callbacks or blocking wrappers:

```rust
// ❌ Bad: async fn in public API
pub async fn execute_async() -> Result<()> { }

// ✅ Good: blocking wrapper
pub fn execute() -> Result<()> {
    tokio::runtime::Runtime::new()?.block_on(async {
        // async work
    })
}
```

### Use Newtype Wrappers

Use newtype wrappers for stable API types:

```rust
use zhar_core::stable_api::StableId;

// Stable ID type
let id = StableId::new(42);
let value = id.value();
```

### Opaque Types

Use opaque types for internal representation:

```rust
use zhar_core::stable_api::StableConfig;

// Internal representation can change without breaking API
let config = StableConfig::new(1024, true, 512);
let max_memory = config.max_memory();
```

## Safety and Concurrency

### Prefer &mut/borrow over Arc<Mutex<...>>

**Prefer borrowing over shared ownership when possible:**

```rust
// ❌ Bad: unnecessary Arc<Mutex>
fn process(data: Arc<Mutex<Data>>) {
    let guard = data.lock().unwrap();
    // ...
}

// ✅ Good: use &mut
fn process(data: &mut Data) {
    // ...
}
```

### Use parking_lot for Contention

When shared ownership is necessary, use `parking_lot` for better performance:

```rust
use parking_lot::{Mutex, RwLock};

// Faster than std::sync::Mutex under contention
let data = Mutex::new(0);
let guard = data.lock(); // No unwrap needed

// Faster than std::sync::RwLock
let data = RwLock::new(0);
let read_guard = data.read(); // No unwrap needed
```

### When to Use Arc<Mutex<...>>

Use `Arc<Mutex<...>>` only when:
- Multiple threads need shared ownership
- Lifetime cannot be managed with borrowing
- Performance is not critical

## Fuzz and Property Testing

### Fuzz Testing for Parsers

Fuzz testing is mandatory for parsers, serialization, and broker clients:

```rust
#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    // Fuzz parser with arbitrary input
    if let Ok(input) = std::str::from_utf8(data) {
        // Parse input
        let _ = parse(input);
    }
});
```

### Property-Based Testing

Use `proptest` for property-based testing:

```rust
use proptest::prelude::*;

proptest! {
    #[test]
    fn test_serialization_roundtrip(value in any::<Vec<i32>>()) {
        // Property: serialize and deserialize should be idempotent
        let serialized = serialize(&value);
        let deserialized = deserialize(&serialized);
        prop_assert_eq!(value, deserialized);
    }
}
```

### Running Fuzz Tests

```bash
# Install cargo-fuzz
cargo install cargo-fuzz

# Run fuzz tests
cargo fuzz run parser_fuzz
cargo fuzz run serialization_fuzz
```

## Best Practices

### 1. Always Handle Errors

Never use `unwrap()` or `expect()` in critical paths:

```rust
// ❌ Bad
let value = result.unwrap();

// ✅ Good
let value = result.safe_unwrap("context")?;
```

### 2. Use Structured Logging

Use `tracing` for structured logging:

```rust
use tracing::info;

info!(operation = "test", "Operation completed");
```

### 3. Design Stable APIs

- Never export async fn in ABI
- Use newtype wrappers
- Use opaque types for internal representation

### 4. Prefer Borrowing

Prefer `&mut` over `Arc<Mutex<...>>`:

```rust
// ✅ Good
fn process(data: &mut Data) { }

// ❌ Avoid unless necessary
fn process(data: Arc<Mutex<Data>>) { }
```

### 5. Use parking_lot for Contention

Use `parking_lot` when shared ownership is necessary:

```rust
use parking_lot::Mutex;

let data = Mutex::new(0);
let guard = data.lock(); // No unwrap needed
```

### 6. Fuzz Test Critical Code

Fuzz test parsers, serialization, and broker clients:

```bash
cargo fuzz run parser_fuzz
```

### 7. Use Property-Based Testing

Use property-based testing for invariants:

```rust
proptest! {
    #[test]
    fn test_invariant(input in any::<T>()) {
        prop_assert!(invariant_holds(&input));
    }
}
```

## Examples

### Error Handling

```rust
use zhar_core::error_improved::ZharLibraryError;
use zhar_core::safe_error_handling::SafeUnwrap;

// Library error
let result: Result<i32, String> = Ok(42);
let value = result.safe_unwrap("operation")?;

// Binary error
use anyhow::Context;
let value = result.context("Failed to do operation")?;
```

### Structured Logging

```rust
use zhar_core::tracing_logging::init_tracing;

// Initialize tracing
init_tracing()?;

// Use tracing macros
use tracing::info;
info!("Operation completed");
```

### Stable API

```rust
use zhar_core::stable_api::{StableId, StableString, StableConfig};

// Stable types
let id = StableId::new(42);
let string = StableString::from("test");
let config = StableConfig::new(1024, true, 512);
```

### Safe Concurrency

```rust
use parking_lot::Mutex;

// Prefer &mut when possible
fn process(data: &mut Data) { }

// Use parking_lot when shared ownership is needed
let data = Arc::new(Mutex::new(Data::new()));
let guard = data.lock(); // No unwrap needed
```

## Further Reading

- [thiserror Documentation](https://docs.rs/thiserror/)
- [anyhow Documentation](https://docs.rs/anyhow/)
- [tracing Documentation](https://docs.rs/tracing/)
- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/)
- [Proptest Documentation](https://docs.rs/proptest/)
- [libFuzzer Documentation](https://llvm.org/docs/LibFuzzer.html)

