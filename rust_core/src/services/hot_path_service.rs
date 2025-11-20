//! Hot path service with tracing
//!
//! This module provides a service for hot path operations with tracing.

use crate::advanced_memory::{AdvancedMemoryManager, AllocationStrategy};
use crate::advanced_optimizations::AdvancedSIMD;
use crate::bulgarian_support::BulgarianKeywords;
use tracing::{info, instrument, span, Level};

/// Hot path service with tracing
pub struct HotPathService {
    simd: AdvancedSIMD,
    keywords: BulgarianKeywords,
    memory_manager: AdvancedMemoryManager,
}

impl HotPathService {
    /// Create new hot path service
    pub fn new() -> Self {
        Self {
            simd: AdvancedSIMD::new(),
            keywords: BulgarianKeywords::new(),
            memory_manager: AdvancedMemoryManager::new(),
        }
    }

    /// Execute SIMD operation with tracing
    #[cfg_attr(feature = "tracing", instrument(skip(self), fields(operation = "simd_vector_add")))]
    pub fn simd_vector_add(&self, a: &[f64], b: &[f64]) -> Vec<f64> {
        #[cfg(feature = "tracing")]
        {
            let span = span!(Level::INFO, "simd_vector_add");
            let _guard = span.enter();
            info!(a_len = a.len(), b_len = b.len(), "Executing SIMD vector add");
        }
        self.simd.vector_add_f64(a, b)
    }

    /// Check Bulgarian keyword with tracing
    #[cfg_attr(feature = "tracing", instrument(skip(self), fields(operation = "is_keyword")))]
    pub fn is_keyword(&self, word: &str) -> bool {
        #[cfg(feature = "tracing")]
        {
            let span = span!(Level::INFO, "is_keyword");
            let _guard = span.enter();
            info!(word = word, "Checking Bulgarian keyword");
        }
        self.keywords.is_keyword(word)
    }

    /// Allocate memory with tracing
    #[cfg_attr(feature = "tracing", instrument(skip(self), fields(operation = "allocate")))]
    pub fn allocate(&mut self, size: usize) -> Result<*mut u8, Box<dyn std::error::Error>> {
        #[cfg(feature = "tracing")]
        {
            let span = span!(Level::INFO, "allocate");
            let _guard = span.enter();
            info!(size = size, "Allocating memory");
        }
        const HOT_PATH_ALIGNMENT: usize = 64;
        self.memory_manager.allocate(
            size,
            HOT_PATH_ALIGNMENT,
            AllocationStrategy::SmallObject,
        )
            .map_err(|e| format!("Memory allocation failed: {}", e).into())
    }
}

impl Default for HotPathService {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_hot_path_service() {
        let service = HotPathService::new();
        let a = vec![1.0, 2.0, 3.0];
        let b = vec![4.0, 5.0, 6.0];
        let result = service.simd_vector_add(&a, &b);
        assert_eq!(result, vec![5.0, 7.0, 9.0]);
    }
}

