/// Python integration for advanced optimizations
/// 
/// This module provides Python bindings for the advanced optimization features
/// using PyO3

use pyo3::prelude::*;
use crate::advanced_optimizations::*;
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

/// Python wrapper for AdvancedSIMD
#[pyclass]
pub struct PyAdvancedSIMD {
    simd: AdvancedSIMD,
}

#[pymethods]
impl PyAdvancedSIMD {
    #[new]
    fn new() -> Self {
        Self {
            simd: AdvancedSIMD::new(),
        }
    }

    /// Vector addition
    fn vector_add_f64(&self, a: Vec<f64>, b: Vec<f64>) -> PyResult<Vec<f64>> {
        Ok(self.simd.vector_add_f64(&a, &b))
    }

    /// Vector multiplication
    fn vector_mul_f64(&self, a: Vec<f64>, b: Vec<f64>) -> PyResult<Vec<f64>> {
        Ok(self.simd.vector_mul_f64(&a, &b))
    }

    /// Dot product
    fn dot_product_f64(&self, a: Vec<f64>, b: Vec<f64>) -> PyResult<f64> {
        Ok(self.simd.dot_product_f64(&a, &b))
    }

    /// Get SIMD capabilities
    fn get_capabilities(&self) -> HashMap<String, bool> {
        let mut caps = HashMap::new();
        caps.insert("avx2".to_string(), self.simd.avx2_available);
        caps.insert("avx512".to_string(), self.simd.avx512_available);
        caps.insert("sse4".to_string(), self.simd.sse4_available);
        caps
    }
}

/// Python wrapper for AdvancedOptimizer
#[pyclass]
pub struct PyAdvancedOptimizer {
    optimizer: Arc<Mutex<AdvancedOptimizer>>,
}

#[pymethods]
impl PyAdvancedOptimizer {
    #[new]
    fn new() -> Self {
        Self {
            optimizer: Arc::new(Mutex::new(AdvancedOptimizer::new())),
        }
    }

    /// Get statistics
    fn get_stats(&self) -> PyResult<HashMap<String, String>> {
        let optimizer = self.optimizer.lock().unwrap();
        Ok(optimizer.get_stats())
    }

    /// Enable/disable optimizations
    fn set_enabled(&self, enabled: bool) -> PyResult<()> {
        let mut optimizer = self.optimizer.lock().unwrap();
        optimizer.set_enabled(enabled);
        Ok(())
    }

    /// Get SIMD instance
    fn get_simd(&self) -> PyResult<PyAdvancedSIMD> {
        let optimizer = self.optimizer.lock().unwrap();
        Ok(PyAdvancedSIMD {
            simd: optimizer.simd().clone(),
        })
    }
}

/// Create advanced optimizer
#[pyfunction]
pub fn create_advanced_optimizer() -> PyResult<PyAdvancedOptimizer> {
    Ok(PyAdvancedOptimizer::new())
}

/// Create SIMD instance
#[pyfunction]
pub fn create_simd() -> PyResult<PyAdvancedSIMD> {
    Ok(PyAdvancedSIMD::new())
}

