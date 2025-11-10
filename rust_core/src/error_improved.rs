//! Improved error handling with thiserror
//!
//! This module provides library errors using thiserror for better
//! error handling and integration.

use thiserror::Error;
use crate::error::ErrorContext;

/// Library errors using thiserror
#[derive(Error, Debug)]
pub enum ZharLibraryError {
    #[error("Memory error: {message} ({bulgarian_message})")]
    Memory {
        message: String,
        bulgarian_message: String,
        allocation_size: Option<usize>,
        context: ErrorContext,
        #[source]
        source: Option<Box<dyn std::error::Error + Send + Sync>>,
    },

    #[error("Runtime error: {message} ({bulgarian_message})")]
    Runtime {
        message: String,
        bulgarian_message: String,
        context: ErrorContext,
        instruction_pointer: Option<usize>,
        #[source]
        source: Option<Box<dyn std::error::Error + Send + Sync>>,
    },

    #[error("Syntax error at {line}:{column}: {message} ({bulgarian_message})")]
    Syntax {
        message: String,
        bulgarian_message: String,
        line: usize,
        column: usize,
        source_file: Option<String>,
        context: ErrorContext,
        #[source]
        source: Option<Box<dyn std::error::Error + Send + Sync>>,
    },

    #[error("Type error: expected {expected_type}, got {actual_type} ({bulgarian_message})")]
    Type {
        message: String,
        bulgarian_message: String,
        expected_type: String,
        actual_type: String,
        context: ErrorContext,
        #[source]
        source: Option<Box<dyn std::error::Error + Send + Sync>>,
    },

    #[error("IO error: {operation} - {message} ({bulgarian_message})")]
    IO {
        message: String,
        bulgarian_message: String,
        file_path: Option<String>,
        operation: String,
        context: ErrorContext,
        #[source]
        source: Option<std::io::Error>,
    },

    #[error("Concurrency error: {message} ({bulgarian_message})")]
    Concurrency {
        message: String,
        bulgarian_message: String,
        thread_id: Option<String>,
        context: ErrorContext,
        #[source]
        source: Option<Box<dyn std::error::Error + Send + Sync>>,
    },
}

/// Result type for library operations
pub type ZharLibraryResult<T> = Result<T, ZharLibraryError>;

/// Helper for creating errors
impl ZharLibraryError {
    pub fn memory(message: impl Into<String>, bulgarian_message: impl Into<String>) -> Self {
        Self::Memory {
            message: message.into(),
            bulgarian_message: bulgarian_message.into(),
            allocation_size: None,
            context: ErrorContext::default(),
            source: None,
        }
    }

    pub fn runtime(message: impl Into<String>, bulgarian_message: impl Into<String>) -> Self {
        Self::Runtime {
            message: message.into(),
            bulgarian_message: bulgarian_message.into(),
            context: ErrorContext::default(),
            instruction_pointer: None,
            source: None,
        }
    }

    pub fn syntax(
        message: impl Into<String>,
        bulgarian_message: impl Into<String>,
        line: usize,
        column: usize,
    ) -> Self {
        Self::Syntax {
            message: message.into(),
            bulgarian_message: bulgarian_message.into(),
            line,
            column,
            source_file: None,
            context: ErrorContext::default(),
            source: None,
        }
    }
}

