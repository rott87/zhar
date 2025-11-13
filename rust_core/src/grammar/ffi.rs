//! FFI points for lex/parse/optimizations/computations
//!
//! This module provides clear FFI points for Python integration.

use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};
use pyo3::Bound;
use crate::grammar::tokenizer::Tokenizer;

/// FFI tokenizer wrapper
#[pyclass]
pub struct FfiTokenizer {
    source: String,
}

#[pymethods]
impl FfiTokenizer {
    #[new]
    pub fn new(source: &str) -> Self {
        Self {
            source: source.to_string(),
        }
    }
    
    /// Tokenize source code
    pub fn tokenize<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyList>> {
        let mut tokenizer = Tokenizer::new(&self.source);
        let tokens = tokenizer.tokenize()
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(
                format!("Tokenization error: {}", e.message)
            ))?;
        
        let result = PyList::empty_bound(py);
        for token in tokens {
            let dict = PyDict::new_bound(py);
            dict.set_item("kind", format!("{:?}", token.kind))?;
            dict.set_item("value", token.value)?;
            let span_dict = PyDict::new_bound(py);
            span_dict.set_item("start_line", token.span.start_line)?;
            span_dict.set_item("start_column", token.span.start_column)?;
            span_dict.set_item("end_line", token.span.end_line)?;
            span_dict.set_item("end_column", token.span.end_column)?;
            dict.set_item("span", span_dict)?;
            result.append(dict)?;
        }
        
        Ok(result)
    }
}

/// FFI parser wrapper (simplified - full implementation requires token conversion)
#[pyclass]
pub struct FfiParser {
    // Parser state would go here
}

#[pymethods]
impl FfiParser {
    #[new]
    pub fn new(_tokens: PyObject) -> Self {
        // Placeholder - full implementation requires converting PyObject tokens to Rust tokens
        Self {}
    }
    
    /// Parse tokens into AST
    pub fn parse<'py>(&mut self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        // Placeholder implementation
        let dict = PyDict::new_bound(py);
        dict.set_item("kind", "Program")?;
        dict.set_item("children", PyList::empty_bound(py))?;
        Ok(dict)
    }
}

/// FFI optimizer wrapper
#[pyclass]
pub struct FfiOptimizer {
    // Optimizer state
}

#[pymethods]
impl FfiOptimizer {
    #[new]
    pub fn new() -> Self {
        Self {}
    }
    
    /// Optimize AST
    pub fn optimize(&mut self, _py: Python<'_>, ast: PyObject) -> PyResult<PyObject> {
        // Placeholder implementation - returns AST as-is
        Ok(ast)
    }
}

/// FFI computation wrapper
#[pyclass]
pub struct FfiComputation {
    // Computation state
}

#[pymethods]
impl FfiComputation {
    #[new]
    pub fn new() -> Self {
        Self {}
    }
    
    /// Execute computation (tokenize + parse + execute)
    pub fn execute<'py>(&mut self, py: Python<'py>, code: &str) -> PyResult<Bound<'py, PyDict>> {
        // Placeholder implementation
        // In full implementation, this would:
        // 1. Tokenize code
        // 2. Parse tokens
        // 3. Compile to bytecode
        // 4. Execute bytecode
        // 5. Return result
        
        let dict = PyDict::new_bound(py);
        dict.set_item("result", "computation_result")?;
        dict.set_item("code", code)?;
        Ok(dict)
    }
}

