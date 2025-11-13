//! Python bindings за архитектура без GIL

#[cfg(feature = "python-bindings")]
use pyo3::prelude::*;
#[cfg(feature = "python-bindings")]
use crate::no_gil;

#[cfg(feature = "python-bindings")]
#[pyclass]
pub struct ParallelExecutor {
    executor: no_gil::ParallelExecutor,
}

#[cfg(feature = "python-bindings")]
#[pymethods]
impl ParallelExecutor {
    #[new]
    pub fn new(thread_pool_size: usize) -> Self {
        Self {
            executor: no_gil::ParallelExecutor::new(thread_pool_size),
        }
    }

    /// Изпълнява задачи паралелно (истински паралелизъм)
    pub fn execute_parallel(&self, _tasks: Vec<PyObject>) -> PyResult<Vec<PyObject>> {
        // За сега връщаме празен вектор
        // В бъдеще ще се имплементира пълна интеграция
        Ok(Vec::new())
    }

    /// Изпълнява CPU-intensive задачи паралелно
    pub fn parallel_sum_of_squares(&self, n: u64, chunks: usize) -> u64 {
        self.executor.parallel_sum_of_squares(n, chunks)
    }
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn benchmark_parallelism() -> PyResult<String> {
    no_gil::benchmark_parallelism();
    Ok("Benchmark completed".to_string())
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn demonstrate_parallel_execution() -> PyResult<String> {
    use crate::parallel_vm;
    match parallel_vm::demonstrate_parallel_execution() {
        Ok(_) => Ok("Parallel execution demonstrated successfully".to_string()),
        Err(e) => Err(PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
            format!("Error: {}", e)
        )),
    }
}

#[cfg(feature = "python-bindings")]
pub fn register_no_gil_module(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<ParallelExecutor>()?;
    m.add_function(wrap_pyfunction!(benchmark_parallelism, m)?)?;
    m.add_function(wrap_pyfunction!(demonstrate_parallel_execution, m)?)?;
    Ok(())
}

