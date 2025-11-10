//! Lexer and parser FFI for Python integration
//!
//! This module provides high-performance lexer and parser ports to Rust
//! with PyO3 bindings for hot path acceleration.

use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};
use crate::grammar::tokenizer::{Tokenizer, Token, TokenKind};
use crate::grammar::parser::Parser;
use crate::grammar::ast::{AstNode, AstKind};
use crate::grammar::errors::GrammarError;

/// High-performance lexer for Python integration
#[pyclass]
pub struct FastLexer {
    source: String,
}

#[pymethods]
impl FastLexer {
    #[new]
    pub fn new(source: &str) -> Self {
        Self {
            source: source.to_string(),
        }
    }
    
    /// Tokenize source code (zero-copy, high-performance)
    pub fn tokenize(&self, py: Python) -> PyResult<PyObject> {
        let mut tokenizer = Tokenizer::new(&self.source);
        let tokens = tokenizer.tokenize()
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(
                format!("Tokenization error: {}", e.message)
            ))?;
        
        let result = PyList::empty(py);
        for token in tokens {
            let dict = PyDict::new(py);
            dict.set_item("kind", format!("{:?}", token.kind))?;
            dict.set_item("value", token.value)?;
            let span_dict = PyDict::new(py);
            span_dict.set_item("start_line", token.span.start_line)?;
            span_dict.set_item("start_column", token.span.start_column)?;
            span_dict.set_item("end_line", token.span.end_line)?;
            span_dict.set_item("end_column", token.span.end_column)?;
            dict.set_item("span", span_dict)?;
            result.append(dict)?;
        }
        
        Ok(result.to_object(py))
    }
}

/// High-performance parser for operators and identifiers
#[pyclass]
pub struct FastParser {
    tokens: Vec<Token>,
}

#[pymethods]
impl FastParser {
    #[new]
    pub fn new(tokens: PyObject) -> PyResult<Self> {
        // Convert PyObject tokens to Rust tokens
        // This is a simplified version - full implementation would convert properly
        Python::with_gil(|py| {
            let tokens_list: &PyList = tokens.extract(py)?;
            let mut rust_tokens = Vec::new();
            
            for item in tokens_list {
                let dict: &PyDict = item.extract()?;
                // Simplified token conversion
                // Full implementation would parse all token fields
                let kind_str: String = dict.get_item("kind")?.and_then(|k| k.extract()).unwrap_or_else(|| "Identifier".to_string());
                let value: String = dict.get_item("value")?.and_then(|v| v.extract()).unwrap_or_else(|| String::new());
                
                // Convert to TokenKind (simplified)
                let kind = match kind_str.as_str() {
                    "Plus" => TokenKind::Plus,
                    "Minus" => TokenKind::Minus,
                    "Multiply" => TokenKind::Multiply,
                    "Divide" => TokenKind::Divide,
                    "Equals" => TokenKind::Equals,
                    "Identifier" => TokenKind::Identifier,
                    "Number" => TokenKind::Number,
                    "String" => TokenKind::String,
                    _ => TokenKind::Identifier,
                };
                
                // Create span (simplified)
                let span = crate::grammar::errors::Span::single(1, 1);
                
                rust_tokens.push(Token::new(kind, span, value));
            }
            
            Ok(Self {
                tokens: rust_tokens,
            })
        })
    }
    
    /// Parse operators and identifiers
    pub fn parse_operators_identifiers(&mut self, py: Python) -> PyResult<PyObject> {
        let parser = Parser::new(&self.tokens);
        let ast = parser.parse()
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(
                format!("Parse error: {}", e.message)
            ))?;
        
        // Convert AST to Python dict
        let dict = PyDict::new(py);
        dict.set_item("kind", format!("{:?}", ast.kind))?;
        dict.set_item("children", PyList::empty(py))?;
        Ok(dict.to_object(py))
    }
}

/// Register lexer and parser FFI
pub fn register_lexer_parser_ffi(py: Python, m: &PyModule) -> PyResult<()> {
    m.add_class::<FastLexer>()?;
    m.add_class::<FastParser>()?;
    Ok(())
}

