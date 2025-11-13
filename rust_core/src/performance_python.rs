//! Python bindings за производителностни оптимизации

#[cfg(feature = "python-bindings")]
use pyo3::prelude::*;
#[cfg(feature = "python-bindings")]
use crate::performance;

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn sum_of_squares(n: u64) -> u64 {
    performance::numerical::sum_of_squares(n)
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn factorial(n: u64) -> u64 {
    performance::numerical::factorial(n)
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn fibonacci(n: u32) -> u64 {
    performance::numerical::fibonacci(n)
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn quicksort(mut arr: Vec<i64>) -> Vec<i64> {
    performance::algorithms::quicksort(&mut arr);
    arr
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn binary_search(arr: Vec<i64>, target: i64) -> Option<usize> {
    performance::algorithms::binary_search(&arr, &target)
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn sum_list(arr: Vec<i64>) -> i64 {
    performance::data_structures::sum_list(&arr)
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn multiple_iterations(arr: Vec<i64>, iterations: usize) -> i64 {
    performance::data_structures::multiple_iterations(&arr, iterations)
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn simd_sum(numbers: Vec<f64>) -> f64 {
    performance::numerical::simd_sum(&numbers)
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn simd_multiply(a: Vec<f64>, b: Vec<f64>) -> Vec<f64> {
    performance::numerical::simd_multiply(&a, &b)
}

#[cfg(feature = "python-bindings")]
pub fn register_performance_module(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sum_of_squares, m)?)?;
    m.add_function(wrap_pyfunction!(factorial, m)?)?;
    m.add_function(wrap_pyfunction!(fibonacci, m)?)?;
    m.add_function(wrap_pyfunction!(quicksort, m)?)?;
    m.add_function(wrap_pyfunction!(binary_search, m)?)?;
    m.add_function(wrap_pyfunction!(sum_list, m)?)?;
    m.add_function(wrap_pyfunction!(multiple_iterations, m)?)?;
    m.add_function(wrap_pyfunction!(simd_sum, m)?)?;
    m.add_function(wrap_pyfunction!(simd_multiply, m)?)?;
    Ok(())
}

