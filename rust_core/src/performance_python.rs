//! Python bindings за производителностни оптимизации

#[cfg(feature = "python-bindings")]
use pyo3::prelude::*;
#[cfg(feature = "python-bindings")]
use pyo3::exceptions::PyValueError;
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

/// Batch операции - оптимизирана версия с един FFI call за множество операции
/// 
/// Това минимизира FFI overhead като изпълнява множество операции в един Rust call
#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn batch_numerical_operations(
    operations: Vec<(String, Vec<PyObject>)>,
    py: Python<'_>,
) -> PyResult<Vec<PyObject>> {
    let mut results = Vec::new();
    
    for (op_name, args) in operations {
        match op_name.as_str() {
            "sum_of_squares" => {
                if args.len() != 1 {
                    return Err(PyValueError::new_err("sum_of_squares requires 1 argument"));
                }
                let n: u64 = args[0].extract(py)?;
                results.push(performance::numerical::sum_of_squares(n).to_object(py));
            }
            "factorial" => {
                if args.len() != 1 {
                    return Err(PyValueError::new_err("factorial requires 1 argument"));
                }
                let n: u64 = args[0].extract(py)?;
                results.push(performance::numerical::factorial(n).to_object(py));
            }
            "fibonacci" => {
                if args.len() != 1 {
                    return Err(PyValueError::new_err("fibonacci requires 1 argument"));
                }
                let n: u32 = args[0].extract(py)?;
                results.push(performance::numerical::fibonacci(n).to_object(py));
            }
            "simd_sum" => {
                if args.len() != 1 {
                    return Err(PyValueError::new_err("simd_sum requires 1 argument"));
                }
                let numbers: Vec<f64> = args[0].extract(py)?;
                results.push(performance::numerical::simd_sum(&numbers).to_object(py));
            }
            "simd_multiply" => {
                if args.len() != 2 {
                    return Err(PyValueError::new_err("simd_multiply requires 2 arguments"));
                }
                let a: Vec<f64> = args[0].extract(py)?;
                let b: Vec<f64> = args[1].extract(py)?;
                let result = performance::numerical::simd_multiply(&a, &b);
                results.push(result.to_object(py));
            }
            _ => {
                return Err(PyValueError::new_err(format!("Unknown operation: {}", op_name)));
            }
        }
    }
    
    Ok(results)
}

/// Batch алгоритмични операции
#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn batch_algorithm_operations(
    operations: Vec<(String, Vec<PyObject>)>,
    py: Python<'_>,
) -> PyResult<Vec<PyObject>> {
    let mut results = Vec::new();
    
    for (op_name, args) in operations {
        match op_name.as_str() {
            "quicksort" => {
                if args.len() != 1 {
                    return Err(PyValueError::new_err("quicksort requires 1 argument"));
                }
                let mut arr: Vec<i64> = args[0].extract(py)?;
                performance::algorithms::quicksort(&mut arr);
                results.push(arr.to_object(py));
            }
            "binary_search" => {
                if args.len() != 2 {
                    return Err(PyValueError::new_err("binary_search requires 2 arguments"));
                }
                let arr: Vec<i64> = args[0].extract(py)?;
                let target: i64 = args[1].extract(py)?;
                let result = performance::algorithms::binary_search(&arr, &target);
                results.push(result.to_object(py));
            }
            "sum_list" => {
                if args.len() != 1 {
                    return Err(PyValueError::new_err("sum_list requires 1 argument"));
                }
                let arr: Vec<i64> = args[0].extract(py)?;
                results.push(performance::data_structures::sum_list(&arr).to_object(py));
            }
            "multiple_iterations" => {
                if args.len() != 2 {
                    return Err(PyValueError::new_err("multiple_iterations requires 2 arguments"));
                }
                let arr: Vec<i64> = args[0].extract(py)?;
                let iterations: usize = args[1].extract(py)?;
                results.push(performance::data_structures::multiple_iterations(&arr, iterations).to_object(py));
            }
            _ => {
                return Err(PyValueError::new_err(format!("Unknown operation: {}", op_name)));
            }
        }
    }
    
    Ok(results)
}

#[cfg(feature = "python-bindings")]
pub fn register_performance_module(m: &Bound<'_, PyModule>) -> PyResult<()> {
    // Индивидуални функции (за backward compatibility)
    m.add_function(wrap_pyfunction!(sum_of_squares, m)?)?;
    m.add_function(wrap_pyfunction!(factorial, m)?)?;
    m.add_function(wrap_pyfunction!(fibonacci, m)?)?;
    m.add_function(wrap_pyfunction!(quicksort, m)?)?;
    m.add_function(wrap_pyfunction!(binary_search, m)?)?;
    m.add_function(wrap_pyfunction!(sum_list, m)?)?;
    m.add_function(wrap_pyfunction!(multiple_iterations, m)?)?;
    m.add_function(wrap_pyfunction!(simd_sum, m)?)?;
    m.add_function(wrap_pyfunction!(simd_multiply, m)?)?;
    
    // Batch операции (оптимизирани)
    m.add_function(wrap_pyfunction!(batch_numerical_operations, m)?)?;
    m.add_function(wrap_pyfunction!(batch_algorithm_operations, m)?)?;
    
    Ok(())
}

