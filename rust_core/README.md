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

## License

See main project LICENSE file.

