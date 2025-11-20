# Rust Core - Оптимизации за скорост

## Build оптимизации

### 1. Паралелна компилация
Cargo автоматично използва всички налични CPU ядра. За принудително задаване:
```bash
export CARGO_BUILD_JOBS=8  # или броя на ядрата
```

### 2. Инкрементални builds
Включени са в `Cargo.toml`:
- `incremental = true` в dev и test профилите
- `CARGO_INCREMENTAL=1` environment variable

### 3. Codegen units
- Dev: `codegen-units = 16` (паралелна компилация)
- Release: `codegen-units = 1` (максимални оптимизации)

### 4. Split debuginfo
- `split-debuginfo = "packed"` - по-компактно и по-бързо

## Runtime оптимизации

### 1. VM конфигурация

**Safe режим (по подразбиране):**
```rust
let config = VMConfig::safe();
```

**Performance режим:**
```rust
let config = VMConfig::performance();
// Включва:
// - JIT компилация
// - Всички оптимизации
// - По-агресивен GC
```

**System режим:**
```rust
let config = VMConfig::system();
// Максимална производителност
```

### 2. Оптимизации в VM

- **Peephole оптимизации**: Автоматично прилагане на pattern matching
- **Constant folding**: Сгъване на константни изрази по време на компилация
- **Dead code elimination**: Премахване на недостижим код
- **JIT компилация**: При performance режим

### 3. Memory оптимизации

- **Bumpalo allocator**: За краткотрайни обекти
- **SmallVec**: За малки вектори (stack allocation)
- **AHash**: Бърз hash map
- **DashMap**: Concurrent hash map за паралелизъм

### 4. SIMD оптимизации

Активирани с feature `simd`:
```bash
cargo build --features simd
```

Използва `wide` crate за SIMD операции.

## Environment variables за оптимизация

```bash
# Python 3.14 compatibility
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

# Инкрементални builds
export CARGO_INCREMENTAL=1

# Git fetch оптимизация
export CARGO_NET_GIT_FETCH_WITH_CLI=true

# Linker оптимизация (ако е наличен lld)
export RUSTFLAGS="-C link-arg=-fuse-ld=lld"
```

## Benchmarking

За измерване на производителност:
```bash
cargo bench --features benchmarks
```

## Известни оптимизации

1. **Release build**: `cargo build --release`
   - opt-level = 3
   - LTO = fat
   - codegen-units = 1
   - strip = true

2. **Dev build**: Оптимизиран за скорост на компилация
   - opt-level = 1
   - codegen-units = 16
   - incremental = true

3. **Test build**: Баланс между скорост и debug
   - opt-level = 1
   - incremental = true

## Следващи подобрения

- [ ] PGO (Profile-Guided Optimization)
- [ ] Thin LTO за по-бърза компилация
- [ ] Модулни оптимизации
- [ ] Кеширане на компилиран код

