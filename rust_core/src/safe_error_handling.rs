//! Safe error handling utilities
//!
//! This module provides utilities for safe error handling without
//! using unwrap() in critical paths.

use crate::error::{ZharError, ZharResult};

/// Safe unwrap with error context
pub trait SafeUnwrap<T> {
    /// Unwrap with error context
    fn safe_unwrap(self, context: &str) -> ZharResult<T>;
    
    /// Unwrap with error context and Bulgarian message
    fn safe_unwrap_bg(self, context: &str, bulgarian_context: &str) -> ZharResult<T>;
}

impl<T, E: std::fmt::Display> SafeUnwrap<T> for Result<T, E> {
    fn safe_unwrap(self, context: &str) -> ZharResult<T> {
        self.map_err(|e| ZharError::runtime(
            format!("{}: {}", context, e),
            format!("Грешка в {}: {}", context, e),
        ))
    }

    fn safe_unwrap_bg(self, context: &str, bulgarian_context: &str) -> ZharResult<T> {
        self.map_err(|e| ZharError::runtime(
            format!("{}: {}", context, e),
            format!("{}: {}", bulgarian_context, e),
        ))
    }
}

/// Safe unwrap for Option
pub trait SafeUnwrapOption<T> {
    /// Unwrap Option with error context
    fn safe_unwrap(self, context: &str) -> ZharResult<T>;
    
    /// Unwrap Option with error context and Bulgarian message
    fn safe_unwrap_bg(self, context: &str, bulgarian_context: &str) -> ZharResult<T>;
}

impl<T> SafeUnwrapOption<T> for Option<T> {
    fn safe_unwrap(self, context: &str) -> ZharResult<T> {
        self.ok_or_else(|| ZharError::runtime(
            format!("{}: None value", context),
            format!("Грешка в {}: липсваща стойност", context),
        ))
    }

    fn safe_unwrap_bg(self, context: &str, bulgarian_context: &str) -> ZharResult<T> {
        self.ok_or_else(|| ZharError::runtime(
            format!("{}: None value", context),
            format!("{}: липсваща стойност", bulgarian_context),
        ))
    }
}

/// Helper for safe error handling
pub fn safe_result<T, E: std::fmt::Display>(
    result: Result<T, E>,
    context: &str,
) -> ZharResult<T> {
    result.map_err(|e| ZharError::runtime(
        format!("{}: {}", context, e),
        format!("Грешка в {}: {}", context, e),
    ))
}

/// Helper for safe Option handling
pub fn safe_option<T>(option: Option<T>, context: &str) -> ZharResult<T> {
    option.ok_or_else(|| ZharError::runtime(
        format!("{}: None value", context),
        format!("Грешка в {}: липсваща стойност", context),
    ))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_safe_unwrap() {
        let result: Result<i32, String> = Ok(42);
        assert_eq!(result.safe_unwrap("test").unwrap(), 42);

        let result: Result<i32, String> = Err("error".to_string());
        assert!(result.safe_unwrap("test").is_err());
    }

    #[test]
    fn test_safe_unwrap_option() {
        let option: Option<i32> = Some(42);
        assert_eq!(option.safe_unwrap("test").unwrap(), 42);

        let option: Option<i32> = None;
        assert!(option.safe_unwrap("test").is_err());
    }
}

