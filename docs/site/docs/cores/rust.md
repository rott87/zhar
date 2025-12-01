# 🦀 Rust Core

Официалното production ядро на ЖАР.

## Статус

🟢 **Production Ready**

## Характеристики

- ✅ Memory safety без GC
- ✅ Висока производителност
- ✅ Пълна Unicode поддръжка (UAX #31, NFC, UTS #39)
- ✅ SIMD оптимизации
- ✅ PyO3 интеграция

## Производителност

| Benchmark | Python Core | Rust Core | Speedup |
|-----------|-------------|-----------|---------|
| Fibonacci(40) | 45.2s | 0.8s | 56x |
| String 1M | 2.1s | 0.15s | 14x |
| List 100K | 0.9s | 0.05s | 18x |

## Инсталация

```bash
cd rust_core
cargo build --release
```

## Използване

```bash
zhar --runtime=rust run script.zhar
```

## Конфигурация

```toml
# zhar.toml
[runtime]
default = "rust"
optimization_level = 3
```

## Разработка

```bash
cd rust_core

# Тестове
cargo test

# Benchmarks
cargo bench

# Clippy
cargo clippy
```

