use serde::{Deserialize, Serialize};
use std::error::Error as StdError;
/// Professional Error Handling System for ЖАР Core
///
/// This module provides comprehensive error handling with:
/// - Structured error types with context
/// - Bulgarian error messages
/// - Source location tracking  
/// - Error chains and causes
/// - Integration with Python exceptions
/// - Performance-oriented error reporting
use std::fmt;

/// Main result type for ЖАР operations
pub type ZharResult<T> = Result<T, ZharError>;

/// Comprehensive error type for ЖАР core
#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum ZharError {
    /// Memory allocation and management errors
    Memory {
        message: String,
        bulgarian_message: String,
        allocation_size: Option<usize>,
        context: ErrorContext,
    },
    /// Runtime execution errors
    Runtime {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        instruction_pointer: Option<usize>,
        stack_trace: Vec<String>,
    },
    /// Compilation and parsing errors  
    Syntax {
        message: String,
        bulgarian_message: String,
        line: usize,
        column: usize,
        source_file: Option<String>,
        context: ErrorContext,
    },
    /// Type system errors
    Type {
        message: String,
        bulgarian_message: String,
        expected_type: String,
        actual_type: String,
        context: ErrorContext,
    },
    /// I/O and file system errors
    IO {
        message: String,
        bulgarian_message: String,
        file_path: Option<String>,
        operation: String,
        context: ErrorContext,
    },
    /// JIT compilation errors
    JIT {
        message: String,
        bulgarian_message: String,
        function_name: Option<String>,
        optimization_level: Option<u8>,
        context: ErrorContext,
    },
    /// Concurrency and threading errors
    Concurrency {
        message: String,
        bulgarian_message: String,
        thread_id: Option<String>,
        deadlock_info: Option<String>,
        context: ErrorContext,
    },
    /// FFI and native code interface errors
    FFI {
        message: String,
        bulgarian_message: String,
        library_name: Option<String>,
        function_name: Option<String>,
        context: ErrorContext,
    },
}

/// Additional context for errors
#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct ErrorContext {
    pub timestamp: Option<String>,
    pub thread_name: Option<String>,
    pub module_path: Option<String>,
    pub call_stack: Vec<String>,
    pub variables: std::collections::HashMap<String, String>,
    pub performance_data: Option<PerformanceContext>,
}

/// Performance-related context for errors
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PerformanceContext {
    pub execution_time_ns: u64,
    pub memory_used: usize,
    pub cpu_usage: Option<f64>,
    pub optimization_level: u8,
}

impl ZharError {
    /// Create a new memory error
    pub fn memory<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        ZharError::Memory {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            allocation_size: None,
            context: ErrorContext::default(),
        }
    }

    /// Create a new memory error with allocation size
    pub fn memory_with_size<S: Into<String>>(message: S, size: usize) -> Self {
        let msg = message.into();
        ZharError::Memory {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            allocation_size: Some(size),
            context: ErrorContext::default(),
        }
    }

    /// Create a new runtime error
    pub fn runtime<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        ZharError::Runtime {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            context: ErrorContext::default(),
            instruction_pointer: None,
            stack_trace: Vec::new(),
        }
    }

    /// Create a new syntax error
    pub fn syntax<S: Into<String>>(message: S, line: usize, column: usize) -> Self {
        let msg = message.into();
        ZharError::Syntax {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            line,
            column,
            source_file: None,
            context: ErrorContext::default(),
        }
    }

    /// Create a new type error
    pub fn type_error<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        ZharError::Type {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            expected_type: "unknown".to_string(),
            actual_type: "unknown".to_string(),
            context: ErrorContext::default(),
        }
    }

    /// Create a new I/O error
    pub fn io<S: Into<String>>(message: S, operation: S) -> Self {
        let msg = message.into();
        ZharError::IO {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            file_path: None,
            operation: operation.into(),
            context: ErrorContext::default(),
        }
    }

    /// Create a new JIT error
    pub fn jit<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        ZharError::JIT {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            function_name: None,
            optimization_level: None,
            context: ErrorContext::default(),
        }
    }

    /// Create a new concurrency error
    pub fn concurrency<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        ZharError::Concurrency {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            thread_id: None,
            deadlock_info: None,
            context: ErrorContext::default(),
        }
    }

    /// Create a new FFI error
    pub fn ffi<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        ZharError::FFI {
            message: msg.clone(),
            bulgarian_message: Self::translate_to_bulgarian(&msg),
            library_name: None,
            function_name: None,
            context: ErrorContext::default(),
        }
    }

    /// Translate error message to Bulgarian (simplified implementation)
    fn translate_to_bulgarian(message: &str) -> String {
        // Basic translations - in a real implementation this would be more comprehensive
        match message {
            msg if msg.contains("memory") || msg.contains("allocation") => {
                format!("Грешка в паметта: {}", msg)
            }
            msg if msg.contains("runtime") || msg.contains("execution") => {
                format!("Грешка при изпълнение: {}", msg)
            }
            msg if msg.contains("syntax") || msg.contains("parse") => {
                format!("Синтактична грешка: {}", msg)
            }
            msg if msg.contains("type") => {
                format!("Грешка в типа: {}", msg)
            }
            msg if msg.contains("file") || msg.contains("io") => {
                format!("Грешка във файла: {}", msg)
            }
            _ => format!("Грешка: {}", message),
        }
    }

    /// Get the main error message
    pub fn message(&self) -> &str {
        match self {
            ZharError::Memory { message, .. }
            | ZharError::Runtime { message, .. }
            | ZharError::Syntax { message, .. }
            | ZharError::Type { message, .. }
            | ZharError::IO { message, .. }
            | ZharError::JIT { message, .. }
            | ZharError::Concurrency { message, .. }
            | ZharError::FFI { message, .. } => message,
        }
    }

    /// Get the Bulgarian error message
    pub fn bulgarian_message(&self) -> &str {
        match self {
            ZharError::Memory {
                bulgarian_message, ..
            }
            | ZharError::Runtime {
                bulgarian_message, ..
            }
            | ZharError::Syntax {
                bulgarian_message, ..
            }
            | ZharError::Type {
                bulgarian_message, ..
            }
            | ZharError::IO {
                bulgarian_message, ..
            }
            | ZharError::JIT {
                bulgarian_message, ..
            }
            | ZharError::Concurrency {
                bulgarian_message, ..
            }
            | ZharError::FFI {
                bulgarian_message, ..
            } => bulgarian_message,
        }
    }

    /// Get error context
    pub fn context(&self) -> &ErrorContext {
        match self {
            ZharError::Memory { context, .. }
            | ZharError::Runtime { context, .. }
            | ZharError::Syntax { context, .. }
            | ZharError::Type { context, .. }
            | ZharError::IO { context, .. }
            | ZharError::JIT { context, .. }
            | ZharError::Concurrency { context, .. }
            | ZharError::FFI { context, .. } => context,
        }
    }

    /// Add context to the error
    pub fn with_context(mut self, context: ErrorContext) -> Self {
        match &mut self {
            ZharError::Memory { context: ctx, .. }
            | ZharError::Runtime { context: ctx, .. }
            | ZharError::Syntax { context: ctx, .. }
            | ZharError::Type { context: ctx, .. }
            | ZharError::IO { context: ctx, .. }
            | ZharError::JIT { context: ctx, .. }
            | ZharError::Concurrency { context: ctx, .. }
            | ZharError::FFI { context: ctx, .. } => {
                *ctx = context;
            }
        }
        self
    }

    /// Get error category for logging and metrics
    pub fn category(&self) -> &'static str {
        match self {
            ZharError::Memory { .. } => "Memory",
            ZharError::Runtime { .. } => "Runtime",
            ZharError::Syntax { .. } => "Syntax",
            ZharError::Type { .. } => "Type",
            ZharError::IO { .. } => "IO",
            ZharError::JIT { .. } => "JIT",
            ZharError::Concurrency { .. } => "Concurrency",
            ZharError::FFI { .. } => "FFI",
        }
    }

    /// Get error severity level
    pub fn severity(&self) -> ErrorSeverity {
        match self {
            ZharError::Memory { .. } => ErrorSeverity::Critical,
            ZharError::Runtime { .. } => ErrorSeverity::Error,
            ZharError::Syntax { .. } => ErrorSeverity::Error,
            ZharError::Type { .. } => ErrorSeverity::Error,
            ZharError::IO { .. } => ErrorSeverity::Warning,
            ZharError::JIT { .. } => ErrorSeverity::Warning,
            ZharError::Concurrency { .. } => ErrorSeverity::Critical,
            ZharError::FFI { .. } => ErrorSeverity::Error,
        }
    }

    /// Check if error is recoverable
    pub fn is_recoverable(&self) -> bool {
        match self {
            ZharError::Memory { .. } => false,
            ZharError::Runtime { .. } => true,
            ZharError::Syntax { .. } => false,
            ZharError::Type { .. } => false,
            ZharError::IO { .. } => true,
            ZharError::JIT { .. } => true,
            ZharError::Concurrency { .. } => false,
            ZharError::FFI { .. } => true,
        }
    }
}

/// Error severity levels
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum ErrorSeverity {
    Info,
    Warning,
    Error,
    Critical,
}

impl fmt::Display for ZharError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ZharError::Memory {
                message,
                allocation_size,
                ..
            } => {
                write!(f, "Memory Error: {}", message)?;
                if let Some(size) = allocation_size {
                    write!(f, " (allocation size: {} bytes)", size)?;
                }
                Ok(())
            }
            ZharError::Runtime {
                message,
                instruction_pointer,
                ..
            } => {
                write!(f, "Runtime Error: {}", message)?;
                if let Some(ip) = instruction_pointer {
                    write!(f, " (at instruction {})", ip)?;
                }
                Ok(())
            }
            ZharError::Syntax {
                message,
                line,
                column,
                source_file,
                ..
            } => {
                write!(f, "Syntax Error: {}", message)?;
                if let Some(file) = source_file {
                    write!(f, " in file {}", file)?;
                }
                write!(f, " at line {}, column {}", line, column)?;
                Ok(())
            }
            ZharError::Type {
                message,
                expected_type,
                actual_type,
                ..
            } => {
                write!(
                    f,
                    "Type Error: {} (expected {}, got {})",
                    message, expected_type, actual_type
                )
            }
            ZharError::IO {
                message,
                file_path,
                operation,
                ..
            } => {
                write!(f, "IO Error during {}: {}", operation, message)?;
                if let Some(path) = file_path {
                    write!(f, " (file: {})", path)?;
                }
                Ok(())
            }
            ZharError::JIT {
                message,
                function_name,
                ..
            } => {
                write!(f, "JIT Compilation Error: {}", message)?;
                if let Some(func) = function_name {
                    write!(f, " in function {}", func)?;
                }
                Ok(())
            }
            ZharError::Concurrency {
                message, thread_id, ..
            } => {
                write!(f, "Concurrency Error: {}", message)?;
                if let Some(id) = thread_id {
                    write!(f, " in thread {}", id)?;
                }
                Ok(())
            }
            ZharError::FFI {
                message,
                library_name,
                function_name,
                ..
            } => {
                write!(f, "FFI Error: {}", message)?;
                if let Some(lib) = library_name {
                    write!(f, " in library {}", lib)?;
                }
                if let Some(func) = function_name {
                    write!(f, " function {}", func)?;
                }
                Ok(())
            }
        }
    }
}

impl StdError for ZharError {
    fn description(&self) -> &str {
        self.message()
    }
}

impl From<std::io::Error> for ZharError {
    fn from(err: std::io::Error) -> Self {
        ZharError::io(
            format!("IO operation failed: {}", err),
            "unknown".to_string(),
        )
    }
}

impl From<serde_json::Error> for ZharError {
    fn from(err: serde_json::Error) -> Self {
        ZharError::syntax(format!("JSON parsing failed: {}", err), 0, 0)
    }
}

impl From<std::fmt::Error> for ZharError {
    fn from(err: std::fmt::Error) -> Self {
        ZharError::runtime(format!("Formatting error: {}", err))
    }
}

// Error recovery and retry functionality
impl ZharError {
    /// Create recovery strategy for this error
    pub fn recovery_strategy(&self) -> ErrorRecoveryStrategy {
        match self {
            ZharError::Memory { .. } => ErrorRecoveryStrategy::Terminate,
            ZharError::Runtime { .. } => ErrorRecoveryStrategy::Retry { max_attempts: 3 },
            ZharError::Syntax { .. } => ErrorRecoveryStrategy::Fallback,
            ZharError::Type { .. } => ErrorRecoveryStrategy::Fallback,
            ZharError::IO { .. } => ErrorRecoveryStrategy::Retry { max_attempts: 5 },
            ZharError::JIT { .. } => ErrorRecoveryStrategy::Fallback,
            ZharError::Concurrency { .. } => ErrorRecoveryStrategy::Terminate,
            ZharError::FFI { .. } => ErrorRecoveryStrategy::Retry { max_attempts: 2 },
        }
    }
}

/// Error recovery strategies
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ErrorRecoveryStrategy {
    /// Continue execution without special handling
    Continue,
    /// Retry the operation with specified max attempts
    Retry { max_attempts: u32 },
    /// Use fallback implementation or default value
    Fallback,
    /// Terminate execution gracefully
    Terminate,
}

/// Error metrics for monitoring and debugging
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ErrorMetrics {
    pub total_errors: u64,
    pub errors_by_category: std::collections::HashMap<String, u64>,
    pub errors_by_severity: std::collections::HashMap<ErrorSeverity, u64>,
    pub recovery_success_rate: f64,
    pub average_resolution_time_ms: f64,
}

impl Default for ErrorMetrics {
    fn default() -> Self {
        Self {
            total_errors: 0,
            errors_by_category: std::collections::HashMap::new(),
            errors_by_severity: std::collections::HashMap::new(),
            recovery_success_rate: 0.0,
            average_resolution_time_ms: 0.0,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_error_creation() {
        let err = ZharError::memory("Out of memory");
        assert_eq!(err.message(), "Out of memory");
        assert_eq!(err.category(), "Memory");
        assert_eq!(err.severity(), ErrorSeverity::Critical);
        assert!(!err.is_recoverable());
    }

    #[test]
    fn test_error_context() {
        let mut err = ZharError::runtime("Runtime failure");
        let context = ErrorContext {
            timestamp: Some("2024-01-01T00:00:00Z".to_string()),
            ..Default::default()
        };
        err = err.with_context(context);
        assert!(err.context().timestamp.is_some());
    }

    #[test]
    fn test_bulgarian_translation() {
        let err = ZharError::memory("Memory allocation failed");
        assert!(err.bulgarian_message().contains("Грешка в паметта"));
    }

    #[test]
    fn test_error_display() {
        let err = ZharError::syntax("Invalid token", 10, 5);
        let display = format!("{}", err);
        assert!(display.contains("Syntax Error"));
        assert!(display.contains("line 10"));
        assert!(display.contains("column 5"));
    }

    #[test]
    fn test_recovery_strategy() {
        let memory_err = ZharError::memory("Out of memory");
        assert_eq!(
            memory_err.recovery_strategy(),
            ErrorRecoveryStrategy::Terminate
        );

        let io_err = ZharError::io("File not found", "read");
        assert_eq!(
            io_err.recovery_strategy(),
            ErrorRecoveryStrategy::Retry { max_attempts: 5 }
        );
    }
}
