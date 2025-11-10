//! Alternative allocator support
//!
//! This module provides support for alternative allocators like mimalloc and jemalloc
//! which can provide better performance in certain scenarios.

#[cfg(feature = "mimalloc")]
#[global_allocator]
static GLOBAL: mimalloc::MiMalloc = mimalloc::MiMalloc;

#[cfg(feature = "jemalloc")]
#[global_allocator]
static GLOBAL: jemallocator::Jemalloc = jemallocator::Jemalloc;

/// Get allocator statistics (if available)
pub fn get_allocator_stats() -> Option<AllocatorStats> {
    #[cfg(feature = "mimalloc")]
    {
        // mimalloc doesn't expose stats directly
        None
    }
    
    #[cfg(feature = "jemalloc")]
    {
        // jemalloc stats would require FFI calls
        None
    }
    
    #[cfg(not(any(feature = "mimalloc", feature = "jemalloc")))]
    {
        None
    }
}

/// Allocator statistics
#[derive(Debug, Clone)]
pub struct AllocatorStats {
    pub allocated: usize,
    pub active: usize,
    pub metadata: usize,
    pub resident: usize,
    pub mapped: usize,
}

/// Check if alternative allocator is enabled
pub fn is_alternative_allocator_enabled() -> bool {
    #[cfg(any(feature = "mimalloc", feature = "jemalloc"))]
    {
        true
    }
    
    #[cfg(not(any(feature = "mimalloc", feature = "jemalloc")))]
    {
        false
    }
}

/// Get allocator name
pub fn get_allocator_name() -> &'static str {
    #[cfg(feature = "mimalloc")]
    {
        "mimalloc"
    }
    
    #[cfg(feature = "jemalloc")]
    {
        "jemalloc"
    }
    
    #[cfg(not(any(feature = "mimalloc", feature = "jemalloc")))]
    {
        "system"
    }
}

