# Rust Bridge

Интеграция с Rust библиотеки за производителност.

## Зареждане

```zhar
импортирай rust от мостове

нека lib = rust.зареди("./target/release/libextension.so")
```

## Викане на функции

```zhar
нека резултат = lib.fibonacci(40)
нека hash = lib.sha256("текст")
```

## Създаване на Rust extension

```rust
use pyo3::prelude::*;

#[pyfunction]
fn fibonacci(n: u64) -> u64 {
    match n {
        0 => 0,
        1 => 1,
        _ => {
            let mut a = 0;
            let mut b = 1;
            for _ in 2..=n {
                let c = a + b;
                a = b;
                b = c;
            }
            b
        }
    }
}

#[pymodule]
fn extension(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(fibonacci, m)?)?;
    Ok(())
}
```

## Компилация

```bash
maturin develop --release
```

