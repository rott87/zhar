# Compiler/Linker Optimizations Guide

This guide explains compiler and linker optimizations for the ЖАР Rust Core.

## Table of Contents

1. [Release Profile Optimizations](#release-profile-optimizations)
2. [I/O Heavy Binaries](#io-heavy-binaries)
3. [Alternative Allocators](#alternative-allocators)
4. [Concurrency Testing with Loom](#concurrency-testing-with-loom)
5. [Parking Lot for Faster Locks](#parking-lot-for-faster-locks)
6. [Best Practices](#best-practices)

## Release Profile Optimizations

The release profile is optimized for maximum performance:

```toml
[profile.release]
opt-level = 3              # Maximum optimization
lto = "thin"               # Thin LTO for faster compilation with good optimization
codegen-units = 1          # Single codegen unit for maximum optimization
panic = "abort"            # Smaller binary size
strip = true               # Strip symbols for smaller binary
```

### Building with Optimizations

```bash
# Standard release build
cargo build --release

# With native CPU optimizations (best performance on build machine)
RUSTFLAGS="-C target-cpu=native" cargo build --release

# For distribution (generic CPU)
RUSTFLAGS="-C target-cpu=generic" cargo build --release
```

## I/O Heavy Binaries

For I/O-heavy binaries where size matters more than raw performance:

```toml
[profile.release-io]
inherits = "release"
opt-level = "z"           # Optimize for size
lto = "thin"
codegen-units = 1
panic = "abort"
strip = true
```

### Building I/O Optimized Binaries

```bash
# Build with I/O optimizations
cargo build --profile release-io
```

## Alternative Allocators

Alternative allocators can provide better performance in certain scenarios.

### mimalloc

Microsoft's mimalloc is fast and efficient:

```bash
# Build with mimalloc
cargo build --release --features mimalloc
```

### jemalloc

jemalloc provides good performance and memory management:

```bash
# Build with jemalloc
cargo build --release --features jemalloc
```

### Choosing an Allocator

1. **Default (system allocator)**: Good for most cases
2. **mimalloc**: Fast, good for high-throughput scenarios
3. **jemalloc**: Good memory management, useful for long-running processes

Benchmark your specific workload to determine which allocator works best.

## Concurrency Testing with Loom

Loom provides deterministic testing for race conditions by exhaustively exploring all possible thread interleavings.

### Enabling Loom

```bash
# Run tests with loom
cargo test --features loom-test
```

### Writing Loom Tests

```rust
use zhar_core::concurrency_test;

#[test]
fn test_concurrent_access() {
    concurrency_test::test_concurrent_access();
}
```

### Loom Model

Loom's `model` function exhaustively explores all possible thread interleavings:

```rust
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
```

## Parking Lot for Faster Locks

Parking Lot provides faster locks than std::sync::Mutex/RwLock, especially under contention.

### Usage

```rust
use parking_lot::{Mutex, RwLock};

// Faster than std::sync::Mutex
let data = Mutex::new(0);
let mut guard = data.lock();
*guard += 1;

// Faster than std::sync::RwLock
let data = RwLock::new(0);
let read_guard = data.read();
let write_guard = data.write();
```

### When to Use Parking Lot

- **High contention**: Parking Lot is faster under contention
- **Frequent lock/unlock**: Lower overhead per operation
- **Read-heavy workloads**: Better RwLock performance

### When to Use std::sync

- **Low contention**: std::sync may be sufficient
- **Compatibility**: std::sync is standard library
- **Simple cases**: std::sync is simpler

## Best Practices

### 1. Use Release Profile for Production

Always use `--release` for production builds:

```bash
cargo build --release
```

### 2. Use Native CPU for Best Performance

Use `target-cpu=native` for best performance on the build machine:

```bash
RUSTFLAGS="-C target-cpu=native" cargo build --release
```

### 3. Use Generic CPU for Distribution

Use `target-cpu=generic` for distribution:

```bash
RUSTFLAGS="-C target-cpu=generic" cargo build --release
```

### 4. Test with Loom

Use loom for testing concurrent code:

```bash
cargo test --features loom-test
```

### 5. Benchmark Allocators

Benchmark different allocators for your workload:

```bash
# System allocator
cargo bench

# mimalloc
cargo bench --features mimalloc

# jemalloc
cargo bench --features jemalloc
```

### 6. Use Parking Lot for High Contention

Use parking_lot for high-contention scenarios:

```rust
use parking_lot::Mutex;

let data = Mutex::new(shared_data);
```

### 7. Use I/O Profile for Size-Sensitive Binaries

Use `release-io` profile for I/O-heavy binaries:

```bash
cargo build --profile release-io
```

## Compiler Flags

### Optimization Levels

- `opt-level = 0`: No optimization (debug)
- `opt-level = 1`: Basic optimization
- `opt-level = 2`: Good optimization (default for release)
- `opt-level = 3`: Maximum optimization
- `opt-level = "s"`: Optimize for size
- `opt-level = "z"`: Optimize for size aggressively

### LTO (Link-Time Optimization)

- `lto = false`: No LTO (faster compilation)
- `lto = "thin"`: Thin LTO (good balance)
- `lto = true`: Full LTO (best optimization, slower compilation)

### Codegen Units

- `codegen-units = 256`: Many units (faster compilation, less optimization)
- `codegen-units = 1`: Single unit (slower compilation, best optimization)

## Examples

### Building for Maximum Performance

```bash
RUSTFLAGS="-C target-cpu=native" cargo build --release
```

### Building for Distribution

```bash
RUSTFLAGS="-C target-cpu=generic" cargo build --release
```

### Building with Alternative Allocator

```bash
cargo build --release --features mimalloc
```

### Testing with Loom

```bash
cargo test --features loom-test
```

### Building I/O Optimized Binary

```bash
cargo build --profile release-io
```

## Further Reading

- [Rust Performance Book](https://nnethercote.github.io/perf-book/)
- [Cargo Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)
- [Loom Documentation](https://github.com/tokio-rs/loom)
- [Parking Lot Documentation](https://docs.rs/parking_lot/)
- [mimalloc](https://github.com/microsoft/mimalloc)
- [jemalloc](http://jemalloc.net/)

