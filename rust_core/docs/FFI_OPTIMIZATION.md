# FFI Оптимизации - Python ↔ Rust Граници

## Преглед

Този документ идентифицира и оптимизира Python ↔ Rust границите за минимални overhead и максимална производителност.

## Проблеми с FFI Overhead

### Типични проблеми:
1. **Множество малки функции** - всяко Python → Rust преминаване има overhead
2. **Често конвертиране** - PyObject ↔ Rust типове при всяко извикване
3. **GIL overhead** - Python Global Interpreter Lock ограничава паралелизма
4. **Memory copies** - данни се копират между Python и Rust heap

## Идентифицирани FFI Граници

### 1. Performance Python Bindings (`performance_python.rs`)

**Текущо състояние:**
- Множество малки функции за всяка операция
- Всяка функция прави отделно Python → Rust преминаване

**Функции:**
```rust
#[pyfunction]
pub fn sum_of_squares(n: u64) -> u64 { ... }

#[pyfunction]
pub fn factorial(n: u64) -> u64 { ... }

#[pyfunction]
pub fn fibonacci(n: u32) -> u64 { ... }

#[pyfunction]
pub fn quicksort(mut arr: Vec<i64>) -> Vec<i64> { ... }

#[pyfunction]
pub fn binary_search(arr: Vec<i64>, target: i64) -> Option<usize> { ... }
```

**Проблем:** Всяка функция има свой FFI overhead

**Оптимизация:** Batch операции - една функция за множество операции

### 2. Enhanced Python Bindings (`enhanced_python_bindings.rs`)

**Текущо състояние:**
- Множество wrapper класове
- Често конвертиране между Python и Rust типове

**Класове:**
- `PyBulgarianKeywords`
- `PySIMDOperations`
- `PyProfileData`
- `PyAdvancedOptimizer`
- `PyAsyncVM`
- `PyZharLogger`

**Проблем:** Всяка операция прави конвертиране

**Оптимизация:** Batch операции и кеширане на конвертирания

### 3. VM Execution (`vm.rs`)

**Текущо състояние:**
- VM не е директно изложен като Python binding
- Използва се чрез wrapper класове

**Оптимизация:** Директен VM binding с batch execution

## Оптимизации

### 1. Batch Операции

**Преди:**
```python
result1 = zhar_core.sum_of_squares(1000)  # FFI call 1
result2 = zhar_core.factorial(20)        # FFI call 2
result3 = zhar_core.fibonacci(30)        # FFI call 3
```

**След:**
```python
results = zhar_core.batch_operations([
    ("sum_of_squares", 1000),
    ("factorial", 20),
    ("fibonacci", 30)
])  # Един FFI call
```

**Имплементация:**
```rust
#[pyfunction]
pub fn batch_operations(ops: Vec<(String, PyObject)>) -> PyResult<Vec<PyObject>> {
    // Изпълнява всички операции в един Rust call
    // Минимизира FFI overhead
}
```

### 2. Дебели Rust Функции

**Принцип:** Концентрирай основната работа в малко, "дебели" Rust функции.

**Преди:**
```rust
#[pyfunction]
pub fn execute_single_instruction(vm: &mut PyVM, opcode: u8) -> PyResult<()> {
    // FFI overhead за всяка инструкция
}

// Python:
for opcode in bytecode:
    vm.execute_single_instruction(opcode)  # Множество FFI calls
```

**След:**
```rust
#[pyfunction]
pub fn execute_bytecode(vm: &mut PyVM, bytecode: &[u8]) -> PyResult<ZharValue> {
    // Един FFI call за целия bytecode
    vm.inner.execute(bytecode)
}

// Python:
result = vm.execute_bytecode(bytecode)  # Един FFI call
```

### 3. Минимизиране на Конвертирания

**Преди:**
```rust
#[pyfunction]
pub fn process_data(data: Vec<PyObject>) -> PyResult<Vec<PyObject>> {
    let mut rust_data = Vec::new();
    for item in data {
        rust_data.push(item.extract::<i64>()?);  // Конвертиране за всеки елемент
    }
    // ... обработка ...
    let mut python_data = Vec::new();
    for item in rust_data {
        python_data.push(item.to_object(py));  // Конвертиране обратно
    }
    Ok(python_data)
}
```

**След:**
```rust
#[pyfunction]
pub fn process_data_batch(data: &[i64]) -> PyResult<Vec<i64>> {
    // Приема директно Rust типове, минимизира конвертирания
    // Връща директно Rust типове
}
```

### 4. Кеширане на Конвертирания

**За често използвани данни:**
```rust
use std::sync::LazyLock;
use rustc_hash::FxHashMap;

static CONVERSION_CACHE: LazyLock<FxHashMap<String, PyObject>> = 
    LazyLock::new(|| FxHashMap::default());

fn cached_convert(py: Python, value: &str) -> PyObject {
    CONVERSION_CACHE.entry(value.to_string())
        .or_insert_with(|| value.to_object(py))
        .clone_ref(py)
}
```

### 5. Zero-Copy Предаване

**За големи данни:**
```rust
use pyo3::buffer::PyBuffer;

#[pyfunction]
pub fn process_buffer(buffer: PyBuffer<f64>) -> PyResult<f64> {
    // Директно достъп до Python buffer без копиране
    let data = buffer.as_slice()?;
    // Обработка...
}
```

## Имплементация

### Фаза 1: Batch Операции (Висок Приоритет)

**Файл:** `rust_core/src/performance_python.rs`

```rust
#[pyfunction]
pub fn batch_numerical_operations(
    operations: Vec<(String, Vec<PyObject>)>
) -> PyResult<Vec<PyObject>> {
    let py = Python::with_gil(|py| py);
    let mut results = Vec::new();
    
    for (op_name, args) in operations {
        match op_name.as_str() {
            "sum_of_squares" => {
                let n: u64 = args[0].extract(&py)?;
                results.push(performance::numerical::sum_of_squares(n).to_object(&py));
            }
            "factorial" => {
                let n: u64 = args[0].extract(&py)?;
                results.push(performance::numerical::factorial(n).to_object(&py));
            }
            // ... други операции ...
            _ => return Err(PyValueError::new_err("Unknown operation")),
        }
    }
    
    Ok(results)
}
```

### Фаза 2: Дебели VM Функции (Висок Приоритет)

**Файл:** `rust_core/src/vm_python.rs` (нов файл)

```rust
#[pyclass]
pub struct PyZharVM {
    inner: Arc<Mutex<ZharVM>>,
}

#[pymethods]
impl PyZharVM {
    /// Изпълнява целия bytecode в един call
    pub fn execute_bytecode(&mut self, bytecode: &[u8]) -> PyResult<PyObject> {
        let mut vm = self.inner.lock().unwrap();
        let result = vm.execute(bytecode)?;
        // Конвертиране само веднъж
        result.to_python(Python::with_gil(|py| py))
    }
    
    /// Batch execution на множество bytecode блокове
    pub fn execute_batch(&mut self, bytecodes: Vec<&[u8]>) -> PyResult<Vec<PyObject>> {
        let mut vm = self.inner.lock().unwrap();
        let mut results = Vec::new();
        
        for bytecode in bytecodes {
            let result = vm.execute(bytecode)?;
            results.push(result);
        }
        
        // Конвертиране всички наведнъж
        let py = Python::with_gil(|py| py);
        Ok(results.into_iter()
            .map(|r| r.to_python(&py).unwrap())
            .collect())
    }
}
```

### Фаза 3: Zero-Copy Buffers (Среден Приоритет)

**За големи масиви:**
```rust
use pyo3::buffer::PyBuffer;

#[pyfunction]
pub fn simd_sum_buffer(buffer: PyBuffer<f64>) -> PyResult<f64> {
    let data = buffer.as_slice()?;
    Ok(performance::numerical::simd_sum(data))
}
```

## Метрики за Очаквани Подобрения

### Batch Операции
- **Текущо:** N FFI calls за N операции
- **След оптимизация:** 1 FFI call за N операции
- **Очаквано подобрение:** 80-95% намаление на FFI overhead

### Дебели Функции
- **Текущо:** FFI call за всяка инструкция
- **След оптимизация:** FFI call за целия bytecode
- **Очаквано подобрение:** 90-99% намаление на FFI overhead

### Zero-Copy
- **Текущо:** Копиране на данни при всяко преминаване
- **След оптимизация:** Директно достъп до Python buffer
- **Очаквано подобрение:** 50-80% намаление на memory overhead

## План за Имплементация

### Фаза 1: Batch Операции (1-2 дни)
- [ ] Създаване на `batch_numerical_operations()`
- [ ] Създаване на `batch_algorithm_operations()`
- [ ] Тестване за функционалност и производителност

### Фаза 2: Дебели VM Функции (2-3 дни)
- [ ] Създаване на `vm_python.rs`
- [ ] Имплементация на `PyZharVM` с batch execution
- [ ] Интеграция в основния модул

### Фаза 3: Zero-Copy Buffers (1-2 дни)
- [ ] Имплементация на PyBuffer за големи масиви
- [ ] Оптимизация на SIMD операции
- [ ] Тестване за memory leaks

## Тестване

След всяка оптимизация:
- [ ] Функционални тестове - всички тестове минават
- [ ] Benchmark тестове - измерване на FFI overhead
- [ ] Memory profiling - проверка за memory leaks

