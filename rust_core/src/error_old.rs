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
use std::error::Error as StdError;
use std::backtrace::Backtrace;
use serde::{Deserialize, Serialize};

/// Main result type for ЖАР operations
pub type ZharResult<T> = Result<T, ZharError>;

/// Comprehensive error type for ЖАР core
#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum ZharError {
    /// Memory-related errors
    Memory {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        allocation_size: Option<usize>,
    },
    
    /// Syntax errors in ЖАР code
    Syntax {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        line: Option<usize>,
        column: Option<usize>,
        source_snippet: Option<String>,
    },
    
    /// Runtime execution errors
    Runtime {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        instruction_pointer: Option<usize>,
        stack_trace: Vec<StackFrame>,
    },
    
    /// Type system errors
    Type {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        expected_type: Option<String>,
        actual_type: Option<String>,
    },
    
    /// I/O and system errors
    IO {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        path: Option<String>,
        operation: Option<String>,
    },

    /// JIT compilation errors
    JIT {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        compilation_stage: Option<String>,
    },

    /// Multi-threading and synchronization errors
    Concurrency {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        thread_id: Option<String>,
    },

    /// FFI and interop errors
    FFI {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        foreign_function: Option<String>,
    },
}

/// Error context for detailed debugging
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ErrorContext {
    pub component: String,
    pub function: String,
    pub file: String,
    pub line: u32,
    pub timestamp: String,
    pub thread_id: String,
    pub additional_data: std::collections::HashMap<String, String>,
}

/// Stack frame for runtime errors
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StackFrame {
    pub function_name: String,
    pub file_path: Option<String>,
    pub line_number: Option<usize>,
    pub instruction_offset: Option<usize>,
}

impl ErrorContext {
    /// Create new error context
    pub fn new(component: &str, function: &str) -> Self {
        Self {
            component: component.to_string(),
            function: function.to_string(),
            file: file!().to_string(),
            line: line!(),
            timestamp: chrono::Utc::now().to_rfc3339(),
            thread_id: format!("{:?}", std::thread::current().id()),
            additional_data: std::collections::HashMap::new(),
        }
    }

    /// Add additional context data
    pub fn with_data(mut self, key: &str, value: &str) -> Self {
        self.additional_data.insert(key.to_string(), value.to_string());
        self
    }
}

impl ZharError {
    /// Create memory error
    pub fn memory<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::Memory {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("memory", "allocation"),
            allocation_size: None,
        }
    }

    /// Create memory error with size
    pub fn memory_with_size<S: Into<String>>(message: S, size: usize) -> Self {
        let msg = message.into();
        Self::Memory {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("memory", "allocation"),
            allocation_size: Some(size),
        }
    }

    /// Create syntax error
    pub fn syntax<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::Syntax {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("parser", "syntax_analysis"),
            line: None,
            column: None,
            source_snippet: None,
        }
    }

    /// Create syntax error with location
    pub fn syntax_at<S: Into<String>>(
        message: S,
        line: usize,
        column: usize,
        snippet: Option<String>,
    ) -> Self {
        let msg = message.into();
        Self::Syntax {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("parser", "syntax_analysis"),
            line: Some(line),
            column: Some(column),
            source_snippet: snippet,
        }
    }

    /// Create runtime error
    pub fn runtime<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::Runtime {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("vm", "execution"),
            instruction_pointer: None,
            stack_trace: Vec::new(),
        }
    }

    /// Create runtime error with instruction pointer
    pub fn runtime_at<S: Into<String>>(message: S, ip: usize) -> Self {
        let msg = message.into();
        Self::Runtime {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("vm", "execution"),
            instruction_pointer: Some(ip),
            stack_trace: Vec::new(),
        }
    }

    /// Create type error
    pub fn type_error<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::Type {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("type_system", "type_checking"),
            expected_type: None,
            actual_type: None,
        }
    }

    /// Create type error with expected and actual types
    pub fn type_mismatch<S1, S2, S3>(message: S1, expected: S2, actual: S3) -> Self
    where
        S1: Into<String>,
        S2: Into<String>,
        S3: Into<String>,
    {
        let msg = message.into();
        Self::Type {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("type_system", "type_checking"),
            expected_type: Some(expected.into()),
            actual_type: Some(actual.into()),
        }
    }

    /// Create I/O error
    pub fn io<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::IO {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("io", "file_operation"),
            path: None,
            operation: None,
        }
    }

    /// Create JIT compilation error
    pub fn jit<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::JIT {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("jit", "compilation"),
            compilation_stage: None,
        }
    }

    /// Create concurrency error
    pub fn concurrency<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::Concurrency {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("concurrency", "synchronization"),
            thread_id: None,
        }
    }

    /// Create FFI error
    pub fn ffi<S: Into<String>>(message: S) -> Self {
        let msg = message.into();
        Self::FFI {
            bulgarian_message: translate_error_message(&msg),
            message: msg,
            context: ErrorContext::new("ffi", "interop"),
            foreign_function: None,
        }
    }

    /// Add context to the error
    pub fn with_context(mut self, context: ErrorContext) -> Self {
        match &mut self {
            Self::Memory { context: ctx, .. } => *ctx = context,
            Self::Syntax { context: ctx, .. } => *ctx = context,
            Self::Runtime { context: ctx, .. } => *ctx = context,
            Self::Type { context: ctx, .. } => *ctx = context,
            Self::IO { context: ctx, .. } => *ctx = context,
            Self::JIT { context: ctx, .. } => *ctx = context,
            Self::Concurrency { context: ctx, .. } => *ctx = context,
            Self::FFI { context: ctx, .. } => *ctx = context,
        }
        self
    }

    /// Add stack trace to runtime error
    pub fn with_stack_trace(mut self, stack: Vec<StackFrame>) -> Self {
        if let Self::Runtime { stack_trace, .. } = &mut self {
            *stack_trace = stack;
        }
        self
    }

    /// Get Bulgarian error message
    pub fn bulgarian_message(&self) -> &str {
        match self {
            Self::Memory { bulgarian_message, .. } => bulgarian_message,
            Self::Syntax { bulgarian_message, .. } => bulgarian_message,
            Self::Runtime { bulgarian_message, .. } => bulgarian_message,
            Self::Type { bulgarian_message, .. } => bulgarian_message,
            Self::IO { bulgarian_message, .. } => bulgarian_message,
            Self::JIT { bulgarian_message, .. } => bulgarian_message,
            Self::Concurrency { bulgarian_message, .. } => bulgarian_message,
            Self::FFI { bulgarian_message, .. } => bulgarian_message,
        }
    }

    /// Get English error message
    pub fn english_message(&self) -> &str {
        match self {
            Self::Memory { message, .. } => message,
            Self::Syntax { message, .. } => message,
            Self::Runtime { message, .. } => message,
            Self::Type { message, .. } => message,
            Self::IO { message, .. } => message,
            Self::JIT { message, .. } => message,
            Self::Concurrency { message, .. } => message,
            Self::FFI { message, .. } => message,
        }
    }

    /// Get error context
    pub fn context(&self) -> &ErrorContext {
        match self {
            Self::Memory { context, .. } => context,
            Self::Syntax { context, .. } => context,
            Self::Runtime { context, .. } => context,
            Self::Type { context, .. } => context,
            Self::IO { context, .. } => context,
            Self::JIT { context, .. } => context,
            Self::Concurrency { context, .. } => context,
            Self::FFI { context, .. } => context,
        }
    }

    /// Get detailed error information
    pub fn detailed_info(&self) -> ErrorDetails {
        ErrorDetails {
            error_type: self.error_type(),
            english_message: self.english_message().to_string(),
            bulgarian_message: self.bulgarian_message().to_string(),
            context: self.context().clone(),
            specific_data: self.specific_data(),
        }
    }

    /// Get error type as string
    pub fn error_type(&self) -> &'static str {
        match self {
            Self::Memory { .. } => "Memory",
            Self::Syntax { .. } => "Syntax",
            Self::Runtime { .. } => "Runtime",
            Self::Type { .. } => "Type",
            Self::IO { .. } => "IO",
            Self::JIT { .. } => "JIT",
            Self::Concurrency { .. } => "Concurrency",
            Self::FFI { .. } => "FFI",
        }
    }

    /// Get specific error data as key-value pairs
    pub fn specific_data(&self) -> std::collections::HashMap<String, String> {
        let mut data = std::collections::HashMap::new();
        
        match self {
            Self::Memory { allocation_size, .. } => {
                if let Some(size) = allocation_size {
                    data.insert("allocation_size".to_string(), size.to_string());
                }
            }
            Self::Syntax { line, column, source_snippet, .. } => {
                if let Some(line) = line {
                    data.insert("line".to_string(), line.to_string());
                }
                if let Some(column) = column {
                    data.insert("column".to_string(), column.to_string());
                }
                if let Some(snippet) = source_snippet {
                    data.insert("source_snippet".to_string(), snippet.clone());
                }
            }
            Self::Runtime { instruction_pointer, stack_trace, .. } => {
                if let Some(ip) = instruction_pointer {
                    data.insert("instruction_pointer".to_string(), ip.to_string());
                }
                data.insert("stack_frames".to_string(), stack_trace.len().to_string());
            }
            Self::Type { expected_type, actual_type, .. } => {
                if let Some(expected) = expected_type {
                    data.insert("expected_type".to_string(), expected.clone());
                }
                if let Some(actual) = actual_type {
                    data.insert("actual_type".to_string(), actual.clone());
                }
            }
            Self::IO { path, operation, .. } => {
                if let Some(path) = path {
                    data.insert("path".to_string(), path.clone());
                }
                if let Some(op) = operation {
                    data.insert("operation".to_string(), op.clone());
                }
            }
            Self::JIT { compilation_stage, .. } => {
                if let Some(stage) = compilation_stage {
                    data.insert("compilation_stage".to_string(), stage.clone());
                }
            }
            Self::Concurrency { thread_id, .. } => {
                if let Some(tid) = thread_id {
                    data.insert("thread_id".to_string(), tid.clone());
                }
            }
            Self::FFI { foreign_function, .. } => {
                if let Some(func) = foreign_function {
                    data.insert("foreign_function".to_string(), func.clone());
                }
            }
        }
        
        data
    }
}

/// Comprehensive error details for debugging
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ErrorDetails {
    pub error_type: &'static str,
    pub english_message: String,
    pub bulgarian_message: String,
    pub context: ErrorContext,
    pub specific_data: std::collections::HashMap<String, String>,
}

/// Translate English error messages to Bulgarian
fn translate_error_message(english: &str) -> String {
    match english {
        // Memory errors
        msg if msg.contains("out of memory") => "няма достатъчно памет".to_string(),
        msg if msg.contains("allocation failed") => "неуспешно заделяне на памет".to_string(),
        msg if msg.contains("memory leak") => "изтичане на памет".to_string(),
        
        // Syntax errors  
        msg if msg.contains("unexpected token") => "неочакван токен".to_string(),
        msg if msg.contains("syntax error") => "синтактична грешка".to_string(),
        msg if msg.contains("invalid syntax") => "невалиден синтакс".to_string(),
        
        // Runtime errors
        msg if msg.contains("stack overflow") => "препълване на стека".to_string(),
        msg if msg.contains("division by zero") => "деление на нула".to_string(),
        msg if msg.contains("null pointer") => "нулев указател".to_string(),
        
        // Type errors
        msg if msg.contains("type mismatch") => "несъответствие на типовете".to_string(),
        msg if msg.contains("invalid cast") => "невалидно преобразуване".to_string(),
        
        // I/O errors
        msg if msg.contains("file not found") => "файлът не е намерен".to_string(),
        msg if msg.contains("permission denied") => "достъпът е отказан".to_string(),
        
        // Default fallback
        _ => format!("грешка: {}", english),
    }
}

impl fmt::Display for ZharError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "[{}] {}", self.error_type(), self.english_message())?;
        
        // Add specific details
        match self {
            Self::Syntax { line: Some(line), column: Some(column), .. } => {
                write!(f, " (ред {}, колона {})", line, column)?;
            }
            Self::Runtime { instruction_pointer: Some(ip), .. } => {
                write!(f, " (инструкция {})", ip)?;
            }
            Self::Type { expected_type: Some(expected), actual_type: Some(actual), .. } => {
                write!(f, " (очакван: {}, получен: {})", expected, actual)?;
            }
            _ => {}
        }
        
        Ok(())
    }
}

impl StdError for ZharError {
    fn source(&self) -> Option<&(dyn StdError + 'static)> {
        None
    }
}

/// Error result macros for convenient error creation
#[macro_export]
macro_rules! zhar_error {
    (memory, $msg:expr) => {
        $crate::error::ZharError::memory($msg)
    };
    (syntax, $msg:expr) => {
        $crate::error::ZharError::syntax($msg)
    };
    (runtime, $msg:expr) => {
        $crate::error::ZharError::runtime($msg)
    };
    (type, $msg:expr) => {
        $crate::error::ZharError::type_error($msg)
    };
    (io, $msg:expr) => {
        $crate::error::ZharError::io($msg)
    };
    (jit, $msg:expr) => {
        $crate::error::ZharError::jit($msg)
    };
    (concurrency, $msg:expr) => {
        $crate::error::ZharError::concurrency($msg)
    };
    (ffi, $msg:expr) => {
        $crate::error::ZharError::ffi($msg)
    };
}

/// Convenience macros for returning errors
#[macro_export]
macro_rules! zhar_bail {
    ($error_type:ident, $msg:expr) => {
        return Err($crate::zhar_error!($error_type, $msg));
    };
}

/// Professional error reporting utility
pub struct ErrorReporter {
    pub show_bulgarian: bool,
    pub show_context: bool,
    pub show_stack_trace: bool,
}

impl Default for ErrorReporter {
    fn default() -> Self {
        Self {
            show_bulgarian: true,
            show_context: true,
            show_stack_trace: true,
        }
    }
}

impl ErrorReporter {
    pub fn new() -> Self {
        Self::default()
    }

    /// Format error for display
    pub fn format_error(&self, error: &ZharError) -> String {
        let mut output = String::new();
        
        // Main error message
        output.push_str(&format!("🔴 {} грешка: {}\n", 
            match error.error_type() {
                "Memory" => "Памет",
                "Syntax" => "Синтакс",
                "Runtime" => "Изпълнение",
                "Type" => "Тип",
                "IO" => "В/И",
                "JIT" => "JIT",
                "Concurrency" => "Паралелизм",
                "FFI" => "FFI",
                _ => "Неизвестна",
            },
            if self.show_bulgarian {
                error.bulgarian_message()
            } else {
                error.english_message()
            }
        ));

        // Context information
        if self.show_context {
            let ctx = error.context();
            output.push_str(&format!("  📍 Компонент: {} -> {}\n", ctx.component, ctx.function));
            output.push_str(&format!("  📅 Време: {}\n", ctx.timestamp));
            output.push_str(&format!("  🧵 Нишка: {}\n", ctx.thread_id));
        }

        // Specific error details
        let specific = error.specific_data();
        if !specific.is_empty() {
            output.push_str("  📋 Подробности:\n");
            for (key, value) in specific {
                output.push_str(&format!("     {}: {}\n", key, value));
            }
        }

        // Stack trace for runtime errors
        if let ZharError::Runtime { stack_trace, .. } = error {
            if self.show_stack_trace && !stack_trace.is_empty() {
                output.push_str("  📚 Следа от стека:\n");
                for (i, frame) in stack_trace.iter().enumerate() {
                    output.push_str(&format!("     {}. {}", i + 1, frame.function_name));
                    if let Some(path) = &frame.file_path {
                        output.push_str(&format!(" в {}", path));
                    }
                    if let Some(line) = frame.line_number {
                        output.push_str(&format!(":{}ред", line));
                    }
                    output.push('\n');
                }
            }
        }

        output
    }

    /// Log error to stderr with formatting
    pub fn report_error(&self, error: &ZharError) {
        eprintln!("{}", self.format_error(error));
    }
}

// Additional dependency for timestamps
use chrono;

/// Tests for error system
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_error_creation() {
        let err = ZharError::memory("Test allocation failed");
        assert_eq!(err.error_type(), "Memory");
        assert!(err.bulgarian_message().contains("грешка"));
    }

    #[test] 
    fn test_error_context() {
        let err = ZharError::syntax("Invalid token")
            .with_context(ErrorContext::new("parser", "parse_expression"));
        
        assert_eq!(err.context().component, "parser");
        assert_eq!(err.context().function, "parse_expression");
    }

    #[test]
    fn test_error_formatting() {
        let reporter = ErrorReporter::new();
        let err = ZharError::type_mismatch("Expected integer", "int", "string");
        
        let formatted = reporter.format_error(&err);
        assert!(formatted.contains("Тип грешка"));
        assert!(formatted.contains("несъответствие"));
    }

    #[test]
    fn test_syntax_error_with_location() {
        let err = ZharError::syntax_at(
            "Missing semicolon",
            42,
            15,
            Some("let x = 5".to_string())
        );
        
        let formatted = format!("{}", err);
        assert!(formatted.contains("(ред 42, колона 15)"));
    }

    #[test]
    fn test_error_macros() {
        let err = zhar_error!(memory, "Allocation failed");
        assert_eq!(err.error_type(), "Memory");
        
        let result: ZharResult<()> = Err(zhar_error!(runtime, "Division by zero"));
        assert!(result.is_err());
    }
}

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

