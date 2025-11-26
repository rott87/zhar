//! Python bindings за Execution Modes

#[cfg(feature = "python-bindings")]
use pyo3::prelude::*;
#[cfg(feature = "python-bindings")]
use crate::execution_modes;

#[cfg(feature = "python-bindings")]
#[pyclass(eq, eq_int)]
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum ExecutionMode {
    Safe,
    Performance,
    System,
}

#[cfg(feature = "python-bindings")]
#[pymethods]
impl ExecutionMode {
    #[new]
    pub fn new(mode: &str) -> PyResult<Self> {
        match mode.to_lowercase().as_str() {
            "safe" => Ok(ExecutionMode::Safe),
            "performance" => Ok(ExecutionMode::Performance),
            "system" => Ok(ExecutionMode::System),
            _ => Err(PyErr::new::<pyo3::exceptions::PyValueError, _>(
                format!("Невалиден режим: {}. Валидни режими: safe, performance, system", mode)
            )),
        }
    }

    pub fn name(&self) -> &'static str {
        match self {
            ExecutionMode::Safe => "safe",
            ExecutionMode::Performance => "performance",
            ExecutionMode::System => "system",
        }
    }

    pub fn description(&self) -> &'static str {
        match self {
            ExecutionMode::Safe => "Безопасен режим - строги проверки, по-бавен, за прототипиране",
            ExecutionMode::Performance => "Производителен режим - агресивни оптимизации, по-малко проверки, по-бърз",
            ExecutionMode::System => "Системен режим - почти чист Rust/C++ performance, без GC, RAII/ownership",
        }
    }

    pub fn __repr__(&self) -> String {
        format!("ExecutionMode.{}", self.name())
    }
}

#[cfg(feature = "python-bindings")]
#[pyclass]
pub struct ExecutionModeConfig {
    inner: execution_modes::ExecutionModeConfig,
}

#[cfg(feature = "python-bindings")]
#[pymethods]
impl ExecutionModeConfig {
    #[staticmethod]
    pub fn safe() -> Self {
        Self {
            inner: execution_modes::ExecutionModeConfig::safe(),
        }
    }

    #[staticmethod]
    pub fn performance() -> Self {
        Self {
            inner: execution_modes::ExecutionModeConfig::performance(),
        }
    }

    #[staticmethod]
    pub fn system() -> Self {
        Self {
            inner: execution_modes::ExecutionModeConfig::system(),
        }
    }

    #[getter]
    pub fn mode(&self) -> ExecutionMode {
        match self.inner.mode {
            execution_modes::ExecutionMode::Safe => ExecutionMode::Safe,
            execution_modes::ExecutionMode::Performance => ExecutionMode::Performance,
            execution_modes::ExecutionMode::System => ExecutionMode::System,
        }
    }

    #[getter]
    pub fn strict_type_checks(&self) -> bool {
        self.inner.strict_type_checks
    }

    #[getter]
    pub fn bounds_checking(&self) -> bool {
        self.inner.bounds_checking
    }

    #[getter]
    pub fn null_pointer_checks(&self) -> bool {
        self.inner.null_pointer_checks
    }

    #[getter]
    pub fn overflow_checks(&self) -> bool {
        self.inner.overflow_checks
    }

    #[getter]
    pub fn enable_optimizations(&self) -> bool {
        self.inner.enable_optimizations
    }

    #[getter]
    pub fn aggressive_optimizations(&self) -> bool {
        self.inner.aggressive_optimizations
    }

    #[getter]
    pub fn enable_gc(&self) -> bool {
        self.inner.enable_gc
    }

    #[getter]
    pub fn use_raii(&self) -> bool {
        self.inner.use_raii
    }

    #[getter]
    pub fn use_ownership(&self) -> bool {
        self.inner.use_ownership
    }
}

#[cfg(feature = "python-bindings")]
#[pyclass]
pub struct ExecutionModeManager {
    inner: execution_modes::ExecutionModeManager,
}

#[cfg(feature = "python-bindings")]
#[pymethods]
impl ExecutionModeManager {
    #[new]
    pub fn new(mode: ExecutionMode) -> Self {
        let rust_mode = match mode {
            ExecutionMode::Safe => execution_modes::ExecutionMode::Safe,
            ExecutionMode::Performance => execution_modes::ExecutionMode::Performance,
            ExecutionMode::System => execution_modes::ExecutionMode::System,
        };
        Self {
            inner: execution_modes::ExecutionModeManager::new(rust_mode),
        }
    }

    pub fn set_mode(&mut self, mode: ExecutionMode) {
        let rust_mode = match mode {
            ExecutionMode::Safe => execution_modes::ExecutionMode::Safe,
            ExecutionMode::Performance => execution_modes::ExecutionMode::Performance,
            ExecutionMode::System => execution_modes::ExecutionMode::System,
        };
        self.inner.set_mode(rust_mode);
    }

    pub fn strict_type_checks(&self) -> bool {
        self.inner.strict_type_checks()
    }

    pub fn bounds_checking(&self) -> bool {
        self.inner.bounds_checking()
    }

    pub fn null_pointer_checks(&self) -> bool {
        self.inner.null_pointer_checks()
    }

    pub fn overflow_checks(&self) -> bool {
        self.inner.overflow_checks()
    }

    pub fn optimizations_enabled(&self) -> bool {
        self.inner.optimizations_enabled()
    }

    pub fn aggressive_optimizations(&self) -> bool {
        self.inner.aggressive_optimizations()
    }

    pub fn gc_enabled(&self) -> bool {
        self.inner.gc_enabled()
    }

    pub fn use_raii(&self) -> bool {
        self.inner.use_raii()
    }

    pub fn use_ownership(&self) -> bool {
        self.inner.use_ownership()
    }
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn demonstrate_execution_modes() -> PyResult<String> {
    match execution_modes::demonstrate_execution_modes() {
        Ok(_) => Ok("Execution modes demonstrated successfully".to_string()),
        Err(e) => Err(PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
            format!("Error: {}", e)
        )),
    }
}

#[cfg(feature = "python-bindings")]
pub fn register_execution_modes_module(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<ExecutionMode>()?;
    m.add_class::<ExecutionModeConfig>()?;
    m.add_class::<ExecutionModeManager>()?;
    m.add_function(wrap_pyfunction!(demonstrate_execution_modes, m)?)?;
    Ok(())
}

