# Native Backends Guide: Rust/Go/C++ Integration

Пълно ръководство за използване на native backends (Rust/Go/C++) в ЖАР.

## Преглед

ЖАР поддържа три native backends за високопроизводителни операции:

- **Rust Core** — High-performance core с PyO3/C-ABI, tracing/OTel
- **C++ Backend** — VM интеграции, SIMD оптимизации
- **Go Backend** — Паралелни числови/масивни изчисления

## Rust Core (PyO3 + Maturin)

### Build Path (Maturin)

Rust core се изгражда с **maturin** за Python разширения без GIL в горещи секции.

#### Development Build

```bash
# Инсталиране на maturin
pip install maturin
# или
pip install -e .[rust]

# Development build (hot reload)
cd rust_core
maturin develop --release --features python-bindings
```

#### Production Build

```bash
# Build wheel
cd rust_core
maturin build --release --features python-bindings

# Install wheel
pip install target/wheels/zhar_core-*.whl
```

#### Build с всички features

```bash
maturin build --release --features python-bindings,prometheus,otlp
```

### Cargo Профили и Оптимизации

Rust core използва оптимизирани cargo профили за production:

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

- **`panic = "abort"`** — По-малък binary размер, но няма stack unwinding. Използва се за production builds.
- **`lto = "thin"`** — Thin LTO балансира компилационно време и производителност. По-бързо от "full" LTO, но все още предоставя значителни оптимизации.
- **`codegen-units = 1`** — Един codegen unit позволява на компилатора да оптимизира целия crate като едно цяло.

### C-ABI/ctypes Слой

Rust core предоставя **mini ABI слой** чрез C-ABI/ctypes за директна интеграция с Python без PyO3 overhead.

#### Генериране на C ABI Header

```bash
# Генериране на C ABI header с cbindgen
cd rust_core
cbindgen --config cbindgen.toml --crate zhar_core --output include/zhar_core_abi.h
```

#### Използване от Python (ctypes)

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

#### C ABI функции (пример)

```rust
// rust_core/src/lib.rs
#[no_mangle]
pub extern "C" fn zhar_core_init() -> i32 {
    // Initialization logic
    0
}

#[no_mangle]
pub extern "C" fn zhar_core_execute(
    operation: *const c_char,
    data: *const c_char,
) -> i32 {
    // Execution logic
    0
}
```

### Интеграция с Python Runner

Rust core се интегрира автоматично с Python runner:

```python
# core/rust_integration.py
try:
    import zhar_core
    RUST_AVAILABLE = True
except ImportError:
    RUST_AVAILABLE = False
    # Fallback to Python implementation

def execute_with_rust(operation, data):
    if RUST_AVAILABLE:
        return zhar_core.execute(operation, data)
    else:
        # Python fallback
        return python_fallback(operation, data)
```

## C++ Backend

### Интеграция чрез C ABI

C++ backend се интегрира чрез C ABI генериран от cbindgen:

```cpp
// core/native/cpp/zhar_cpp.h
#include "zhar_core_abi.h"  // Генериран от cbindgen

extern "C" {
    int zhar_cpp_init(const char* config);
    int zhar_cpp_execute(const char* operation, const char* data, char* result, size_t result_size);
}
```

### Използване от Python

```python
# core/native/cpp/cpp_bridge.py
import ctypes

cpp_lib = ctypes.CDLL('libzhar_cpp.so')
cpp_lib.zhar_cpp_init.argtypes = [ctypes.c_char_p]
cpp_lib.zhar_cpp_init.restype = ctypes.c_int

result = cpp_lib.zhar_cpp_init(None)
```

## Go Backend

### Интеграция чрез cgo

Go backend се интегрира чрез cgo към C ABI:

```go
// core/native/go/zhar_go.go
package main

/*
#cgo CFLAGS: -I../../rust_core/include
#cgo LDFLAGS: -L../../rust_core/target/release -lzhar_core
#include "zhar_core_abi.h"
*/
import "C"

func ZharGoInit(address string) int {
    cAddress := C.CString(address)
    defer C.free(unsafe.Pointer(cAddress))
    return int(C.zhar_go_init(cAddress))
}
```

### Използване от Python

```python
# core/native/go/go_bridge.py
import ctypes

go_lib = ctypes.CDLL('libzhar_go.so')
go_lib.zhar_go_init.argtypes = [ctypes.c_char_p]
go_lib.zhar_go_init.restype = ctypes.c_int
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
        # Парсване и връщане на резултати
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

## Performance Оптимизации

### Release Profile

```toml
[profile.release]
opt-level = 3
lto = "thin"
codegen-units = 1
panic = "abort"
strip = true
```

### Target CPU Optimization

```bash
# Native CPU optimization
RUSTFLAGS="-C target-cpu=native" cargo build --release

# Или в Cargo.toml
[profile.release]
target-cpu = "native"  # За build машина
```

### Alternative Allocators

```bash
# С mimalloc
cargo build --release --features mimalloc

# С jemalloc
cargo build --release --features jemalloc
```

## Troubleshooting

### Build Fails

- Проверете Rust версия: `rustc --version` (трябва да е 1.70+)
- Проверете maturin: `maturin --version`
- Проверете Python версия: `python --version` (трябва да е 3.10+)

### Import Errors

- Проверете инсталация: `pip list | grep zhar-core`
- Проверете Python версия съвместимост
- Проверете extension module: `python -c "import zhar_core; print(zhar_core.__file__)"`

### C-ABI Issues

- Проверете cbindgen конфигурация: `rust_core/cbindgen.toml`
- Регенерирайте C ABI header: `cbindgen --config cbindgen.toml --crate zhar_core --output include/zhar_core_abi.h`
- Проверете linking: `ldd libzhar_core.so`

## Повече информация

- [Rust Build Guide](RUST_BUILD.md)
- [Interop Guide](../rust_core/docs/INTEROP_GUIDE.md)
- [Performance Guide](PERFORMANCE.md)
- [Maturin Documentation](https://maturin.rs/)

