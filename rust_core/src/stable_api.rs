//! Stable API types
//!
//! This module provides stable API types using newtype wrappers
//! and opaque types to maintain API stability.

use serde::{Deserialize, Serialize};

/// Stable API version
pub const API_VERSION: u32 = 1;

/// Stable identifier type (newtype wrapper)
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct StableId(u64);

impl StableId {
    /// Create new stable ID
    pub fn new(id: u64) -> Self {
        Self(id)
    }

    /// Get inner value
    pub fn value(&self) -> u64 {
        self.0
    }
}

/// Stable string type (opaque)
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StableString {
    inner: String,
}

impl StableString {
    /// Create new stable string
    pub fn new(s: String) -> Self {
        Self { inner: s }
    }

    /// Get inner string
    pub fn as_str(&self) -> &str {
        &self.inner
    }

    /// Convert to owned string
    pub fn into_string(self) -> String {
        self.inner
    }
}

impl From<String> for StableString {
    fn from(s: String) -> Self {
        Self::new(s)
    }
}

impl From<&str> for StableString {
    fn from(s: &str) -> Self {
        Self::new(s.to_string())
    }
}

/// Stable configuration (opaque fields)
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StableConfig {
    // Opaque fields - internal representation can change
    #[serde(skip)]
    inner: ConfigInner,
}

#[derive(Debug, Clone)]
struct ConfigInner {
    max_memory: usize,
    enable_gc: bool,
    gc_threshold: usize,
    // Internal fields can change without breaking API
}

impl StableConfig {
    /// Create new stable config
    pub fn new(max_memory: usize, enable_gc: bool, gc_threshold: usize) -> Self {
        Self {
            inner: ConfigInner {
                max_memory,
                enable_gc,
                gc_threshold,
            },
        }
    }

    /// Get max memory
    pub fn max_memory(&self) -> usize {
        self.inner.max_memory
    }

    /// Get GC enabled
    pub fn enable_gc(&self) -> bool {
        self.inner.enable_gc
    }

    /// Get GC threshold
    pub fn gc_threshold(&self) -> usize {
        self.inner.gc_threshold
    }
}

/// Stable result type (never expose async fn in ABI)
#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum StableResult {
    Success,
    Error(StableError),
}

/// Stable error type
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StableError {
    code: u32,
    message: StableString,
    context: std::collections::HashMap<String, String>,
}

impl StableError {
    pub fn new(code: u32, message: impl Into<StableString>) -> Self {
        Self {
            code,
            message: message.into(),
            context: std::collections::HashMap::new(),
        }
    }

    pub fn code(&self) -> u32 {
        self.code
    }

    pub fn message(&self) -> &StableString {
        &self.message
    }
}

/// Helper for creating stable APIs
pub mod helpers {
    use super::*;

    /// Convert internal result to stable result
    pub fn to_stable_result<T>(result: Result<T, crate::error::ZharError>) -> StableResult {
        match result {
            Ok(_) => StableResult::Success,
            Err(e) => StableResult::Error(StableError::new(
                1,
                format!("Error: {}", e),
            )),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_stable_id() {
        let id = StableId::new(42);
        assert_eq!(id.value(), 42);
    }

    #[test]
    fn test_stable_string() {
        let s = StableString::from("test");
        assert_eq!(s.as_str(), "test");
    }

    #[test]
    fn test_stable_config() {
        let config = StableConfig::new(1024, true, 512);
        assert_eq!(config.max_memory(), 1024);
        assert_eq!(config.enable_gc(), true);
        assert_eq!(config.gc_threshold(), 512);
    }
}

