//! Nice-errors (span/line/col) integrated with PyO3 for Python error reporting
//!
//! This module provides structured error reporting with span information
//! and Python integration via PyO3.

use pyo3::prelude::*;
use pyo3::types::PyDict;
use std::fmt;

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

/// Grammar error with span information
#[derive(Debug, Clone)]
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
        Self {
            message: message.to_string(),
            message_bg: message.to_string(), // TODO: Translate to Bulgarian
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

impl std::error::Error for GrammarError {}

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
    
    /// Add error
    pub fn add_error(&mut self, error: GrammarError) {
        self.errors.push(error);
    }
    
    /// Get errors as Python list
    pub fn get_errors(&self, py: Python) -> PyResult<Py<PyList>> {
        let list = PyList::empty(py);
        
        for error in &self.errors {
            let dict = PyDict::new(py);
            dict.set_item("message", error.message.clone())?;
            dict.set_item("message_bg", error.message_bg.clone())?;
            dict.set_item("error_type", error.error_type.to_string())?;
            dict.set_item("span", PyDict::new(py))?;
            if let Some(ref suggestion) = error.suggestion {
                dict.set_item("suggestion", suggestion.clone())?;
            }
            
            list.append(dict)?;
        }
        
        Ok(list.into())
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

