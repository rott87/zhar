//! Nice-errors (span/line/col) integrated with PyO3 for Python error reporting
//!
//! This module provides structured error reporting with span information
//! and Python integration via PyO3.

use std::fmt;

use pyo3::prelude::*;
use pyo3::exceptions::PyValueError;
use pyo3::types::{PyDict, PyList};
use pyo3::Bound;

use thiserror::Error;

/// Source code span (line/column range)
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Span {
    pub start_line: usize,
    pub start_column: usize,
    pub end_line: usize,
    pub end_column: usize,
}

impl Span {
    /// Create new span
    #[inline]
    pub fn new(start_line: usize, start_column: usize, end_line: usize, end_column: usize) -> Self {
        Self {
            start_line,
            start_column,
            end_line,
            end_column,
        }
    }
    
    /// Create single-position span
    #[inline]
    pub fn single(line: usize, column: usize) -> Self {
        Self {
            start_line: line,
            start_column: column,
            end_line: line,
            end_column: column,
        }
    }
    
    /// Format span for display
    pub fn format(&self) -> String {
        if self.start_line == self.end_line {
            if self.start_column == self.end_column {
                format!("{}:{}", self.start_line, self.start_column)
            } else {
                format!("{}:{}-{}", self.start_line, self.start_column, self.end_column)
            }
        } else {
            format!(
                "{}:{} - {}:{}",
                self.start_line, self.start_column, self.end_line, self.end_column
            )
        }
    }
}

impl fmt::Display for Span {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.format())
    }
}

/// Grammar error with span information
#[derive(Debug, Clone, Error)]
#[error("{message_bg} @ {span}")]
pub struct GrammarError {
    pub message: String,
    pub message_bg: String,
    pub span: Span,
    pub error_type: ErrorType,
    pub suggestion: Option<String>,
}

/// Error type enumeration
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ErrorType {
    UnexpectedChar,
    UnterminatedString,
    UnexpectedToken,
    ExpectedToken,
    SyntaxError,
    ParseError,
}

impl GrammarError {
    /// Create unexpected character error
    #[inline]
    pub fn unexpected_char(ch: char, span: Span) -> Self {
        Self {
            message: format!("Unexpected character: '{}'", ch),
            message_bg: format!("Неочакван символ: '{}'", ch),
            span,
            error_type: ErrorType::UnexpectedChar,
            suggestion: None,
        }
    }
    
    /// Create unterminated string error
    #[inline]
    pub fn unterminated_string(span: Span) -> Self {
        Self {
            message: "Unterminated string literal".to_string(),
            message_bg: "Незавършен низов литерал".to_string(),
            span,
            error_type: ErrorType::UnterminatedString,
            suggestion: Some("Add closing quote \"".to_string()),
        }
    }
    
    /// Create unterminated comment error
    #[inline]
    pub fn unterminated_comment(span: Span) -> Self {
        Self {
            message: "Unterminated block comment".to_string(),
            message_bg: "Незавършен блоков коментар".to_string(),
            span,
            error_type: ErrorType::UnterminatedString,
            suggestion: Some("Add closing *)".to_string()),
        }
    }
    
    /// Create unexpected token error
    #[inline]
    pub fn unexpected_token(expected: &str, found: &str, span: Span) -> Self {
        Self {
            message: format!("Unexpected token: expected '{}', found '{}'", expected, found),
            message_bg: format!("Неочакван токен: очаквано '{}', намерено '{}'", expected, found),
            span,
            error_type: ErrorType::UnexpectedToken,
            suggestion: None,
        }
    }
    
    /// Create expected token error
    #[inline]
    pub fn expected_token(expected: &str, span: Span) -> Self {
        Self {
            message: format!("Expected token: '{}'", expected),
            message_bg: format!("Очакван токен: '{}'", expected),
            span,
            error_type: ErrorType::ExpectedToken,
            suggestion: None,
        }
    }
    
    /// Create syntax error
    #[inline]
    pub fn syntax_error(message: &str, span: Span) -> Self {
        // Забележка: Българският превод ще бъде добавен в бъдеща версия
        // Планирано за v2.3.0: автоматичен превод на error съобщения
        Self {
            message: message.to_string(),
            message_bg: message.to_string(),
            span,
            error_type: ErrorType::SyntaxError,
            suggestion: None,
        }
    }
    
    /// Format error for display
    pub fn format(&self) -> String {
        let location = self.span.format();
        let mut result = format!("{}: {}: {}", location, self.error_type, self.message);
        
        if let Some(ref suggestion) = self.suggestion {
            result.push_str(&format!("\n  💡 Suggestion: {}", suggestion));
        }
        
        result
    }
    
    /// Format error in Bulgarian
    pub fn format_bg(&self) -> String {
        let location = self.span.format();
        let mut result = format!("{}: {}: {}", location, self.error_type, self.message_bg);
        
        if let Some(ref suggestion) = self.suggestion {
            result.push_str(&format!("\n  💡 Препоръка: {}", suggestion));
        }
        
        result
    }
}

impl fmt::Display for ErrorType {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ErrorType::UnexpectedChar => write!(f, "UNEXPECTED_CHAR"),
            ErrorType::UnterminatedString => write!(f, "UNTERMINATED_STRING"),
            ErrorType::UnexpectedToken => write!(f, "UNEXPECTED_TOKEN"),
            ErrorType::ExpectedToken => write!(f, "EXPECTED_TOKEN"),
            ErrorType::SyntaxError => write!(f, "SYNTAX_ERROR"),
            ErrorType::ParseError => write!(f, "PARSE_ERROR"),
        }
    }
}

// Error trait is automatically implemented by #[derive(Error)]

/// Convert GrammarError to PyErr for automatic error handling in PyO3 methods
impl From<GrammarError> for PyErr {
    fn from(e: GrammarError) -> Self {
        PyValueError::new_err(e.to_string())
    }
}

impl GrammarError {
    /// Convert error to Python dictionary
    pub fn to_pydict<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        let dict = PyDict::new_bound(py);
        dict.set_item("message", self.message.clone())?;
        dict.set_item("message_bg", self.message_bg.clone())?;
        dict.set_item("error_type", format!("{:?}", self.error_type))?;
        
        let span_dict = PyDict::new_bound(py);
        span_dict.set_item("start_line", self.span.start_line)?;
        span_dict.set_item("start_column", self.span.start_column)?;
        span_dict.set_item("end_line", self.span.end_line)?;
        span_dict.set_item("end_column", self.span.end_column)?;
        dict.set_item("span", span_dict)?;
        
        if let Some(ref suggestion) = self.suggestion {
            dict.set_item("suggestion", suggestion.clone())?;
        }
        
        Ok(dict)
    }

    /// Convert error to Python list (containing error message)
    pub fn to_pylist<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyList>> {
        let list = PyList::empty_bound(py);
        list.append(self.to_string())?;
        Ok(list)
    }
}

/// Error reporter for Python integration
#[pyclass]
pub struct ErrorReporter {
    errors: Vec<GrammarError>,
}

#[pymethods]
impl ErrorReporter {
    #[new]
    pub fn new() -> Self {
        Self {
            errors: Vec::new(),
        }
    }
    
    /// Add error from individual components
    #[pyo3(signature = (message, message_bg, start_line, start_column, end_line, end_column, error_type, suggestion=None))]
    pub fn add_error(
        &mut self,
        message: String,
        message_bg: String,
        start_line: usize,
        start_column: usize,
        end_line: usize,
        end_column: usize,
        error_type: String,
        suggestion: Option<String>,
    ) {
        let span = Span::new(start_line, start_column, end_line, end_column);
        let error_type_enum = match error_type.as_str() {
            "UnexpectedChar" => ErrorType::UnexpectedChar,
            "UnterminatedString" => ErrorType::UnterminatedString,
            "UnexpectedToken" => ErrorType::UnexpectedToken,
            "ExpectedToken" => ErrorType::ExpectedToken,
            "SyntaxError" => ErrorType::SyntaxError,
            "ParseError" => ErrorType::ParseError,
            _ => ErrorType::SyntaxError,
        };
        
        let error = GrammarError {
            message,
            message_bg,
            span,
            error_type: error_type_enum,
            suggestion,
        };
        
        self.errors.push(error);
    }
    
    /// Get errors as Python list
    pub fn get_errors<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyList>> {
        let list = PyList::empty_bound(py);
        
        for error in &self.errors {
            let dict = PyDict::new_bound(py);
            dict.set_item("message", error.message.clone())?;
            dict.set_item("message_bg", error.message_bg.clone())?;
            dict.set_item("error_type", error.error_type.to_string())?;
            
            let span_dict = PyDict::new_bound(py);
            span_dict.set_item("start_line", error.span.start_line)?;
            span_dict.set_item("start_column", error.span.start_column)?;
            span_dict.set_item("end_line", error.span.end_line)?;
            span_dict.set_item("end_column", error.span.end_column)?;
            dict.set_item("span", span_dict)?;
            
            if let Some(ref suggestion) = error.suggestion {
                dict.set_item("suggestion", suggestion.clone())?;
            }
            
            list.append(dict)?;
        }
        
        Ok(list)
    }
    
    /// Format all errors
    pub fn format_all(&self) -> String {
        self.errors
            .iter()
            .map(|e| e.format())
            .collect::<Vec<_>>()
            .join("\n")
    }
    
    /// Format all errors in Bulgarian
    pub fn format_all_bg(&self) -> String {
        self.errors
            .iter()
            .map(|e| e.format_bg())
            .collect::<Vec<_>>()
            .join("\n")
    }
    
    /// Check if has errors
    pub fn has_errors(&self) -> bool {
        !self.errors.is_empty()
    }
    
    /// Get error count
    pub fn error_count(&self) -> usize {
        self.errors.len()
    }
}

