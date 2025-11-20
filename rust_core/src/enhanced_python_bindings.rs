/// Enhanced Python Integration for ЖАР Core
///
/// This module provides comprehensive Python bindings with:
/// - Advanced error handling with Bulgarian messages
/// - Async/await support
/// - Memory-efficient data structures
/// - Bulgarian language features
/// - Performance monitoring
/// - Professional logging
use crate::advanced_optimizations::{AdvancedOptimizer, AdvancedSIMD, ProfileData};
use crate::bulgarian_support::BulgarianKeywords;
use crate::error::ZharError;
use crate::logging::{LogEntry, LogLevel, Logger};
#[cfg(feature = "services")]
use crate::services::MetricsService;

use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyAnyMethods, PyDict, PyDictMethods};
use pyo3::Bound;
use pyo3::{create_exception, wrap_pyfunction};
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::runtime::Runtime;

#[cfg(not(feature = "services"))]
#[derive(Clone, Default)]
struct MetricsService;

#[cfg(not(feature = "services"))]
impl MetricsService {
    fn new() -> Self {
        Self
    }

    fn inc_counter(&self, _name: String, _value: f64) {}

    fn observe_latency(&self, _name: String, _value: f64) {}
}

// Custom Python exception for ЖАР errors
create_exception!(zhar_core, ZharException, pyo3::exceptions::PyException);
create_exception!(
    zhar_core,
    ZharMemoryException,
    pyo3::exceptions::PyMemoryError
);
create_exception!(
    zhar_core,
    ZharSyntaxException,
    pyo3::exceptions::PySyntaxError
);

type Dict<'py> = Bound<'py, PyDict>;

/// Convert Rust ZharError to Python exception
impl From<ZharError> for PyErr {
    fn from(err: ZharError) -> PyErr {
        match err {
            ZharError::Memory { message, .. } => {
                ZharMemoryException::new_err(format!("Памет: {}", message))
            }
            ZharError::Syntax { message, .. } => {
                ZharSyntaxException::new_err(format!("Синтакс: {}", message))
            }
            ZharError::Runtime { message, .. } => {
                ZharException::new_err(format!("Изпълнение: {}", message))
            }
            ZharError::Type { message, .. } => PyValueError::new_err(format!("Тип: {}", message)),
            ZharError::IO { message, .. } => PyRuntimeError::new_err(format!("В/И: {}", message)),
            ZharError::JIT { message, .. } => PyRuntimeError::new_err(format!("JIT: {}", message)),
            ZharError::Concurrency { message, .. } => {
                PyRuntimeError::new_err(format!("Паралелизъм: {}", message))
            }
            ZharError::FFI { message, .. } => PyRuntimeError::new_err(format!("FFI: {}", message)),
        }
    }
}

/// Enhanced Bulgarian keywords manager with Python bindings
#[pyclass(name = "BulgarianKeywords")]
pub struct PyBulgarianKeywords {
    inner: BulgarianKeywords,
}

#[pymethods]
impl PyBulgarianKeywords {
    #[new]
    fn new() -> Self {
        Self {
            inner: BulgarianKeywords::new(),
        }
    }

    /// Check if word is a Bulgarian keyword
    fn is_keyword(&self, word: &str) -> bool {
        self.inner.is_keyword(word)
    }

    /// Check if word is a Bulgarian operator
    fn is_operator(&self, word: &str) -> bool {
        self.inner.is_operator(word)
    }

    /// Get all Bulgarian keywords as a list
    fn get_keywords(&self) -> Vec<String> {
        self.inner.get_keywords()
    }

    /// Get all Bulgarian operators as a list
    fn get_operators(&self) -> Vec<String> {
        self.inner.get_operators()
    }

    /// Translate English keyword to Bulgarian
    fn translate_keyword(&self, english: &str) -> Option<String> {
        self.inner.translate_from_english(english)
    }

    /// Translate Bulgarian keyword to English
    fn translate_to_english(&self, bulgarian: &str) -> Option<String> {
        self.inner.translate_to_english(bulgarian)
    }

    /// Validate Bulgarian identifier
    fn is_valid_identifier(&self, name: &str) -> bool {
        self.inner.is_valid_identifier(name)
    }

    /// Get keyword information
    fn keyword_info(&self, keyword: &str) -> Option<Py<PyDict>> {
        if let Some(info) = self.inner.keyword_info(keyword) {
            Python::with_gil(|py| {
                let dict = PyDict::new_bound(py);
                dict.set_item("type", &info.keyword_type).ok();
                dict.set_item("description", &info.description).ok();
                dict.set_item("english", &info.english_equivalent).ok();
                Some(dict.unbind())
            })
        } else {
            None
        }
    }
}

/// Enhanced SIMD operations with Python interface
#[pyclass(name = "SIMDOperations")]
pub struct PySIMDOperations {
    inner: AdvancedSIMD,
}

#[pymethods]
impl PySIMDOperations {
    #[new]
    fn new() -> Self {
        Self {
            inner: AdvancedSIMD::new(),
        }
    }

    /// Check SIMD capabilities
    #[getter]
    fn capabilities(&self) -> HashMap<String, bool> {
        let mut caps = HashMap::new();
        caps.insert("avx2".to_string(), self.inner.avx2_available);
        caps.insert("avx512".to_string(), self.inner.avx512_available);
        caps.insert("sse4".to_string(), self.inner.sse4_available);
        caps
    }

    /// Vectorized addition
    fn vector_add(&self, a: Vec<f64>, b: Vec<f64>) -> PyResult<Vec<f64>> {
        if a.len() != b.len() {
            return Err(PyValueError::new_err(
                "Векторите трябва да имат еднаква дължина",
            ));
        }
        Ok(self.inner.vector_add_f64(&a, &b))
    }

    /// Vectorized multiplication
    fn vector_mul(&self, a: Vec<f64>, b: Vec<f64>) -> PyResult<Vec<f64>> {
        if a.len() != b.len() {
            return Err(PyValueError::new_err(
                "Векторите трябва да имат еднаква дължина",
            ));
        }
        Ok(self.inner.vector_mul_f64(&a, &b))
    }

    /// Dot product
    fn dot_product(&self, a: Vec<f64>, b: Vec<f64>) -> PyResult<f64> {
        if a.len() != b.len() {
            return Err(PyValueError::new_err(
                "Векторите трябва да имат еднаква дължина",
            ));
        }
        Ok(self.inner.dot_product_f64(&a, &b))
    }

    /// Benchmark SIMD performance
    fn benchmark(&self, size: usize, iterations: usize) -> PyResult<Py<PyDict>> {
        Python::with_gil(|py| {
            let dict = PyDict::new_bound(py);

            // Create test data
            let a: Vec<f64> = (0..size).map(|i| i as f64).collect();
            let b: Vec<f64> = (0..size).map(|i| (i * 2) as f64).collect();

            // Benchmark SIMD operations
            let start = Instant::now();
            for _ in 0..iterations {
                let _result = self.inner.vector_add_f64(&a, &b);
            }
            let simd_time = start.elapsed();

            // Benchmark scalar operations
            let start = Instant::now();
            for _ in 0..iterations {
                let _result: Vec<f64> = a.iter().zip(b.iter()).map(|(x, y)| x + y).collect();
            }
            let scalar_time = start.elapsed();

            let speedup = scalar_time.as_secs_f64() / simd_time.as_secs_f64();

            dict.set_item("size", size).ok();
            dict.set_item("iterations", iterations).ok();
            dict.set_item("simd_time_ms", simd_time.as_millis()).ok();
            dict.set_item("scalar_time_ms", scalar_time.as_millis())
                .ok();
            dict.set_item("speedup", speedup).ok();
            dict.set_item("simd_faster", speedup > 1.0).ok();

            Ok(dict.unbind())
        })
    }
}

/// Observability bridge (logging + metrics)
#[pyclass(name = "Observability")]
pub struct PyObservability {
    logger: Logger,
    metrics: MetricsService,
}

#[pymethods]
impl PyObservability {
    #[new]
    #[pyo3(signature = (level=None))]
    fn new(level: Option<&str>) -> Self {
        let log_level = level.and_then(LogLevel::from_str).unwrap_or(LogLevel::Info);
        Self {
            logger: Logger::with_level(log_level),
            metrics: MetricsService::new(),
        }
    }

    #[pyo3(signature = (level, message, context=None))]
    fn log<'py>(
        &self,
        _py: Python<'py>,
        level: &str,
        message: &str,
        context: Option<Dict<'py>>,
    ) -> PyResult<()> {
        let log_level = LogLevel::from_str(level).unwrap_or(LogLevel::Info);
        let mut entry = LogEntry::new(log_level, "observability", message);
        if let Some(ctx) = context {
            let ctx_repr = ctx.repr()?.extract::<String>()?;
            entry = entry.with_context(&ctx_repr);
        }
        self.logger.log(entry);
        Ok(())
    }

    fn inc_metric(&self, name: &str, value: f64) {
        self.metrics.inc_counter(name.to_string(), value);
    }

    fn observe_latency(&self, name: &str, seconds: f64) {
        self.metrics.observe_latency(name.to_string(), seconds);
    }
}

/// Advanced profiling data with Python interface
#[pyclass(name = "ProfileData")]
pub struct PyProfileData {
    inner: Arc<Mutex<ProfileData>>,
}

#[pymethods]
impl PyProfileData {
    #[new]
    fn new() -> Self {
        Self {
            inner: Arc::new(Mutex::new(ProfileData::new())),
        }
    }

    /// Record function call
    fn record_function_call(&self, name: String) -> PyResult<()> {
        match self.inner.lock() {
            Ok(mut profile) => {
                profile.record_function_call(name);
                Ok(())
            }
            Err(_) => Err(PyRuntimeError::new_err("Грешка при заключване на профила")),
        }
    }

    /// Get hot functions
    fn get_hot_functions(&self, limit: usize) -> PyResult<Vec<(String, u64)>> {
        match self.inner.lock() {
            Ok(profile) => Ok(profile.get_hot_functions(limit)),
            Err(_) => Err(PyRuntimeError::new_err("Грешка при заключване на профила")),
        }
    }

    /// Get statistics as dictionary
    fn get_stats(&self) -> PyResult<Py<PyDict>> {
        Python::with_gil(|py| match self.inner.lock() {
            Ok(profile) => {
                let dict = PyDict::new_bound(py);
                dict.set_item("total_functions", profile.function_calls.len())
                    .ok();
                dict.set_item("total_instructions", profile.instruction_counts.len())
                    .ok();
                dict.set_item("hot_paths", profile.hot_paths.len()).ok();

                let total_calls: u64 = profile.function_calls.values().sum();
                dict.set_item("total_calls", total_calls).ok();

                Ok(dict.unbind())
            }
            Err(_) => Err(PyRuntimeError::new_err("Грешка при заключване на профила")),
        })
    }

    /// Clear all profile data
    fn clear(&self) -> PyResult<()> {
        match self.inner.lock() {
            Ok(mut profile) => {
                *profile = ProfileData::new();
                Ok(())
            }
            Err(_) => Err(PyRuntimeError::new_err("Грешка при заключване на профила")),
        }
    }
}

/// Enhanced optimizer with Python interface
#[pyclass(name = "AdvancedOptimizer")]
pub struct PyAdvancedOptimizer {
    inner: AdvancedOptimizer,
}

#[pymethods]
impl PyAdvancedOptimizer {
    #[new]
    fn new() -> Self {
        Self {
            inner: AdvancedOptimizer::new(),
        }
    }

    /// Enable/disable optimizations
    fn set_enabled(&mut self, enabled: bool) {
        self.inner.set_enabled(enabled);
    }

    /// Check if optimizations are enabled
    #[getter]
    fn enabled(&self) -> bool {
        self.inner.is_enabled()
    }

    /// Get SIMD operations instance
    fn simd(&self) -> PySIMDOperations {
        PySIMDOperations {
            inner: self.inner.simd(),
        }
    }

    /// Get comprehensive statistics
    fn get_stats(&self) -> Py<PyDict> {
        Python::with_gil(|py| {
            let stats = self.inner.get_stats();
            let dict = PyDict::new_bound(py);

            for (key, value) in stats {
                dict.set_item(key, value).ok();
            }

            dict.unbind()
        })
    }

    /// Benchmark optimizer performance
    fn benchmark_performance(&self, iterations: usize) -> PyResult<Py<PyDict>> {
        Python::with_gil(|py| {
            let dict = PyDict::new_bound(py);

            // Test SIMD operations
            let simd = self.inner.simd();
            let test_data: Vec<f64> = (0..1000).map(|i| i as f64).collect();
            let test_data2: Vec<f64> = (0..1000).map(|i| (i * 2) as f64).collect();

            let start = Instant::now();
            for _ in 0..iterations {
                let _result = simd.vector_add_f64(&test_data, &test_data2);
            }
            let simd_time = start.elapsed();

            // Test memory allocation
            let memory_pool = self.inner.memory_pool();
            let start = Instant::now();
            for _ in 0..iterations {
                if let Ok(mut pool) = memory_pool.lock() {
                    let _ptr = pool.allocate(64);
                }
            }
            let memory_time = start.elapsed();

            dict.set_item("iterations", iterations).ok();
            dict.set_item("simd_time_us", simd_time.as_micros()).ok();
            dict.set_item("memory_time_us", memory_time.as_micros())
                .ok();
            dict.set_item("total_time_us", (simd_time + memory_time).as_micros())
                .ok();

            Ok(dict.unbind())
        })
    }
}

/// Async VM operations
#[pyclass(name = "AsyncVM")]
pub struct PyAsyncVM {
    runtime: Option<Runtime>,
}

#[pymethods]
impl PyAsyncVM {
    #[new]
    fn new() -> PyResult<Self> {
        match Runtime::new() {
            Ok(runtime) => Ok(Self {
                runtime: Some(runtime),
            }),
            Err(e) => Err(PyRuntimeError::new_err(format!(
                "Грешка при създаване на async runtime: {}",
                e
            ))),
        }
    }

    /// Execute async operation
    fn execute_async(&self, py: Python, operation: String) -> PyResult<String> {
        if let Some(ref runtime) = self.runtime {
            let result = py.allow_threads(|| {
                runtime.block_on(async {
                    // Simulate async work
                    tokio::time::sleep(Duration::from_millis(1)).await;
                    format!("Изпълнена async операция: {}", operation)
                })
            });
            Ok(result)
        } else {
            Err(PyRuntimeError::new_err("Async runtime не е инициализиран"))
        }
    }

    /// Check if async is available
    #[getter]
    fn async_available(&self) -> bool {
        self.runtime.is_some()
    }
}

/// Professional logger with Python interface
#[pyclass(name = "ZharLogger")]
pub struct PyZharLogger {
    inner: Logger,
}

#[pymethods]
impl PyZharLogger {
    #[new]
    #[pyo3(signature = (level=None))]
    fn new(level: Option<String>) -> Self {
        let log_level = match level.as_deref() {
            Some("debug") => crate::logging::LogLevel::Debug,
            Some("info") => crate::logging::LogLevel::Info,
            Some("warn") => crate::logging::LogLevel::Warn,
            Some("error") => crate::logging::LogLevel::Error,
            _ => crate::logging::LogLevel::Info,
        };

        Self {
            inner: Logger::with_level(log_level),
        }
    }

    /// Log debug message
    fn debug(&self, component: &str, message: &str) {
        self.inner.debug(component, message);
    }

    /// Log info message
    fn info(&self, component: &str, message: &str) {
        self.inner.info(component, message);
    }

    /// Log warning message
    fn warn(&self, component: &str, message: &str) {
        self.inner.warn(component, message);
    }

    /// Log error message
    fn error(&self, component: &str, message: &str) {
        self.inner.error(component, message);
    }

    /// Set log level
    fn set_level(&mut self, level: String) {
        let log_level = match level.as_str() {
            "debug" => crate::logging::LogLevel::Debug,
            "info" => crate::logging::LogLevel::Info,
            "warn" => crate::logging::LogLevel::Warn,
            "error" => crate::logging::LogLevel::Error,
            _ => return,
        };
        self.inner.set_level(log_level);
    }

    /// Get current log level
    #[getter]
    fn level(&self) -> String {
        format!("{:?}", self.inner.level()).to_lowercase()
    }
}

// Module-level functions

/// Create Bulgarian keywords instance
#[pyfunction]
fn create_bulgarian_keywords() -> PyBulgarianKeywords {
    PyBulgarianKeywords::new()
}

/// Create SIMD operations instance
#[pyfunction]
fn create_simd_operations() -> PySIMDOperations {
    PySIMDOperations::new()
}

/// Create advanced optimizer instance
#[pyfunction]
fn create_advanced_optimizer() -> PyAdvancedOptimizer {
    PyAdvancedOptimizer::new()
}

/// Create profile data instance
#[pyfunction]
fn create_profile_data() -> PyProfileData {
    PyProfileData::new()
}

/// Create async VM instance
#[pyfunction]
fn create_async_vm() -> PyResult<PyAsyncVM> {
    PyAsyncVM::new()
}

/// Create logger instance
#[pyfunction]
#[pyo3(signature = (level=None))]
fn create_logger(level: Option<String>) -> PyZharLogger {
    PyZharLogger::new(level)
}

/// Get version information
#[pyfunction]
fn version_info() -> Py<PyDict> {
    Python::with_gil(|py| {
        let dict = PyDict::new_bound(py);
        dict.set_item("version", "2.2.0").ok();
        dict.set_item("edition", "Professional").ok();
        dict.set_item(
            "features",
            vec![
                "SIMD",
                "JIT",
                "Async",
                "Bulgarian",
                "Profiling",
                "Memory Pools",
            ],
        )
        .ok();
        dict.set_item("target", std::env::consts::ARCH).ok();
        dict.set_item("build_timestamp", "2024-01-01T00:00:00Z")
            .ok(); // env!("VERGEN_BUILD_TIMESTAMP")
        dict.unbind()
    })
}

/// Comprehensive system info
#[pyfunction]
fn system_info() -> Py<PyDict> {
    Python::with_gil(|py| {
        let dict = PyDict::new_bound(py);

        // SIMD capabilities
        let simd = AdvancedSIMD::new();
        dict.set_item("simd_avx2", simd.avx2_available).ok();
        dict.set_item("simd_avx512", simd.avx512_available).ok();
        dict.set_item("simd_sse4", simd.sse4_available).ok();

        // System info
        dict.set_item("target_arch", std::env::consts::ARCH).ok();
        dict.set_item("target_os", std::env::consts::OS).ok();
        dict.set_item("target_family", std::env::consts::FAMILY)
            .ok();

        // Available features
        let mut features = Vec::new();
        #[cfg(feature = "simd")]
        features.push("SIMD");
        #[cfg(feature = "jit")]
        features.push("JIT");
        #[cfg(feature = "async")]
        features.push("Async");
        #[cfg(feature = "profiling")]
        features.push("Profiling");
        #[cfg(feature = "multi-core")]
        features.push("Multi-Core");
        #[cfg(feature = "bulgarian-full")]
        features.push("Bulgarian Full");

        dict.set_item("features", features).ok();

        dict.unbind()
    })
}

/// Benchmark full system performance
#[pyfunction]
#[pyo3(signature = (iterations=None))]
fn benchmark_system(iterations: Option<usize>) -> PyResult<Py<PyDict>> {
    let iterations = iterations.unwrap_or(10000);

    Python::with_gil(|py| {
        let dict = PyDict::new_bound(py);

        // Test SIMD
        let simd = AdvancedSIMD::new();
        let test_data: Vec<f64> = (0..1000).map(|i| i as f64).collect();
        let test_data2: Vec<f64> = (0..1000).map(|i| (i * 2) as f64).collect();

        let start = Instant::now();
        for _ in 0..iterations {
            let _result = simd.vector_add_f64(&test_data, &test_data2);
        }
        let simd_time = start.elapsed();

        // Test Bulgarian keywords
        let keywords = BulgarianKeywords::new();
        let start = Instant::now();
        for _ in 0..iterations {
            let _result = keywords.is_keyword("ако");
        }
        let keyword_time = start.elapsed();

        // Test memory allocation
        let optimizer = AdvancedOptimizer::new();
        let memory_pool = optimizer.memory_pool();
        let start = Instant::now();
        for i in 0..iterations {
            if let Ok(mut pool) = memory_pool.lock() {
                let _ptr = pool.allocate(64);
                if i % 1000 == 0 {
                    pool.reset();
                }
            }
        }
        let memory_time = start.elapsed();

        dict.set_item("iterations", iterations).ok();
        dict.set_item("simd_time_us", simd_time.as_micros()).ok();
        dict.set_item("keyword_time_us", keyword_time.as_micros())
            .ok();
        dict.set_item("memory_time_us", memory_time.as_micros())
            .ok();
        dict.set_item(
            "total_time_us",
            (simd_time + keyword_time + memory_time).as_micros(),
        )
        .ok();

        // Calculate operations per second
        let ops_per_sec =
            iterations as f64 / (simd_time + keyword_time + memory_time).as_secs_f64();
        dict.set_item("operations_per_second", ops_per_sec).ok();

        Ok(dict.unbind())
    })
}

/// Main Python module definition
#[cfg(feature = "python-bindings")]
#[pymodule]
fn zhar_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    // Add classes
    m.add_class::<PyBulgarianKeywords>()?;
    m.add_class::<PySIMDOperations>()?;
    m.add_class::<PyProfileData>()?;
    m.add_class::<PyAdvancedOptimizer>()?;
    m.add_class::<PyAsyncVM>()?;
    m.add_class::<PyZharLogger>()?;
    m.add_class::<PyObservability>()?;

    // Add exceptions
    m.add("ZharException", m.py().get_type_bound::<ZharException>())?;
    m.add(
        "ZharMemoryException",
        m.py().get_type_bound::<ZharMemoryException>(),
    )?;
    m.add(
        "ZharSyntaxException",
        m.py().get_type_bound::<ZharSyntaxException>(),
    )?;

    // Add functions
    m.add_function(wrap_pyfunction!(create_bulgarian_keywords, m)?)?;
    m.add_function(wrap_pyfunction!(create_simd_operations, m)?)?;
    m.add_function(wrap_pyfunction!(create_advanced_optimizer, m)?)?;
    m.add_function(wrap_pyfunction!(create_profile_data, m)?)?;
    m.add_function(wrap_pyfunction!(create_async_vm, m)?)?;
    m.add_function(wrap_pyfunction!(create_logger, m)?)?;
    m.add_function(wrap_pyfunction!(version_info, m)?)?;
    m.add_function(wrap_pyfunction!(system_info, m)?)?;
    m.add_function(wrap_pyfunction!(benchmark_system, m)?)?;

    // Add AOT compilation function (if available)
    #[cfg(all(feature = "jit", feature = "python-bindings"))]
    {
        use crate::aot_python::register_aot_module;
        register_aot_module(m)?;
    }

    // Add performance optimizations (if available)
    #[cfg(feature = "python-bindings")]
    {
        use crate::performance_python::register_performance_module;
        register_performance_module(m)?;
    }

    // Add no-GIL architecture (if available)
    #[cfg(feature = "python-bindings")]
    {
        use crate::no_gil_python::register_no_gil_module;
        register_no_gil_module(m)?;
    }

    // Ownership analyzer
    #[cfg(feature = "python-bindings")]
    {
        use crate::ownership_python::register_ownership_module;
        register_ownership_module(m)?;
    }

    // Execution modes
    #[cfg(feature = "python-bindings")]
    {
        use crate::execution_modes_python::register_execution_modes_module;
        register_execution_modes_module(m)?;
    }

    // Add version constants
    m.add("__version__", "2.2.0")?;
    m.add("__author__", "ЖАР Team")?;

    Ok(())
}
