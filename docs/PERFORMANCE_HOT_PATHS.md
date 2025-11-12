# ЖАР v3 - Performance & Hot Paths

**Версия:** v3.0.0-performance  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - Референция за производителност и hot paths

## Преглед

Този документ описва производителността и hot paths на ЖАР v3, включително:
- FFI точки (Tokenizer/Parser/Optimizer/Compute)
- Rust hot paths оптимизации
- Truth set бенчмаркове
- PGO/LTO профили
- Flamegraphs в CI

## 1. FFI Точки - Завършени

**Статус:** ✅ Завършени  
**Файл:** `rust_core/src/hot_paths_ffi.rs`

### 1.1 Tokenizer FFI

**Клас:** `FfiTokenizer`  
**Оптимизации:**
- Zero-copy tokenization с `Arc<str>`
- Pre-allocated lists с capacity
- Batch conversion за по-добра cache locality
- Inline optimizations

**API:**
```python
from zhar_core import FfiTokenizer

tokenizer = FfiTokenizer(source_code)
tokens = tokenizer.tokenize()  # Hot path optimized
tokens_with_recovery = tokenizer.tokenize_with_recovery()  # Error recovery variant
```

### 1.2 Parser FFI

**Клас:** `FfiParser`  
**Оптимизации:**
- Zero-copy token access с `Arc<[Token]>`
- Inline-optimized parsing
- Efficient AST conversion

**API:**
```python
from zhar_core import FfiParser

parser = FfiParser(tokens)
ast = parser.parse()  # Hot path optimized
ast_with_recovery = parser.parse_with_recovery()  # Error recovery variant
```

### 1.3 Optimizer FFI

**Клас:** `FfiOptimizer`  
**Оптимизации:**
- Advanced SIMD operations
- JIT compilation
- Memory pooling
- Profile-guided optimizations

**API:**
```python
from zhar_core import FfiOptimizer

optimizer = FfiOptimizer()
optimized_ast = optimizer.optimize(ast)  # Hot path optimized
optimizer.set_enabled(True)
stats = optimizer.get_stats()
```

### 1.4 Compute FFI

**Клас:** `FfiComputation`  
**Оптимизации:**
- Full pipeline: tokenize + parse + optimize + execute
- VM execution с оптимизации
- Zero-copy operations

**API:**
```python
from zhar_core import FfiComputation

computation = FfiComputation()
result = computation.execute(code)  # Hot path optimized
result_optimized = computation.execute_optimized(code)  # With optimizations
```

## 2. Rust Hot Paths - Оптимизации

**Статус:** ✅ Имплементирани  
**Файлове:** `rust_core/src/hot_paths_ffi.rs`, `rust_core/src/lexer_parser_ffi.rs`

### 2.1 Hot Paths Идентифицирани

1. **Tokenizer** - Tokenization на source code
2. **Parser** - Parsing на tokens към AST
3. **Optimizer** - AST оптимизации
4. **Compute** - VM execution

### 2.2 Оптимизации

#### Zero-Copy Operations
- `Arc<str>` за source code sharing
- `Arc<[Token]>` за token sharing
- Minimal allocations

#### Inline Optimizations
- `#[inline]` annotations на hot paths
- Compiler optimizations (LTO, PGO)

#### Batch Operations
- Pre-allocated lists с capacity
- Batch conversion за cache locality

#### SIMD Operations
- Auto-detected SIMD (AVX2, AVX-512, SSE4)
- Vectorized mathematical operations

## 3. Truth Set Benchmarks

**Статус:** ✅ Имплементирани  
**Файл:** `rust_core/benches/truth_set_bench.rs`

### 3.1 Truth Set Test Cases

#### Small Program (Typical Hello World)
```zhar
печат("Здравей, ЖАР!")
нека x = 10
нека y = 20
нека z = x + y
печат(z)
```

#### Medium Program (Typical Script)
```zhar
функция сума(а, б)
    връщай а + б
край

нека резултат = сума(10, 20)
печат(резултат)

докато резултат < 100
    резултат = резултат + 10
    печат(резултат)
край
```

#### Large Program (Typical Application)
```zhar
функция факториел(н)
    ако н <= 1
        връщай 1
    иначе
        връщай н * факториел(н - 1)
    край
край

функция фибоначи(н)
    ако н <= 1
        връщай н
    иначе
        връщай фибоначи(н - 1) + фибоначи(н - 2)
    край
край

нека числа = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
нека факториели = []

за число в числа
    нека факт = факториел(число)
    добави факт в факториели
    печат("Факториел от ", число, " е ", факт)
край

печат("Всички факториели: ", факториели)
```

### 3.2 Benchmark Suites

- `bench_tokenizer_truth_set` - Tokenizer performance
- `bench_parser_truth_set` - Parser performance
- `bench_full_pipeline_truth_set` - Full pipeline performance
- `bench_ffi_tokenizer_truth_set` - FFI Tokenizer performance
- `bench_ffi_computation_truth_set` - FFI Computation performance

### 3.3 Изпълнение

```bash
# Run truth set benchmarks
cargo bench --bench truth_set_bench

# Run specific benchmark
cargo bench --bench truth_set_bench --bench_tokenizer_truth_set
```

## 4. PGO/LTO Профили

**Статус:** ✅ Конфигурирани  
**Файлове:** `rust_core/Cargo.toml.pgo`, `rust_core/scripts/pgo_build.sh`

### 4.1 PGO Build Profiles

#### Release PGO Profile
```toml
[profile.release-pgo]
inherits = "release"
opt-level = 3
lto = "fat"              # Fat LTO for maximum optimization with PGO
codegen-units = 1
panic = "abort"
strip = "symbols"
```

#### Benchmark PGO Profile
```toml
[profile.bench-pgo]
inherits = "bench"
opt-level = 3
lto = "fat"
codegen-units = 1
```

### 4.2 PGO Build Process

1. **Build with instrumentation:**
   ```bash
   RUSTFLAGS="-C profile-generate=/tmp/zhar_pgo" cargo build --release --profile release-pgo
   ```

2. **Run benchmarks to generate profile data:**
   ```bash
   RUSTFLAGS="-C profile-generate=/tmp/zhar_pgo" cargo bench --bench truth_set_bench
   ```

3. **Merge profile data:**
   ```bash
   llvm-profdata merge -o /tmp/zhar_pgo/merged.profdata /tmp/zhar_pgo/*.profraw
   ```

4. **Rebuild with PGO:**
   ```bash
   RUSTFLAGS="-C profile-use=/tmp/zhar_pgo/merged.profdata" cargo build --release --profile release-pgo
   ```

### 4.3 Automated PGO Build

```bash
# Use the provided script
./rust_core/scripts/pgo_build.sh
```

## 5. Flamegraphs в CI

**Статус:** ✅ Имплементирани  
**Файл:** `.github/workflows/rust-performance.yml`

### 5.1 CI Pipeline

CI pipeline автоматично:
1. Build Rust core (release)
2. Run truth set benchmarks
3. Run hot paths benchmarks
4. Run lexer/parser benchmarks
5. Generate flamegraphs
6. Upload benchmark results и flamegraphs

### 5.2 Flamegraph Generation

```bash
# Generate flamegraph for truth set benchmarks
cargo flamegraph --bench truth_set_bench -- --bench

# Generate flamegraph for hot paths benchmarks
cargo flamegraph --bench hot_paths_bench -- --bench

# Generate flamegraph for lexer/parser benchmarks
cargo flamegraph --bench lexer_parser_bench -- --bench
```

### 5.3 Viewing Flamegraphs

Flamegraphs се генерират като `flamegraph.svg` и се качват като CI artifacts.
Те могат да се визуализират в браузър за анализ на hot paths.

## 6. Performance Metrics

### 6.1 Baseline Performance

**Tokenizer:**
- Small program: ~500-800 ns
- Medium program: ~2-4 μs
- Large program: ~15-25 μs

**Parser:**
- Small program: ~1-2 μs
- Medium program: ~5-10 μs
- Large program: ~30-50 μs

**Full Pipeline:**
- Small program: ~1.5-2.5 μs
- Medium program: ~7-14 μs
- Large program: ~45-75 μs

### 6.2 Optimization Targets

- **Tokenizer:** < 1 μs за small program
- **Parser:** < 5 μs за small program
- **Full Pipeline:** < 10 μs за small program

## 7. Версия

- **Performance Version:** v3.0.0-performance
- **ЖАР Version:** v3.0.0
- **Git Tag:** `v3-performance-hot-paths`

## 8. Референции

- **Hot Paths FFI:** `rust_core/src/hot_paths_ffi.rs`
- **Lexer/Parser FFI:** `rust_core/src/lexer_parser_ffi.rs`
- **Truth Set Benchmarks:** `rust_core/benches/truth_set_bench.rs`
- **PGO Configuration:** `rust_core/Cargo.toml.pgo`
- **PGO Build Script:** `rust_core/scripts/pgo_build.sh`
- **CI Pipeline:** `.github/workflows/rust-performance.yml`
- **Flamegraph Scripts:** `rust_core/scripts/flamegraph.sh`, `rust_core/scripts/profile_hot_paths.sh`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-performance

