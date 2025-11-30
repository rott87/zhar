# 🦀 Rust интеграция

Използване на Rust библиотеки за максимална производителност.

## Проблем

Искаме да:
- Викаме Rust функции от ЖАР
- Използваме Rust за CPU-intensive операции
- Споделяме данни между ЖАР и Rust

## Решение

```zhar
импортирай rust от мостове

# ============================================================
# Зареждане на Rust библиотека
# ============================================================

# Зареждане на компилирана Rust библиотека
нека lib = rust.зареди("./target/release/libzhar_extensions.so")

# Или с пълен път
# нека lib = rust.зареди("/usr/local/lib/libzhar_extensions.so")

# ============================================================
# Викане на Rust функции
# ============================================================

# Проста функция
нека резултат = lib.fibonacci(40)
печат("Фибоначи(40) =", резултат)

# Функция с низове
нека хеш = lib.sha256_hash("Здравей, ЖАР!")
печат("SHA256:", хеш)

# Функция с масиви
нека числа = [1, 2, 3, 4, 5]
нека сума = lib.sum_array(числа)
печат("Сума:", сума)

# Функция, връщаща масив
нека сортирани = lib.quick_sort([5, 2, 8, 1, 9, 3])
печат("Сортирани:", сортирани)

# ============================================================
# Rust структури
# ============================================================

# Създаване на Rust struct
нека точка = lib.Point.new(10.0, 20.0)
печат("Точка:", точка.x, точка.y)

# Методи на struct
нека разстояние = точка.distance_to(lib.Point.new(0.0, 0.0))
печат("Разстояние до (0,0):", разстояние)

# ============================================================
# Паралелни изчисления
# ============================================================

# Паралелна обработка с Rayon
нека големи_данни = диапазон(1, 1000001)  # 1 милион числа
нека резултат = lib.parallel_sum(големи_данни)
печат("Паралелна сума:", резултат)

# Паралелен map
нека квадрати = lib.parallel_map_square(диапазон(1, 10001))
печат("Първите 5 квадрата:", квадрати[:5])

# ============================================================
# Async Rust
# ============================================================

# Async HTTP с Tokio
нека отговор = lib.async_http_get("https://api.example.com/data")
печат("HTTP отговор:", отговор)

# ============================================================
# SIMD операции
# ============================================================

нека вектор_а = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
нека вектор_б = [8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0]

нека simd_сума = lib.simd_vector_add(вектор_а, вектор_б)
печат("SIMD сума:", simd_сума)

нека dot_product = lib.simd_dot_product(вектор_а, вектор_б)
печат("Dot product:", dot_product)

# ============================================================
# Памет и производителност
# ============================================================

# Измерване на време
импортирай време от стандартни

нека старт = време.сега()
нека rust_резултат = lib.fibonacci(45)
нека rust_време = време.сега() - старт

старт = време.сега()
функция zhar_fib(n)
    ако n <= 1 тогава връщай n край
    връщай zhar_fib(n - 1) + zhar_fib(n - 2)
край
нека zhar_резултат = zhar_fib(35)  # По-малко, защото е по-бавно
нека zhar_време = време.сега() - старт

печат("Rust fib(45):", rust_време, "секунди")
печат("ЖАР fib(35):", zhar_време, "секунди")

# ============================================================
# Callbacks от Rust към ЖАР
# ============================================================

функция progress_callback(процент)
    печат("Прогрес:", процент, "%")
край

lib.long_operation_with_callback(progress_callback)

# ============================================================
# Error Handling
# ============================================================

опитай
    нека резултат = lib.might_fail(истина)
    печат("Резултат:", резултат)
хвани грешка
    печат("Rust грешка:", грешка.съобщение)
край
```

## Rust библиотека (src/lib.rs)

```rust
use pyo3::prelude::*;
use rayon::prelude::*;

/// Изчислява n-тото число на Фибоначи
#[pyfunction]
fn fibonacci(n: u64) -> u64 {
    match n {
        0 => 0,
        1 => 1,
        _ => {
            let mut a = 0u64;
            let mut b = 1u64;
            for _ in 2..=n {
                let c = a + b;
                a = b;
                b = c;
            }
            b
        }
    }
}

/// SHA256 хеш
#[pyfunction]
fn sha256_hash(input: &str) -> String {
    use sha2::{Sha256, Digest};
    let mut hasher = Sha256::new();
    hasher.update(input.as_bytes());
    format!("{:x}", hasher.finalize())
}

/// Сума на масив
#[pyfunction]
fn sum_array(arr: Vec<i64>) -> i64 {
    arr.iter().sum()
}

/// Quick sort
#[pyfunction]
fn quick_sort(mut arr: Vec<i64>) -> Vec<i64> {
    arr.sort();
    arr
}

/// Паралелна сума с Rayon
#[pyfunction]
fn parallel_sum(arr: Vec<i64>) -> i64 {
    arr.par_iter().sum()
}

/// Паралелен map
#[pyfunction]
fn parallel_map_square(arr: Vec<i64>) -> Vec<i64> {
    arr.par_iter().map(|x| x * x).collect()
}

/// Point структура
#[pyclass]
struct Point {
    #[pyo3(get)]
    x: f64,
    #[pyo3(get)]
    y: f64,
}

#[pymethods]
impl Point {
    #[new]
    fn new(x: f64, y: f64) -> Self {
        Point { x, y }
    }
    
    fn distance_to(&self, other: &Point) -> f64 {
        ((self.x - other.x).powi(2) + (self.y - other.y).powi(2)).sqrt()
    }
}

/// SIMD вектор сума
#[pyfunction]
fn simd_vector_add(a: Vec<f64>, b: Vec<f64>) -> Vec<f64> {
    a.iter().zip(b.iter()).map(|(x, y)| x + y).collect()
}

/// SIMD dot product
#[pyfunction]
fn simd_dot_product(a: Vec<f64>, b: Vec<f64>) -> f64 {
    a.iter().zip(b.iter()).map(|(x, y)| x * y).sum()
}

/// Функция с callback
#[pyfunction]
fn long_operation_with_callback(py: Python, callback: PyObject) -> PyResult<()> {
    for i in (0..=100).step_by(10) {
        callback.call1(py, (i,))?;
        std::thread::sleep(std::time::Duration::from_millis(100));
    }
    Ok(())
}

/// Функция, която може да фейлне
#[pyfunction]
fn might_fail(should_fail: bool) -> PyResult<String> {
    if should_fail {
        Err(pyo3::exceptions::PyRuntimeError::new_err("Нещо се обърка!"))
    } else {
        Ok("Успех!".to_string())
    }
}

/// Python модул
#[pymodule]
fn zhar_extensions(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(fibonacci, m)?)?;
    m.add_function(wrap_pyfunction!(sha256_hash, m)?)?;
    m.add_function(wrap_pyfunction!(sum_array, m)?)?;
    m.add_function(wrap_pyfunction!(quick_sort, m)?)?;
    m.add_function(wrap_pyfunction!(parallel_sum, m)?)?;
    m.add_function(wrap_pyfunction!(parallel_map_square, m)?)?;
    m.add_function(wrap_pyfunction!(simd_vector_add, m)?)?;
    m.add_function(wrap_pyfunction!(simd_dot_product, m)?)?;
    m.add_function(wrap_pyfunction!(long_operation_with_callback, m)?)?;
    m.add_function(wrap_pyfunction!(might_fail, m)?)?;
    m.add_class::<Point>()?;
    Ok(())
}
```

## Cargo.toml

```toml
[package]
name = "zhar_extensions"
version = "1.0.0"
edition = "2021"

[lib]
crate-type = ["cdylib"]

[dependencies]
pyo3 = { version = "0.20", features = ["extension-module"] }
rayon = "1.8"
sha2 = "0.10"
tokio = { version = "1", features = ["full"] }
```

## Компилация

```bash
# С maturin (препоръчително)
pip install maturin
maturin develop --release

# Или ръчно
cargo build --release
cp target/release/libzhar_extensions.so .
```

## Обяснение

1. **PyO3** - Rust библиотека за Python bindings
2. **Rayon** - Паралелизъм на данни
3. **#[pyfunction]** - Декоратор за Python функция
4. **#[pyclass]** - Декоратор за Python клас

## Вариации

### Generic обработка

```rust
#[pyfunction]
fn process_generic<T: Clone + Send + Sync>(data: Vec<T>, f: PyObject) -> PyResult<Vec<T>> {
    Python::with_gil(|py| {
        data.into_par_iter()
            .map(|item| {
                let result = f.call1(py, (item.clone(),))?;
                result.extract::<T>(py)
            })
            .collect()
    })
}
```

### Memory-mapped файлове

```rust
use memmap2::MmapOptions;

#[pyfunction]
fn mmap_sum(path: &str) -> PyResult<i64> {
    let file = std::fs::File::open(path)?;
    let mmap = unsafe { MmapOptions::new().map(&file)? };
    
    // Обработка на данни от файла
    let sum: i64 = mmap.chunks(8)
        .map(|chunk| i64::from_le_bytes(chunk.try_into().unwrap_or([0; 8])))
        .sum();
    
    Ok(sum)
}
```

