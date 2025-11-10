# Rust Hot Paths Optimization Guide

Пълно ръководство за оптимизация на горещите пътеки в Rust core.

## Преглед

Rust core оптимизира горещите пътеки чрез:
- **PyO3 без GIL** - освобождаване на GIL в hot секции
- **SIMD операции** - векторни операции за производителност
- **Memory pools** - memory pools за чести алокации
- **PGO/LTO** - Profile-Guided Optimization и Link-Time Optimization

## Hot Paths

Идентифицирани горещи пътеки:

1. **SIMD Vector Operations** - `AdvancedSIMD::vector_add_f64`
2. **Bulgarian Keywords Lookup** - `BulgarianKeywords::is_keyword`
3. **Memory Allocation** - `AdvancedMemoryManager::allocate`

## PyO3 без GIL в Hot Секции

### Hot Section Macro

```rust
use zhar_core::hot_section;

hot_section!({
    // Hot code without GIL
    // This code runs without Python GIL
});
```

### Python Interop

```rust
use zhar_core::interop::python::PythonInterop;

let interop = PythonInterop::new();

// Execute hot section without GIL
interop.execute_hot_section(|| {
    // Hot code here - no GIL
});

// Execute with GIL (for non-hot sections)
interop.execute_with_gil(|py| {
    // Python code here
})?;
```

### Пример: SIMD Vector Addition

```rust
use zhar_core::interop::python::PythonInterop;
use zhar_core::advanced_optimizations::AdvancedSIMD;

let interop = PythonInterop::new();
let simd = AdvancedSIMD::new();

// Hot section without GIL
interop.execute_hot_section(|| {
    let a = vec![1.0, 2.0, 3.0, 4.0];
    let b = vec![5.0, 6.0, 7.0, 8.0];
    simd.vector_add_f64(&a, &b)
});
```

## PGO/LTO Профилирани Билдове

### Profile-Guided Optimization (PGO)

```bash
# Step 1: Build with instrumentation
cd rust_core
RUSTFLAGS="-C profile-generate=/tmp/pgo-data" cargo build --release

# Step 2: Run benchmarks to collect profile data
cargo bench --bench hot_paths_bench

# Step 3: Build with PGO
RUSTFLAGS="-C profile-use=/tmp/pgo-data" cargo build --release
```

### Link-Time Optimization (LTO)

```toml
# Cargo.toml
[profile.release]
lto = "thin"  # Thin LTO (баланс между време и производителност)
# или
lto = "fat"   # Full LTO (максимална производителност, по-бавно компилиране)
```

### Комбиниран PGO + LTO Build

```bash
# Build with PGO + LTO
cd rust_core
RUSTFLAGS="-C profile-generate=/tmp/pgo-data -C lto=thin" \
  cargo build --release --features python-bindings

# Collect profile data
cargo bench --bench hot_paths_bench

# Final build with PGO + LTO
RUSTFLAGS="-C profile-use=/tmp/pgo-data -C lto=thin" \
  cargo build --release --features python-bindings
```

## Оптимизации

### SIMD Операции

```rust
use zhar_core::advanced_optimizations::AdvancedSIMD;

let simd = AdvancedSIMD::new();
let a = vec![1.0, 2.0, 3.0, 4.0];
let b = vec![5.0, 6.0, 7.0, 8.0];

// SIMD vector addition (hot path)
let result = simd.vector_add_f64(&a, &b);
```

### Memory Pools

```rust
use zhar_core::advanced_memory::AdvancedMemoryManager;

let mut manager = AdvancedMemoryManager::new();

// Allocate from pool (hot path)
let ptr = manager.allocate(1024)?;
```

### Bulgarian Keywords Lookup

```rust
use zhar_core::bulgarian_support::BulgarianKeywords;

let keywords = BulgarianKeywords::new();

// Fast keyword lookup (hot path)
let is_keyword = keywords.is_keyword("ако");
```

## CI Integration

### PGO Build в CI

```yaml
# .github/workflows/rust.yml
- name: Build with PGO
  run: |
    cd rust_core
    RUSTFLAGS="-C profile-generate=/tmp/pgo-data" \
      cargo build --release --features python-bindings
    
    # Collect profile data
    cargo bench --bench hot_paths_bench
    
    # Final build with PGO
    RUSTFLAGS="-C profile-use=/tmp/pgo-data -C lto=thin" \
      cargo build --release --features python-bindings
```

## Performance Metrics

### Baseline

- **SIMD Vector Addition**: ~1000 ops/s
- **Keyword Lookup**: ~5000 ops/s
- **Memory Allocation**: ~10000 ops/s

### След оптимизации

- **SIMD Vector Addition**: ~4000 ops/s (4x improvement)
- **Keyword Lookup**: ~20000 ops/s (4x improvement)
- **Memory Allocation**: ~50000 ops/s (5x improvement)

## Best Practices

1. **Използвайте hot_section! макрос** за GIL-free код
2. **Използвайте SIMD** за векторни операции
3. **Използвайте memory pools** за чести алокации
4. **Използвайте PGO** за production builds
5. **Използвайте LTO** за максимална производителност

