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

///! ЖАР Rust Core - Централен FFI адаптер (опростена версия)
//! 
//! Този модул служи като централен хъб за свързване на всички ядра:
//! - C++ ядро → висока производителност и системен достъп
//! - Go ядро → паралелни услуги, сървъри и мрежова логика  
//! - Python ядро → интелигентност, ML и човешка четимост
//! - Rust ядро → безопасност и обща паметна архитектура

// Реекспортираме опростения FFI модул
pub use simple_ffi::*;

// Модули (оставяме основните за бъдещо развитие)
pub mod simple_ffi;

use pyo3::prelude::*;
use pyo3::wrap_pyfunction;
use serde::{Serialize, Deserialize};
use std::collections::HashMap;

// Модули за FFI адаптирането
pub mod ffi_adapter;
pub mod cpp_bridge;
pub mod go_bridge;  
pub mod python_bridge;
pub mod memory_manager;

// Основни модули (запазени от оригиналния дизайн)
pub mod vm;
pub mod types;
pub mod gc;
pub mod stability;

/// Конфигурация за multi-core архитектурата
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MultiCoreConfig {
    pub cpp_core_enabled: bool,
    pub cpp_core_path: Option<String>,
    pub go_core_enabled: bool,
    pub go_core_address: Option<String>,
    pub python_core_enabled: bool,
    pub memory_sharing_enabled: bool,
    pub performance_monitoring: bool,
}

impl Default for MultiCoreConfig {
    fn default() -> Self {
        Self {
            cpp_core_enabled: true,
            cpp_core_path: Some("../core/native/cpp/".to_string()),
            go_core_enabled: true,
            go_core_address: Some("localhost:8080".to_string()),
            python_core_enabled: true,
            memory_sharing_enabled: true,
            performance_monitoring: true,
        }
    }
}

/// Централен FFI адаптер клас
#[pyclass]
pub struct ZharFFIAdapter {
    config: MultiCoreConfig,
    active_cores: HashMap<String, bool>,
    performance_stats: HashMap<String, f64>,
}

#[pymethods]
impl ZharFFIAdapter {
    #[new]
    fn new() -> Self {
        let config = MultiCoreConfig::default();
        let mut active_cores = HashMap::new();
        active_cores.insert("rust".to_string(), true);
        active_cores.insert("python".to_string(), true);
        
        Self {
            config,
            active_cores,
            performance_stats: HashMap::new(),
        }
    }
    
    /// Инициализира връзка с C++ ядрото
    fn initialize_cpp_core(&mut self, path: Option<String>) -> PyResult<bool> {
        let cpp_path = path.unwrap_or_else(|| self.config.cpp_core_path.clone().unwrap_or_default());
        
        // FFI връзка към C++ ядрото
        let success = cpp_bridge::initialize_cpp_core(&cpp_path);
        self.active_cores.insert("cpp".to_string(), success);
        
        if success {
            println!("✅ C++ ядро инициализирано успешно");
        } else {
            println!("⚠️ C++ ядро не може да бъде инициализирано");
        }
        
        Ok(success)
    }
    
    /// Инициализира връзка с Go ядрото
    fn initialize_go_core(&mut self, address: Option<String>) -> PyResult<bool> {
        let go_address = address.unwrap_or_else(|| self.config.go_core_address.clone().unwrap_or_default());
        
        // HTTP връзка към Go ядрото
        let success = go_bridge::initialize_go_core(&go_address);
        self.active_cores.insert("go".to_string(), success);
        
        if success {
            println!("✅ Go ядро инициализирано успешно");
        } else {
            println!("⚠️ Go ядро не може да бъде инициализирано");
        }
        
        Ok(success)
    }
    
    /// Изпълнява операция като използва най-подходящото ядро
    fn execute_operation(&mut self, operation: &str, data: &str) -> PyResult<String> {
        match operation {
            // Математически операции → C++ ядро (висока производителност)
            "math_heavy" | "matrix_ops" | "simd_ops" => {
                if self.active_cores.get("cpp").unwrap_or(&false) {
                    cpp_bridge::execute_math_operation(data)
                } else {
                    // Fallback към Rust
                    self.execute_rust_operation(operation, data)
                }
            },
            
            // Мрежови операции → Go ядро (паралелни услуги)
            "network" | "http_server" | "concurrent" => {
                if self.active_cores.get("go").unwrap_or(&false) {
                    go_bridge::execute_network_operation(data)
                } else {
                    // Fallback към Rust
                    self.execute_rust_operation(operation, data)
                }
            },
            
            // ML и AI операции → Python ядро (интелигентност)
            "ml" | "ai" | "data_analysis" => {
                python_bridge::execute_ml_operation(data)
            },
            
            // По подразбиране → Rust ядро (безопасност)
            _ => self.execute_rust_operation(operation, data)
        }
    }
    
    /// Вътрешна Rust операция
    fn execute_rust_operation(&self, operation: &str, data: &str) -> PyResult<String> {
        match operation {
            "vm_create" => Ok(format!("Rust VM създаден с данни: {}", data)),
            "memory_manage" => Ok(memory_manager::manage_shared_memory(data)),
            "type_check" => Ok(types::validate_types(data)),
            _ => Ok(format!("Rust операция '{}' изпълнена върху: {}", operation, data))
        }
    }
    
    /// Получава статистики за производителност от всички ядра
    fn get_performance_stats(&self) -> PyResult<HashMap<String, f64>> {
        let mut stats = self.performance_stats.clone();
        
        // Добавя статистики от активните ядра
        if *self.active_cores.get("cpp").unwrap_or(&false) {
            if let Some(cpp_stats) = cpp_bridge::get_performance_stats() {
                stats.extend(cpp_stats);
            }
        }
        
        if *self.active_cores.get("go").unwrap_or(&false) {
            if let Some(go_stats) = go_bridge::get_performance_stats() {
                stats.extend(go_stats);
            }
        }
        
        Ok(stats)
    }
    
    /// Получава информация за активните ядра
    fn get_active_cores(&self) -> PyResult<HashMap<String, bool>> {
        Ok(self.active_cores.clone())
    }
}

// Python функции за директно използване
#[pyfunction]
fn initialize_multi_core() -> PyResult<ZharFFIAdapter> {
    let mut adapter = ZharFFIAdapter::new();
    
    // Опитва се да инициализира всички ядра
    let _ = adapter.initialize_cpp_core(None);
    let _ = adapter.initialize_go_core(None);
    
    Ok(adapter)
}

#[pyfunction] 
fn get_rust_info() -> PyResult<HashMap<String, String>> {
    let mut info = HashMap::new();
    info.insert("version".to_string(), "2.1.0".to_string());
    info.insert("role".to_string(), "Central FFI Adapter".to_string());
    info.insert("capabilities".to_string(), "C++/Go/Python bridge".to_string());
    info.insert("memory_model".to_string(), "Shared safe memory".to_string());
    Ok(info)
}

/// Python модул
#[pymodule]
fn zhar_core(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_class::<ZharFFIAdapter>()?;
    m.add_function(wrap_pyfunction!(initialize_multi_core, m)?)?;
    m.add_function(wrap_pyfunction!(get_rust_info, m)?)?;
    Ok(())
}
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