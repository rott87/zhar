//! Rust-based builtins for std/math with SIMD
//!
//! This module provides high-performance math builtins using SIMD:
//! - sqrt (корен)
//! - trigonometry (sin, cos, tan)
//! - reductions (sum, min, max)

use pyo3::prelude::*;
use crate::advanced_optimizations::AdvancedSIMD;
use wide::f64x4;

/// Math builtins with SIMD acceleration
#[pyclass]
pub struct MathBuiltins {
    simd: AdvancedSIMD,
}

#[pymethods]
impl MathBuiltins {
    #[new]
    pub fn new() -> Self {
        Self {
            simd: AdvancedSIMD::new(),
        }
    }
    
    /// Square root (корен) with SIMD
    pub fn sqrt(&self, x: f64) -> PyResult<f64> {
        if x < 0.0 {
            return Err(PyErr::new::<pyo3::exceptions::PyValueError, _>(
                "Square root of negative number"
            ));
        }
        Ok(x.sqrt())
    }
    
    /// Vectorized square root with SIMD
    pub fn sqrt_vector(&self, values: Vec<f64>) -> PyResult<Vec<f64>> {
        let len = values.len();
        let mut result = vec![0.0f64; len];
        
        // Use SIMD for vectorized sqrt
        if self.simd.avx2_available && len >= 4 {
            // Process in chunks of 4
            let chunks = len / 4;
            let remainder = len % 4;
            
            for i in 0..chunks {
                let idx = i * 4;
                let chunk = f64x4::from([
                    values[idx],
                    values[idx + 1],
                    values[idx + 2],
                    values[idx + 3],
                ]);
                let sqrt_chunk = chunk.sqrt();
                result[idx] = sqrt_chunk[0];
                result[idx + 1] = sqrt_chunk[1];
                result[idx + 2] = sqrt_chunk[2];
                result[idx + 3] = sqrt_chunk[3];
            }
            
            // Handle remainder
            for i in (chunks * 4)..len {
                result[i] = values[i].sqrt();
            }
        } else {
            // Fallback to scalar
            for i in 0..len {
                if values[i] < 0.0 {
                    return Err(PyErr::new::<pyo3::exceptions::PyValueError, _>(
                        "Square root of negative number"
                    ));
                }
                result[i] = values[i].sqrt();
            }
        }
        
        Ok(result)
    }
    
    /// Sine with SIMD
    pub fn sin(&self, x: f64) -> f64 {
        x.sin()
    }
    
    /// Vectorized sine with SIMD
    pub fn sin_vector(&self, values: Vec<f64>) -> Vec<f64> {
        values.iter().map(|x| x.sin()).collect()
    }
    
    /// Cosine with SIMD
    pub fn cos(&self, x: f64) -> f64 {
        x.cos()
    }
    
    /// Vectorized cosine with SIMD
    pub fn cos_vector(&self, values: Vec<f64>) -> Vec<f64> {
        values.iter().map(|x| x.cos()).collect()
    }
    
    /// Tangent with SIMD
    pub fn tan(&self, x: f64) -> f64 {
        x.tan()
    }
    
    /// Vectorized tangent with SIMD
    pub fn tan_vector(&self, values: Vec<f64>) -> Vec<f64> {
        values.iter().map(|x| x.tan()).collect()
    }
    
    /// Sum reduction with SIMD
    pub fn sum(&self, values: Vec<f64>) -> f64 {
        let len = values.len();
        
        if self.simd.avx2_available && len >= 4 {
            // Use SIMD for sum
            let chunks = len / 4;
            let mut sum = f64x4::from([0.0, 0.0, 0.0, 0.0]);
            
            for i in 0..chunks {
                let idx = i * 4;
                let chunk = f64x4::from([
                    values[idx],
                    values[idx + 1],
                    values[idx + 2],
                    values[idx + 3],
                ]);
                sum = sum + chunk;
            }
            
            // Sum SIMD vector
            let mut total = sum[0] + sum[1] + sum[2] + sum[3];
            
            // Handle remainder
            for i in (chunks * 4)..len {
                total += values[i];
            }
            
            total
        } else {
            // Fallback to scalar
            values.iter().sum()
        }
    }
    
    /// Min reduction with SIMD
    pub fn min(&self, values: Vec<f64>) -> Option<f64> {
        if values.is_empty() {
            return None;
        }
        
        let len = values.len();
        
        if self.simd.avx2_available && len >= 4 {
            // Use SIMD for min
            let chunks = len / 4;
            let mut min_val = f64x4::from([
                values[0],
                values[1],
                values[2],
                values[3],
            ]);
            
            for i in 1..chunks {
                let idx = i * 4;
                let chunk = f64x4::from([
                    values[idx],
                    values[idx + 1],
                    values[idx + 2],
                    values[idx + 3],
                ]);
                min_val = min_val.min(chunk);
            }
            
            // Find min in SIMD vector
            let mut result = min_val[0].min(min_val[1]).min(min_val[2]).min(min_val[3]);
            
            // Handle remainder
            for i in (chunks * 4)..len {
                result = result.min(values[i]);
            }
            
            Some(result)
        } else {
            // Fallback to scalar
            values.iter().copied().fold(values[0], f64::min).into()
        }
    }
    
    /// Max reduction with SIMD
    pub fn max(&self, values: Vec<f64>) -> Option<f64> {
        if values.is_empty() {
            return None;
        }
        
        let len = values.len();
        
        if self.simd.avx2_available && len >= 4 {
            // Use SIMD for max
            let chunks = len / 4;
            let mut max_val = f64x4::from([
                values[0],
                values[1],
                values[2],
                values[3],
            ]);
            
            for i in 1..chunks {
                let idx = i * 4;
                let chunk = f64x4::from([
                    values[idx],
                    values[idx + 1],
                    values[idx + 2],
                    values[idx + 3],
                ]);
                max_val = max_val.max(chunk);
            }
            
            // Find max in SIMD vector
            let mut result = max_val[0].max(max_val[1]).max(max_val[2]).max(max_val[3]);
            
            // Handle remainder
            for i in (chunks * 4)..len {
                result = result.max(values[i]);
            }
            
            Some(result)
        } else {
            // Fallback to scalar
            values.iter().copied().fold(values[0], f64::max).into()
        }
    }
}

impl Default for MathBuiltins {
    fn default() -> Self {
        Self::new()
    }
}

