//! Arena allocator for AST nodes
//!
//! This module provides an arena allocator for low-overhead AST node allocation.

use bumpalo::Bump;
use std::marker::PhantomData;

/// Arena allocator for AST nodes
pub struct ArenaAllocator {
    arena: Bump,
}

impl ArenaAllocator {
    /// Create new arena allocator
    #[inline]
    pub fn new() -> Self {
        Self {
            arena: Bump::new(),
        }
    }
    
    /// Allocate value in arena
    #[inline]
    pub fn alloc<T>(&self, value: T) -> &T {
        self.arena.alloc(value)
    }
    
    /// Allocate slice in arena
    #[inline]
    pub fn alloc_slice<T>(&self, values: &[T]) -> &[T]
    where
        T: Copy,
    {
        self.arena.alloc_slice_copy(values)
    }
    
    /// Allocate string in arena
    #[inline]
    pub fn alloc_str(&self, s: &str) -> &str {
        self.arena.alloc_str(s)
    }
    
    /// Reset arena (deallocate all)
    #[inline]
    pub fn reset(&mut self) {
        self.arena.reset();
    }
    
    /// Get arena capacity
    #[inline]
    pub fn capacity(&self) -> usize {
        self.arena.chunk_capacity()
    }
}

impl Default for ArenaAllocator {
    fn default() -> Self {
        Self::new()
    }
}

/// Arena-allocated reference
pub struct ArenaRef<'a, T> {
    ptr: *const T,
    _phantom: PhantomData<&'a T>,
}

impl<'a, T> ArenaRef<'a, T> {
    /// Create new arena reference
    #[inline]
    pub fn new(ptr: &'a T) -> Self {
        Self {
            ptr: ptr as *const T,
            _phantom: PhantomData,
        }
    }
    
    /// Get reference
    #[inline]
    pub fn get(&self) -> &'a T {
        unsafe { &*self.ptr }
    }
}

unsafe impl<'a, T> Send for ArenaRef<'a, T> where T: Send {}
unsafe impl<'a, T> Sync for ArenaRef<'a, T> where T: Sync {}

