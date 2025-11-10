# Performance Optimization Guide

This guide explains how to optimize hot paths in the ЖАР Rust Core by reducing allocations and avoiding unnecessary copies.

## Table of Contents

1. [Reducing Allocations](#reducing-allocations)
2. [Avoiding Unnecessary Copies](#avoiding-unnecessary-copies)
3. [Optimized Serialization](#optimized-serialization)
4. [Best Practices](#best-practices)

## Reducing Allocations

### Use SmallVec for Small Collections

`SmallVec` uses stack allocation for small sizes and falls back to heap allocation for larger sizes.

```rust
use zhar_core::optimized_types::SmallVec8;

// Stack-allocated for up to 8 elements
let mut items: SmallVec8<i32> = SmallVec8::new();
items.push(1);
items.push(2);
// No heap allocation for small sizes!
```

### Use ArrayVec for Fixed-Capacity Collections

`ArrayVec` never allocates on the heap but panics if capacity is exceeded.

```rust
use zhar_core::optimized_types::ArrayVec8;

// Fixed capacity, no heap allocation
let mut items: ArrayVec8<i32> = ArrayVec8::new();
items.push(1);
items.push(2);
```

### Use String::with_capacity

Pre-allocate capacity for strings when you know the approximate size.

```rust
use zhar_core::optimized_types::string_with_capacity;

// Pre-allocate capacity
let mut result = string_with_capacity(100);
result.push_str("Hello");
result.push_str(" World");
```

### Use StringBuilder for Multiple Appends

`StringBuilder` pre-allocates capacity and reuses buffers.

```rust
use zhar_core::optimized_types::StringBuilder;

let mut builder = StringBuilder::with_capacity(100);
builder.push_str("Hello");
builder.push(' ');
builder.push_str("World");
let result = builder.build();
```

### Use Bytes for Zero-Copy Byte Buffers

`Bytes` provides zero-copy byte buffers with reference counting.

```rust
use zhar_core::optimized_types::BytesBuilder;

let mut builder = BytesBuilder::with_capacity(100);
builder.extend_from_slice(b"Hello");
builder.push(b' ');
builder.extend_from_slice(b"World");
let result = builder.build(); // Zero-copy Bytes
```

## Avoiding Unnecessary Copies

### Use Cow for Conditional Ownership

`Cow` (Clone on Write) allows zero-copy when the value is borrowed.

```rust
use zhar_core::optimized_types::{to_cow_str, slice_to_cow_str};

// Borrowed - no allocation
let borrowed: Cow<str> = slice_to_cow_str("Hello");

// Owned - allocation only when needed
let owned: Cow<str> = to_cow_str(String::from("World"));
```

### Use Arc<str> for Shared Strings

`Arc<str>` provides zero-copy sharing of immutable strings.

```rust
use zhar_core::optimized_types::{str_to_arc, to_arc_str};

// Share string without copying
let shared: Arc<str> = str_to_arc("Hello");
let shared2 = shared.clone(); // No copy, just reference counting
```

### Use StringInterner for Repeated Strings

`StringInterner` caches strings and returns `Arc<str>` for zero-copy sharing.

```rust
use zhar_core::optimized_types::StringInterner;

let mut interner = StringInterner::new();
let arc1 = interner.intern("test");
let arc2 = interner.intern("test");
// arc1 and arc2 point to the same memory
assert!(Arc::ptr_eq(&arc1, &arc2));
```

### Use &[u8] Instead of Vec<u8> When Possible

Prefer slices over owned vectors when you don't need ownership.

```rust
// Good: no allocation
fn process_bytes(data: &[u8]) {
    // ...
}

// Avoid: unnecessary allocation
fn process_bytes(data: Vec<u8>) {
    // ...
}
```

### Pre-allocate Collections with Capacity

Use `with_capacity` when you know the approximate size.

```rust
// Good: pre-allocated capacity
let mut items = Vec::with_capacity(100);
let mut map = HashMap::with_capacity(100);

// Avoid: grows multiple times
let mut items = Vec::new();
let mut map = HashMap::new();
```

## Optimized Serialization

### Use Protobuf for Critical Paths

Protobuf provides faster serialization than JSON with pre-compiled schemas.

```rust
use zhar_core::serialization::{OptimizedSerializer, SerializationFormat};

let serializer = OptimizedSerializer::new(SerializationFormat::Protobuf);
let bytes = serializer.serialize(&data)?;
let deserialized: MyType = serializer.deserialize(&bytes)?;
```

### Use Avro for Schema Evolution

Avro provides fast serialization with schema evolution support.

```rust
use zhar_core::serialization::{OptimizedSerializer, SerializationFormat};

let mut serializer = OptimizedSerializer::new(SerializationFormat::Avro);
serializer.set_avro_schema(schema);
let bytes = serializer.serialize(&data)?;
```

### Fast JSON Serialization

Use pre-allocated buffers for JSON serialization.

```rust
use zhar_core::serialization::fast_json_serialize;

let json = fast_json_serialize(&data)?;
```

## Best Practices

### 1. Profile First

Always profile before optimizing. Use `cargo flamegraph` and `perf` to identify hot paths.

### 2. Measure Impact

Use benchmarks to measure the impact of optimizations.

```bash
cargo bench --bench memory_bench
```

### 3. Use Small Collections for Hot Paths

For frequently called functions with small collections, use `SmallVec` or `ArrayVec`.

### 4. Avoid String Cloning

Use `Arc<str>` or `Cow<str>` instead of cloning strings.

### 5. Pre-allocate When Possible

Always use `with_capacity` when you know the approximate size.

### 6. Use Zero-Copy Types

Prefer `Bytes`, `Arc<str>`, and `Cow` for zero-copy operations.

### 7. Use Optimized Serialization

Use Protobuf or Avro instead of JSON in critical paths.

### 8. Reuse Buffers

Use builders that can reuse buffers to avoid allocations.

```rust
let mut builder = StringBuilder::with_capacity(100);
// ... use builder multiple times
let result1 = builder.build_and_clear();
// ... reuse builder
let result2 = builder.build_and_clear();
```

## Examples

### Optimized String Concatenation

```rust
use zhar_core::optimized_types::StringBuilder;

// Before: multiple allocations
let mut result = String::new();
result.push_str("Hello");
result.push_str(" ");
result.push_str("World");

// After: single allocation
let mut builder = StringBuilder::with_capacity(11);
builder.push_str("Hello");
builder.push_str(" ");
builder.push_str("World");
let result = builder.build();
```

### Optimized Collection Building

```rust
use zhar_core::optimized_types::SmallVec8;

// Before: heap allocation
let mut items = Vec::new();
items.push(1);
items.push(2);

// After: stack allocation for small sizes
let mut items = SmallVec8::new();
items.push(1);
items.push(2);
```

### Optimized String Sharing

```rust
use zhar_core::optimized_types::StringInterner;

// Before: multiple allocations
let s1 = "test".to_string();
let s2 = "test".to_string();

// After: shared allocation
let mut interner = StringInterner::new();
let s1 = interner.intern("test");
let s2 = interner.intern("test");
// s1 and s2 share the same memory
```

## Further Reading

- [SmallVec Documentation](https://docs.rs/smallvec/)
- [ArrayVec Documentation](https://docs.rs/arrayvec/)
- [Bytes Documentation](https://docs.rs/bytes/)
- [Cow Documentation](https://doc.rust-lang.org/std/borrow/enum.Cow.html)
- [Protobuf Guide](https://developers.google.com/protocol-buffers)
- [Avro Guide](https://avro.apache.org/docs/current/)

