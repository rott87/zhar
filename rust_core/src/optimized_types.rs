//! Optimized types for hot paths
//!
//! This module provides zero-allocation and minimal-allocation types
//! for use in performance-critical code paths.

use std::borrow::Cow;
use std::sync::Arc;
use smallvec::SmallVec;
use arrayvec::ArrayVec;
use bytes::{Bytes, BytesMut};

/// Optimized string type that avoids allocations for small strings
pub type OptString = Cow<'static, str>;

/// Optimized byte slice that avoids allocations
pub type OptBytes<'a> = Cow<'a, [u8]>;

/// Small vector that uses stack allocation for small sizes
/// Falls back to heap allocation for larger sizes
pub type SmallVec8<T> = SmallVec<[T; 8]>;
pub type SmallVec16<T> = SmallVec<[T; 16]>;
pub type SmallVec32<T> = SmallVec<[T; 32]>;

/// Fixed-capacity vector that never allocates on the heap
/// Panics if capacity is exceeded
pub type ArrayVec8<T> = ArrayVec<T, 8>;
pub type ArrayVec16<T> = ArrayVec<T, 16>;
pub type ArrayVec32<T> = ArrayVec<T, 32>;

/// Optimized string builder that pre-allocates capacity
#[derive(Default)]
pub struct StringBuilder {
    buffer: String,
}

impl StringBuilder {
    /// Create new builder with estimated capacity
    pub fn with_capacity(capacity: usize) -> Self {
        Self {
            buffer: String::with_capacity(capacity),
        }
    }

    /// Create new builder
    pub fn new() -> Self {
        Self::default()
    }

    /// Append string slice
    pub fn push_str(&mut self, s: &str) {
        self.buffer.push_str(s);
    }

    /// Append character
    pub fn push(&mut self, c: char) {
        self.buffer.push(c);
    }

    /// Build final string
    pub fn build(self) -> String {
        self.buffer
    }

    /// Build and reuse buffer
    pub fn build_and_clear(&mut self) -> String {
        let result = self.buffer.clone();
        self.buffer.clear();
        result
    }
}

/// Optimized string interning with Arc<str>
pub struct StringInterner {
    cache: ahash::AHashMap<Arc<str>, Arc<str>>,
}

impl StringInterner {
    pub fn new() -> Self {
        Self {
            cache: ahash::AHashMap::new(),
        }
    }

    /// Intern a string, returning Arc<str> for zero-copy sharing
    pub fn intern(&mut self, s: &str) -> Arc<str> {
        if let Some(arc) = self.cache.get(s) {
            return arc.clone();
        }

        let arc: Arc<str> = Arc::from(s);
        self.cache.insert(arc.clone(), arc.clone());
        arc
    }

    /// Intern from String, taking ownership
    pub fn intern_owned(&mut self, s: String) -> Arc<str> {
        if let Some(arc) = self.cache.get(s.as_str()) {
            return arc.clone();
        }

        let arc: Arc<str> = Arc::from(s);
        self.cache.insert(arc.clone(), arc.clone());
        arc
    }
}

impl Default for StringInterner {
    fn default() -> Self {
        Self::new()
    }
}

/// Zero-copy byte buffer builder
pub struct BytesBuilder {
    buffer: BytesMut,
}

impl BytesBuilder {
    pub fn new() -> Self {
        Self {
            buffer: BytesMut::new(),
        }
    }

    pub fn with_capacity(capacity: usize) -> Self {
        Self {
            buffer: BytesMut::with_capacity(capacity),
        }
    }

    pub fn extend_from_slice(&mut self, slice: &[u8]) {
        self.buffer.extend_from_slice(slice);
    }

    pub fn push(&mut self, byte: u8) {
        self.buffer.extend_from_slice(&[byte]);
    }

    pub fn build(self) -> Bytes {
        self.buffer.freeze()
    }

    pub fn build_and_clear(&mut self) -> Bytes {
        let result = self.buffer.freeze();
        self.buffer.clear();
        result
    }
}

impl Default for BytesBuilder {
    fn default() -> Self {
        Self::new()
    }
}

/// Helper for creating strings with pre-allocated capacity
pub fn string_with_capacity(estimated_len: usize) -> String {
    String::with_capacity(estimated_len)
}

/// Helper for creating vectors with pre-allocated capacity
pub fn vec_with_capacity<T>(capacity: usize) -> Vec<T> {
    Vec::with_capacity(capacity)
}

/// Convert string to Arc<str> for zero-copy sharing
pub fn to_arc_str(s: String) -> Arc<str> {
    Arc::from(s)
}

/// Convert string slice to Arc<str>
pub fn str_to_arc(s: &str) -> Arc<str> {
    Arc::from(s)
}

/// Convert to Cow for zero-copy when possible
pub fn to_cow_str(s: String) -> Cow<'static, str> {
    Cow::Owned(s)
}

/// Convert slice to Cow for zero-copy when possible
pub fn slice_to_cow_str(s: &str) -> Cow<str> {
    Cow::Borrowed(s)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_string_builder() {
        let mut builder = StringBuilder::with_capacity(100);
        builder.push_str("Hello");
        builder.push(' ');
        builder.push_str("World");
        let result = builder.build();
        assert_eq!(result, "Hello World");
    }

    #[test]
    fn test_string_interner() {
        let mut interner = StringInterner::new();
        let arc1 = interner.intern("test");
        let arc2 = interner.intern("test");
        assert!(Arc::ptr_eq(&arc1, &arc2));
    }

    #[test]
    fn test_bytes_builder() {
        let mut builder = BytesBuilder::with_capacity(100);
        builder.extend_from_slice(b"Hello");
        builder.push(b' ');
        builder.extend_from_slice(b"World");
        let result = builder.build();
        assert_eq!(result.as_ref(), b"Hello World");
    }
}

