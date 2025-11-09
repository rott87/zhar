use pyo3::prelude::*;

mod simple_types;
mod instruction;
mod simplified;
mod stability;

pub use simple_types::{ZharValue, ZharObject, ZharFunction};
pub use instruction::{Instruction, Opcode};
pub use simplified::{VMConfig, ZharVM, ZharHighPerfBackend, PerformanceTests};
pub use stability::{ZharStabilityManager};

/// Връща версията на модула
#[pyfunction]
fn version() -> String {
    "2.1.0".to_string()
}

/// Основен модул за ЖАР Rust Core
/// 
/// Този модул предоставя високопроизводителни компоненти
/// за ЖАР виртуалната машина, написани в Rust.
#[pymodule]
fn zhar_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    // Регистрираме основните класове
    m.add_class::<VMConfig>()?;
    m.add_class::<ZharHighPerfBackend>()?;
    m.add_class::<ZharObject>()?;
    m.add_class::<Instruction>()?;
    m.add_class::<ZharStabilityManager>()?;
    
    // Версия и информация
    m.add("__version__", "2.1.0")?;
    m.add("__author__", "ЖАР Team")?;
    m.add("RUST_BACKEND", true)?;
    
    // Version function for easier access
    m.add_function(wrap_pyfunction!(version, m)?)?;
    
    // Utility функции
    m.add_function(wrap_pyfunction!(get_rust_info, m)?)?;
    m.add_function(wrap_pyfunction!(benchmark_rust_vs_python, m)?)?;
    m.add_function(wrap_pyfunction!(create_vm, m)?)?;
    m.add_function(wrap_pyfunction!(create_high_perf_backend, m)?)?;
    m.add_function(wrap_pyfunction!(run_performance_tests, m)?)?;
    m.add_function(wrap_pyfunction!(create_stability_manager, m)?)?;
    
    Ok(())
}

/// Връща информация за Rust backend-а
#[pyfunction]
fn get_rust_info() -> PyResult<std::collections::HashMap<String, String>> {
    let mut info = std::collections::HashMap::new();
    info.insert("backend".to_string(), "rust".to_string());
    info.insert("version".to_string(), env!("CARGO_PKG_VERSION").to_string());
    info.insert("rust_version".to_string(), "1.91.0".to_string());
    info.insert("optimization".to_string(), 
                if cfg!(debug_assertions) { "debug" } else { "release" }.to_string());
    
    // Проверка за SIMD support
    #[cfg(target_feature = "avx2")]
    info.insert("simd".to_string(), "AVX2".to_string());
    #[cfg(all(target_feature = "sse2", not(target_feature = "avx2")))]
    info.insert("simd".to_string(), "SSE2".to_string());
    #[cfg(not(any(target_feature = "avx2", target_feature = "sse2")))]
    info.insert("simd".to_string(), "none".to_string());
    
    Ok(info)
}

/// Прост бенчмарк за сравнение на Rust vs Python
#[pyfunction]
fn benchmark_rust_vs_python(iterations: usize) -> PyResult<std::collections::HashMap<String, f64>> {
    let start = std::time::Instant::now();
    
    // Прост computational benchmark
    let mut sum = 0i64;
    for i in 0..iterations {
        sum += (i * i) as i64;
        sum %= 1000000;
    }
    
    let rust_time = start.elapsed().as_secs_f64();
    
    let mut result = std::collections::HashMap::new();
    result.insert("rust_time".to_string(), rust_time);
    result.insert("iterations".to_string(), iterations as f64);
    result.insert("rust_result".to_string(), sum as f64);
    
    Ok(result)
}

/// Създава нова VM инстанция
#[pyfunction]
fn create_vm() -> PyResult<std::collections::HashMap<String, String>> {
    let config = VMConfig::default();
    let _vm = ZharVM::new(config);
    
    let mut result = std::collections::HashMap::new();
    result.insert("status".to_string(), "VM created successfully".to_string());
    result.insert("backend".to_string(), "rust".to_string());
    result.insert("state".to_string(), "ready".to_string());
    
    Ok(result)
}

/// Създава нова високопроизводителна backend инстанция
#[pyfunction]
fn create_high_perf_backend() -> PyResult<std::collections::HashMap<String, String>> {
    match ZharHighPerfBackend::new() {
        Ok(_backend) => {
            let mut result = std::collections::HashMap::new();
            result.insert("status".to_string(), "High-performance backend created successfully".to_string());
            result.insert("backend".to_string(), "rust_high_perf".to_string());
            result.insert("features".to_string(), "SIMD,JIT,Parallel,Network,Security".to_string());
            Ok(result)
        },
        Err(e) => {
            let mut result = std::collections::HashMap::new();
            result.insert("status".to_string(), "Failed to create backend".to_string());
            result.insert("error".to_string(), e.to_string());
            Ok(result)
        }
    }
}

/// Създава нов stability manager за monitoring
#[pyfunction]
#[pyo3(signature = (max_memory_mb=None))]
fn create_stability_manager(max_memory_mb: Option<u64>) -> PyResult<std::collections::HashMap<String, String>> {
    let _manager = ZharStabilityManager::new(max_memory_mb);
    
    let mut result = std::collections::HashMap::new();
    result.insert("status".to_string(), "Stability manager created successfully".to_string());
    result.insert("memory_limit_mb".to_string(), max_memory_mb.unwrap_or(1024).to_string());
    result.insert("monitoring".to_string(), "active".to_string());
    
    Ok(result)
}

/// Стартира performance тестове
#[pyfunction]
fn run_performance_tests(iterations: usize) -> PyResult<std::collections::HashMap<String, f64>> {
    let backend = ZharHighPerfBackend::new().map_err(|e| 
        pyo3::exceptions::PyRuntimeError::new_err(format!("Failed to create backend: {}", e))
    )?;
    
    let mut results = std::collections::HashMap::new();
    
    // Test SIMD operations
    match PerformanceTests::benchmark_simd(&backend, iterations) {
        Ok(time) => { results.insert("simd_time".to_string(), time); },
        Err(_) => { results.insert("simd_time".to_string(), -1.0); }
    }
    
    // Test parallel processing
    match PerformanceTests::benchmark_parallel(&backend, std::cmp::min(iterations, 100)) {
        Ok(time) => { results.insert("parallel_time".to_string(), time); },
        Err(_) => { results.insert("parallel_time".to_string(), -1.0); }
    }
    
    // Test security operations
    match PerformanceTests::benchmark_security(&backend, std::cmp::min(iterations, 50)) {
        Ok(time) => { results.insert("security_time".to_string(), time); },
        Err(_) => { results.insert("security_time".to_string(), -1.0); }
    }
    
    // Overall system test
    match backend.system_test() {
        Ok(test_results) => {
            let passed_tests = test_results.values().filter(|&&v| v).count();
            results.insert("system_tests_passed".to_string(), passed_tests as f64);
            results.insert("system_tests_total".to_string(), test_results.len() as f64);
        },
        Err(_) => {
            results.insert("system_tests_passed".to_string(), 0.0);
            results.insert("system_tests_total".to_string(), 0.0);
        }
    }
    
    results.insert("iterations".to_string(), iterations as f64);
    Ok(results)
}