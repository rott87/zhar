# ЖАР v3 Rust Bindings

Safe Rust wrapper над C ABI.

## Използване

```rust
use zhar_v3::{Compiler, version};

fn main() {
    println!("Zhar v3 version: {}", version());
    
    let compiler = Compiler::new().unwrap();
    let program = compiler.compile("1 + 2").unwrap();
    program.execute().unwrap();
}
```

## Build

```bash
cd bindings/rust
cargo build
```

## Зависимости

- `libzhar_core_v3.so` трябва да е в `LD_LIBRARY_PATH` или в същата директория
