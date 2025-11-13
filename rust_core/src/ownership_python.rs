//! Python bindings за Ownership Analyzer

#[cfg(feature = "python-bindings")]
use pyo3::prelude::*;
#[cfg(feature = "python-bindings")]
use crate::ownership_analyzer;

#[cfg(feature = "python-bindings")]
#[pyclass]
pub struct OwnershipStats {
    owned_values: usize,
    borrowed_values: usize,
    arc_usage: usize,
    rc_usage: usize,
    clones: usize,
    moves: usize,
}

#[cfg(feature = "python-bindings")]
#[pymethods]
impl OwnershipStats {
    #[new]
    pub fn new(
        owned_values: usize,
        borrowed_values: usize,
        arc_usage: usize,
        rc_usage: usize,
        clones: usize,
        moves: usize,
    ) -> Self {
        Self {
            owned_values,
            borrowed_values,
            arc_usage,
            rc_usage,
            clones,
            moves,
        }
    }

    #[getter]
    pub fn owned_values(&self) -> usize {
        self.owned_values
    }

    #[getter]
    pub fn borrowed_values(&self) -> usize {
        self.borrowed_values
    }

    #[getter]
    pub fn arc_usage(&self) -> usize {
        self.arc_usage
    }

    #[getter]
    pub fn rc_usage(&self) -> usize {
        self.rc_usage
    }

    #[getter]
    pub fn clones(&self) -> usize {
        self.clones
    }

    #[getter]
    pub fn moves(&self) -> usize {
        self.moves
    }

    pub fn __repr__(&self) -> String {
        format!(
            "OwnershipStats(owned={}, borrowed={}, arc={}, rc={}, clones={}, moves={})",
            self.owned_values,
            self.borrowed_values,
            self.arc_usage,
            self.rc_usage,
            self.clones,
            self.moves
        )
    }
}

#[cfg(feature = "python-bindings")]
#[pyclass]
pub struct OwnershipAnalyzer {
    analyzer: ownership_analyzer::OwnershipAnalyzer,
}

#[cfg(feature = "python-bindings")]
#[pymethods]
impl OwnershipAnalyzer {
    #[new]
    pub fn new() -> Self {
        Self {
            analyzer: ownership_analyzer::OwnershipAnalyzer::new(),
        }
    }

    /// Анализира ownership използването
    pub fn analyze(&mut self) -> PyResult<OwnershipStats> {
        let stats = self.analyzer.analyze()
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
                format!("Analysis error: {}", e)
            ))?;
        
        Ok(OwnershipStats::new(
            stats.owned_values,
            stats.borrowed_values,
            stats.arc_usage,
            stats.rc_usage,
            stats.clones,
            stats.moves,
        ))
    }

    /// Връща препоръките
    pub fn get_recommendations(&self) -> Vec<String> {
        self.analyzer.get_recommendations().to_vec()
    }

    /// Връща статистиките
    pub fn get_stats(&self) -> OwnershipStats {
        let stats = self.analyzer.get_stats();
        OwnershipStats::new(
            stats.owned_values,
            stats.borrowed_values,
            stats.arc_usage,
            stats.rc_usage,
            stats.clones,
            stats.moves,
        )
    }
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn check_ownership_optimality() -> PyResult<bool> {
    ownership_analyzer::check_ownership_optimality()
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
            format!("Check error: {}", e)
        ))
}

#[cfg(feature = "python-bindings")]
#[pyfunction]
pub fn demonstrate_ownership_analysis() -> PyResult<String> {
    match ownership_analyzer::demonstrate_ownership_analysis() {
        Ok(_) => Ok("Ownership analysis demonstrated successfully".to_string()),
        Err(e) => Err(PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
            format!("Error: {}", e)
        )),
    }
}

#[cfg(feature = "python-bindings")]
pub fn register_ownership_module(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<OwnershipStats>()?;
    m.add_class::<OwnershipAnalyzer>()?;
    m.add_function(wrap_pyfunction!(check_ownership_optimality, m)?)?;
    m.add_function(wrap_pyfunction!(demonstrate_ownership_analysis, m)?)?;
    Ok(())
}

