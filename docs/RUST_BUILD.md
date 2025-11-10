# Rust Core Build Guide

This guide explains how to build and install the Rust core for ЖАР.

## Prerequisites

- **Rust**: Install from [rustup.rs](https://rustup.rs/)
- **Python**: 3.10+ (for PyO3 bindings)
- **maturin**: Python package for building Rust extensions

## Quick Start

### Install maturin

```bash
pip install maturin
```

Or install with the `rust` extra:

```bash
pip install -e .[rust]
```

### Build Rust Core

#### Development Mode (Recommended for Development)

```bash
cd rust_core
maturin develop --release --features python-bindings
```

This builds the Rust extension and installs it in your Python environment in development mode.

#### Production Build (Wheel)

```bash
cd rust_core
maturin build --release --features python-bindings
pip install target/wheels/zhar_core-*.whl
```

#### With All Features

```bash
cd rust_core
maturin build --release --features python-bindings,prometheus,otlp
pip install target/wheels/zhar_core-*.whl
```

## Configuration

The Rust core build is configured in `rust_core/pyproject.toml`:

```toml
[build-system]
requires = ["maturin>=1.0,<2.0"]
build-backend = "maturin"

[tool.maturin]
features = ["python-bindings"]
release = true
strip = true
compatibility = "linux"
```

## Features

Available features for the Rust core:

- `python-bindings`: Python bindings via PyO3 (required)
- `prometheus`: Prometheus metrics exporter
- `otlp`: OpenTelemetry OTLP exporter
- `color-eyre`: Colorful error reports
- `kafka`: Kafka event broker support
- `nats`: NATS event broker support
- `pulsar`: Pulsar event broker support
- `rocksdb-store`: RocksDB state store
- `redis-store`: Redis state store

## Integration with Main Package

The Rust core is built separately from the main Python package. After building:

1. Build Rust core with maturin (see above)
2. Install main package: `pip install -e .`

The Rust extension (`zhar_core`) will be available as a separate Python package.

## Troubleshooting

### Build Fails

- Ensure Rust is installed: `rustc --version`
- Ensure maturin is installed: `maturin --version`
- Check Rust toolchain: `rustup show`

### Import Errors

- Ensure Rust core is installed: `pip list | grep zhar-core`
- Check Python version compatibility (3.10+)
- Verify extension module: `python -c "import zhar_core; print(zhar_core.__file__)"`

### Feature Not Available

- Check available features in `rust_core/Cargo.toml`
- Rebuild with required features: `maturin develop --release --features python-bindings,<feature>`

## CI/CD Integration

For CI/CD pipelines, add Rust build steps:

```yaml
- name: Install Rust
  uses: actions-rs/toolchain@v1
  with:
    toolchain: stable

- name: Install maturin
  run: pip install maturin

- name: Build Rust core
  run: |
    cd rust_core
    maturin build --release --features python-bindings
```

## Documentation

- [Rust Core README](../rust_core/README.md)
- [Interop Guide](INTEROP_GUIDE.md)
- [Maturin Documentation](https://maturin.rs/)

