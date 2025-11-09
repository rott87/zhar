//! Professional Error Handling System for ЖАР Rust Core
//!
//! This module provides a comprehensive, type-safe error handling system
//! following Rust best practices with proper error propagation and context.

use std::fmt;
use pyo3::prelude::*;
use pyo3::exceptions::PyRuntimeError;

/// Main error type for ЖАР Rust Core
///
/// This enum represents all possible errors that can occur in the core,
/// with detailed context and proper error chaining support.
#[derive(Debug, Clone)]
pub enum ZharError {
    /// Memory allocation or management errors
    Memory {
        message: String,
        context: Option<String>,
    },
    /// Runtime execution errors
    Runtime {
        message: String,
        context: Option<String>,
        line: Option<usize>,
        column: Option<usize>,
    },
    /// Compilation or parsing errors
    Compilation {
        message: String,
        context: Option<String>,
        source: Option<String>,
    },
    /// Type checking or validation errors
    Type {
        message: String,
        expected: Option<String>,
        actual: Option<String>,
    },
    /// I/O errors (file, network, etc.)
    Io {
        message: String,
        path: Option<String>,
    },
    /// Security or permission errors
    Security {
        message: String,
        operation: Option<String>,
    },
    /// Internal errors (should not occur in normal operation)
    Internal {
        message: String,
        component: Option<String>,
    },
}

impl ZharError {
    /// Create a new memory error
    pub fn memory<S: Into<String>>(msg: S) -> Self {
        ZharError::Memory {
            message: msg.into(),
            context: None,
        }
    }

    /// Create a new memory error with context
    pub fn memory_with_context<S1: Into<String>, S2: Into<String>>(msg: S1, ctx: S2) -> Self {
        ZharError::Memory {
            message: msg.into(),
            context: Some(ctx.into()),
        }
    }

    /// Create a new runtime error
    pub fn runtime<S: Into<String>>(msg: S) -> Self {
        ZharError::Runtime {
            message: msg.into(),
            context: None,
            line: None,
            column: None,
        }
    }

    /// Create a new runtime error with position
    pub fn runtime_with_position<S: Into<String>>(
        msg: S,
        line: usize,
        column: usize,
    ) -> Self {
        ZharError::Runtime {
            message: msg.into(),
            context: None,
            line: Some(line),
            column: Some(column),
        }
    }

    /// Create a new compilation error
    pub fn compilation<S: Into<String>>(msg: S) -> Self {
        ZharError::Compilation {
            message: msg.into(),
            context: None,
            source: None,
        }
    }

    /// Create a new type error
    pub fn type_error<S1: Into<String>, S2: Into<String>, S3: Into<String>>(
        msg: S1,
        expected: S2,
        actual: S3,
    ) -> Self {
        ZharError::Type {
            message: msg.into(),
            expected: Some(expected.into()),
            actual: Some(actual.into()),
        }
    }

    /// Get error message
    pub fn message(&self) -> &str {
        match self {
            ZharError::Memory { message, .. }
            | ZharError::Runtime { message, .. }
            | ZharError::Compilation { message, .. }
            | ZharError::Type { message, .. }
            | ZharError::Io { message, .. }
            | ZharError::Security { message, .. }
            | ZharError::Internal { message, .. } => message,
        }
    }

    /// Get error category
    pub fn category(&self) -> &'static str {
        match self {
            ZharError::Memory { .. } => "Memory",
            ZharError::Runtime { .. } => "Runtime",
            ZharError::Compilation { .. } => "Compilation",
            ZharError::Type { .. } => "Type",
            ZharError::Io { .. } => "IO",
            ZharError::Security { .. } => "Security",
            ZharError::Internal { .. } => "Internal",
        }
    }
}

impl fmt::Display for ZharError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ZharError::Memory { message, context } => {
                write!(f, "Memory Error: {}", message)?;
                if let Some(ctx) = context {
                    write!(f, " (Context: {})", ctx)?;
                }
            }
            ZharError::Runtime {
                message,
                context,
                line,
                column,
            } => {
                write!(f, "Runtime Error: {}", message)?;
                if let Some(line) = line {
                    write!(f, " at line {}", line)?;
                    if let Some(col) = column {
                        write!(f, ", column {}", col)?;
                    }
                }
                if let Some(ctx) = context {
                    write!(f, " (Context: {})", ctx)?;
                }
            }
            ZharError::Compilation {
                message,
                context,
                source,
            } => {
                write!(f, "Compilation Error: {}", message)?;
                if let Some(ctx) = context {
                    write!(f, " (Context: {})", ctx)?;
                }
                if let Some(src) = source {
                    write!(f, " (Source: {})", src)?;
                }
            }
            ZharError::Type {
                message,
                expected,
                actual,
            } => {
                write!(f, "Type Error: {}", message)?;
                if let Some(exp) = expected {
                    write!(f, " (Expected: {})", exp)?;
                }
                if let Some(act) = actual {
                    write!(f, " (Actual: {})", act)?;
                }
            }
            ZharError::Io { message, path } => {
                write!(f, "IO Error: {}", message)?;
                if let Some(p) = path {
                    write!(f, " (Path: {})", p)?;
                }
            }
            ZharError::Security { message, operation } => {
                write!(f, "Security Error: {}", message)?;
                if let Some(op) = operation {
                    write!(f, " (Operation: {})", op)?;
                }
            }
            ZharError::Internal { message, component } => {
                write!(f, "Internal Error: {}", message)?;
                if let Some(comp) = component {
                    write!(f, " (Component: {})", comp)?;
                }
            }
        }
        Ok(())
    }
}

impl std::error::Error for ZharError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        None
    }
}

/// Result type alias for ЖАР operations
pub type ZharResult<T> = Result<T, ZharError>;

/// Convert ZharError to Python exception
impl From<ZharError> for PyErr {
    fn from(err: ZharError) -> Self {
        PyRuntimeError::new_err(format!("{}", err))
    }
}

/// Helper macro for creating errors with context
#[macro_export]
macro_rules! zhar_error {
    (memory, $msg:expr) => {
        $crate::error::ZharError::memory($msg)
    };
    (memory, $msg:expr, $ctx:expr) => {
        $crate::error::ZharError::memory_with_context($msg, $ctx)
    };
    (runtime, $msg:expr) => {
        $crate::error::ZharError::runtime($msg)
    };
    (runtime, $msg:expr, $line:expr, $col:expr) => {
        $crate::error::ZharError::runtime_with_position($msg, $line, $col)
    };
    (compilation, $msg:expr) => {
        $crate::error::ZharError::compilation($msg)
    };
    (type, $msg:expr, $exp:expr, $act:expr) => {
        $crate::error::ZharError::type_error($msg, $exp, $act)
    };
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_error_creation() {
        let err = ZharError::memory("Test memory error");
        assert_eq!(err.message(), "Test memory error");
        assert_eq!(err.category(), "Memory");
    }

    #[test]
    fn test_runtime_error_with_position() {
        let err = ZharError::runtime_with_position("Test runtime error", 10, 5);
        assert_eq!(err.message(), "Test runtime error");
        assert_eq!(err.category(), "Runtime");
    }

    #[test]
    fn test_type_error() {
        let err = ZharError::type_error("Type mismatch", "int", "string");
        assert_eq!(err.message(), "Type mismatch");
        assert_eq!(err.category(), "Type");
    }

    #[test]
    fn test_error_display() {
        let err = ZharError::memory("Test error");
        let display = format!("{}", err);
        assert!(display.contains("Memory Error"));
        assert!(display.contains("Test error"));
    }
}

/// Python bindings for error handling
#[pyclass]
pub struct PyZharError {
    error: ZharError,
}

#[pymethods]
impl PyZharError {
    #[new]
    fn new(message: String, category: String) -> Self {
        let error = match category.as_str() {
            "Memory" => ZharError::memory(message),
            "Runtime" => ZharError::runtime(message),
            "Compilation" => ZharError::compilation(message),
            _ => ZharError::Internal {
                message,
                component: Some(category),
            },
        };
        Self { error }
    }

    /// Get error message
    fn message(&self) -> String {
        self.error.message().to_string()
    }

    /// Get error category
    fn category(&self) -> String {
        self.error.category().to_string()
    }

    /// Convert to string
    fn __str__(&self) -> String {
        format!("{}", self.error)
    }
}

