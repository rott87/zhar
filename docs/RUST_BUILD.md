# Rust Core Build Guide

Пълно ръководство за изграждане и инсталиране на Rust core за ЖАР.

## Prerequisites

- **Rust**: Инсталирайте от [rustup.rs](https://rustup.rs/) (версия 1.70+)
- **Python**: 3.10+ (за PyO3 bindings)
- **maturin**: Python пакет за изграждане на Rust разширения

## Quick Start

### Install maturin

```bash
pip install maturin
```

Или инсталирайте с `rust` extra:

```bash
pip install -e .[rust]
```

### Build Rust Core

#### Development Mode (Препоръчително за разработка)

```bash
cd rust_core
maturin develop --release --features python-bindings
```

Това изгражда Rust разширението и го инсталира в Python средата в development режим.

#### Production Build (Wheel)

```bash
cd rust_core
maturin build --release --features python-bindings
pip install target/wheels/zhar_core-*.whl
```

#### С всички features

```bash
cd rust_core
maturin build --release --features python-bindings,prometheus,otlp
pip install target/wheels/zhar_core-*.whl
```

## Cargo Профили и Оптимизации

Rust core използва оптимизирани cargo профили за production builds:

### Release Profile

```toml
[profile.release]
opt-level = 3              # Максимални оптимизации
lto = "thin"               # Thin LTO за по-бързо компилиране с подобрена производителност
codegen-units = 1          # Един codegen unit за максимална оптимизация
panic = "abort"            # По-малък binary размер (вместо unwinding)
strip = true               # Strip symbols за по-малък binary
debug = 1                  # Minimal debug info за production debugging
```

**Важни детайли:**

- **`panic = "abort"`** — По-малък binary размер, но няма stack unwinding. Използва се за production builds за по-малък binary размер и по-бързо изпълнение.
- **`lto = "thin"`** — Thin LTO балансира компилационно време и производителност. По-бързо от "full" LTO, но все още предоставя значителни оптимизации.
- **`codegen-units = 1`** — Един codegen unit позволява на компилатора да оптимизира целия crate като едно цяло.

### Target CPU Optimization

```bash
# Native CPU optimization (за build машина)
RUSTFLAGS="-C target-cpu=native" maturin build --release

# Или в Cargo.toml
[profile.release]
# target-cpu = "native"  # За build машина
# За distribution, използвайте "generic" или специфичен target
```

## C-ABI/ctypes Слой

Rust core предоставя **mini ABI слой** чрез C-ABI/ctypes за директна интеграция с Python без PyO3 overhead.

### Генериране на C ABI Header

```bash
# Генериране на C ABI header с cbindgen
cd rust_core
cbindgen --config cbindgen.toml --crate zhar_core --output include/zhar_core_abi.h
```

### Използване от Python (ctypes)

```python
import ctypes
import os

# Зареждане на Rust core library
lib_path = os.path.join(os.path.dirname(__file__), 'target', 'release', 'libzhar_core.so')
lib = ctypes.CDLL(lib_path)

# C ABI функции
lib.zhar_core_init.argtypes = []
lib.zhar_core_init.restype = ctypes.c_int

lib.zhar_core_execute.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
lib.zhar_core_execute.restype = ctypes.c_int

# Използване
result = lib.zhar_core_init()
if result == 0:
    print("✅ Rust core initialized via C-ABI")
```

## Criterion Benchmarks

### Настройка

Criterion benches се намират в `rust_core/benches/`:

```toml
# Cargo.toml
[[bench]]
name = "hot_paths_bench"
harness = false
```

### Изпълнение на бенчове

```bash
# Изпълнение на всички бенчове
cd rust_core
cargo bench

# Изпълнение на конкретен бенч
cargo bench --bench hot_paths_bench

# С конкретни features
cargo bench --features python-bindings,prometheus
```

### Интеграция с Python Runner

Criterion бенчове могат да се изпълняват от Python runner:

```python
# scripts/run_rust_benchmarks.py
import subprocess
import json
import os

def run_criterion_benchmarks():
    """Изпълнява Criterion бенчове и връща резултати"""
    os.chdir('rust_core')
    
    # Изпълнява бенчове с JSON output
    result = subprocess.run(
        ['cargo', 'bench', '--', '--output-format', 'json'],
        capture_output=True,
        text=True
    )
    
    # Парсва JSON output
    if result.returncode == 0:
        # Criterion генерира JSON в target/criterion/
        return parse_criterion_results()
    else:
        return None

def parse_criterion_results():
    """Парсва Criterion JSON резултати"""
    import glob
    json_files = glob.glob('target/criterion/**/new/estimates.json')
    results = {}
    
    for json_file in json_files:
        with open(json_file) as f:
            data = json.load(f)
            benchmark_name = extract_benchmark_name(json_file)
            results[benchmark_name] = {
                'mean': data['mean']['point_estimate'],
                'std_dev': data['mean']['standard_deviation'],
            }
    
    return results
```

### Пример Criterion Bench

```rust
// rust_core/benches/hot_paths_bench.rs
use criterion::{black_box, criterion_group, criterion_main, Criterion};
use zhar_core::vm::execute_bytecode;

fn bench_hot_path(c: &mut Criterion) {
    let bytecode = generate_test_bytecode();
    
    c.bench_function("hot_path_execution", |b| {
        b.iter(|| {
            execute_bytecode(black_box(&bytecode))
        })
    });
}

criterion_group!(benches, bench_hot_path);
criterion_main!(benches);
```

## Maturin Configuration

Rust core build се конфигурира в `rust_core/pyproject.toml`:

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

### Maturin Build Path (Секция B)

Maturin предоставя официален build path за Rust core:

1. **Development Mode** — Hot reload за разработка
   ```bash
   maturin develop --release --features python-bindings
   ```

2. **Production Build** — Wheel за distribution
   ```bash
   maturin build --release --features python-bindings
   pip install target/wheels/zhar_core-*.whl
   ```

3. **C-ABI Integration** — Mini ABI слой за ctypes
   ```bash
   # Генериране на C ABI header
   cbindgen --config cbindgen.toml --crate zhar_core --output include/zhar_core_abi.h
   
   # Build с C ABI support
   cargo build --release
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

