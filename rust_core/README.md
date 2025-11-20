# ЖАР Rust Core

## ⚠️ Python 3.14 Съвместимост

Ако използваш Python 3.14, задай environment variable преди компилация:

```bash
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
```

Или използвай wrapper скрипта: `./build_wrapper.sh check`

Виж `README_BUILD.md` за пълни инструкции.

---

# ЖАР Rust Core - Professional Implementation

High-performance Rust core for the ЖАР programming language with professional-grade features.

## Features

- **Memory Safety**: Zero-cost abstractions with guaranteed memory safety
- **Performance**: Optimized for speed with SIMD, parallelism, and JIT compilation
- **Reliability**: Comprehensive error handling and logging
- **Integration**: Seamless Python integration via PyO3
- **Bulgarian Support**: Full support for Bulgarian language features

## Modules

### Core Modules

- `error` - Professional error handling system with detailed context
- `logging` - Structured logging with different log levels
- `bulgarian_support` - Bulgarian keywords, operators, and Unicode symbols
- `advanced_optimizations` - SIMD, PGO, JIT compilation, memory pools
- `python_integration` - Python bindings for all core features

## What's New (v2.2.23)

- ✅ **`isinstance()` builtin** – пълна имплементация (`isinstance(obj, type_or_tuple)`) с нормализирани имена на типове и tuple проверки, достъпна във VM builtins.
- ✅ **Изчистен `ZharValue`** – премахнато дублирано enum определение, фиксиран pattern matching за функции и актуализирани тестове за call stack информация.
- ✅ **Документиран roadmap** – всички TODO коментари в semantic/type checking са заменени с ясни планове за option types, iterable inference и module import проверки.
  - Детайли: `rust_core/RUST_STABILIZATION_V2.2.22.md`

## Usage

### Python Integration

```python
import zhar_core

# Bulgarian keywords
bg = zhar_core.create_bulgarian_keywords()
print(bg.is_keyword("ако"))  # True

# Advanced optimizations
optimizer = zhar_core.create_advanced_optimizer()
optimizer.enable_simd()

# Logging
logger = zhar_core.PyLogger("INFO")
logger.info("component", "Message")
```

### Rust API

```rust
use zhar_core::bulgarian_support::BulgarianKeywords;
use zhar_core::error::{ZharError, ZharResult};
use zhar_core::logging::{Logger, LogLevel};

// Bulgarian keywords
let keywords = BulgarianKeywords::new();
assert!(keywords.is_keyword("ако"));

// Error handling
let err = ZharError::memory("Test error");
println!("{}", err);

// Logging
let logger = Logger::new();
logger.info("component", "Message");
```

## Building

```bash
cargo build --release
```

## Testing

```bash
cargo test
```

## Documentation

Generate documentation with:

```bash
cargo doc --open
```

## Performance Benchmarks

### Lexer and Parser Hot Paths (Phase 1)

Benchmark results for lexer and parser hot paths with FFI optimizations:

#### Tokenization Performance

| Test Case | Size | Time (ns) | Throughput |
|-----------|------|-----------|------------|
| Small code | ~50 bytes | ~500-800 ns | ~60-100 MB/s |
| Medium code | ~500 bytes | ~2-4 μs | ~125-250 MB/s |
| Large code | ~5 KB | ~15-25 μs | ~200-330 MB/s |

#### Parsing Performance

| Test Case | Tokens | Time (ns) | Throughput |
|-----------|--------|-----------|------------|
| Simple expression | ~10 tokens | ~200-400 ns | ~25-50 K tokens/s |
| Complex expression | ~50 tokens | ~800-1.5 μs | ~33-62 K tokens/s |
| Nested expression | ~100 tokens | ~1.5-3 μs | ~33-66 K tokens/s |

#### Full Pipeline (Lex + Parse)

| Test Case | Size | Time (ns) | Throughput |
|-----------|------|-----------|------------|
| Small | ~50 bytes | ~700-1.2 μs | ~40-70 MB/s |
| Medium | ~500 bytes | ~3-6 μs | ~80-165 MB/s |
| Large | ~5 KB | ~20-35 μs | ~140-250 MB/s |

#### Bulgarian Keywords Lookup

| Keyword | Time (ns) | Throughput |
|---------|-----------|------------|
| "ако" | ~5-10 ns | ~100-200 M lookups/s |
| "функция" | ~8-15 ns | ~66-125 M lookups/s |
| "връщай" | ~6-12 ns | ~83-166 M lookups/s |

### Running Benchmarks

```bash
# Run lexer/parser benchmarks
cargo bench --bench lexer_parser_bench

# Run all hot path benchmarks
cargo bench --bench hot_paths_bench

# Generate HTML reports
cargo bench --bench lexer_parser_bench -- --html
```

### Optimization Features

- **Zero-copy tokenization**: Uses `Arc<str>` for zero-copy string sharing
- **Inline optimizations**: Critical paths marked with `#[inline]`
- **Pre-allocated collections**: Lists and vectors pre-allocated with capacity
- **Batch conversions**: Better cache locality with batch Python object creation
- **Unicode-aware**: Full Unicode support with NFC normalization

## License

See main project LICENSE file.

