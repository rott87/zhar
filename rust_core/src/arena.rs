//! Arena allocator за AST, IR и bytecode
//! 
//! Използва bumpalo за ефективни алокации и масово освобождаване

use bumpalo::Bump;

/// Arena allocator контекст за компилация
/// 
/// Всички AST/IR/bytecode структури се алокират в тази арена,
/// което позволява евтини алокации и масово освобождаване.
pub struct CompilerArena {
    arena: Bump,
}

impl CompilerArena {
    /// Създава нова arena
    pub fn new() -> Self {
        Self {
            arena: Bump::new(),
        }
    }
    
    /// Връща reference към bumpalo arena
    pub fn bump(&self) -> &Bump {
        &self.arena
    }
    
    /// Връща mutable reference към bumpalo arena
    pub fn bump_mut(&mut self) -> &mut Bump {
        &mut self.arena
    }
    
    /// Алокира стойност в arena
    pub fn alloc<T>(&self, value: T) -> &T {
        self.arena.alloc(value)
    }
    
    /// Алокира slice в arena
    pub fn alloc_slice_copy<T>(&self, slice: &[T]) -> &[T]
    where
        T: Copy,
    {
        self.arena.alloc_slice_copy(slice)
    }
    
    /// Алокира string в arena като &'a str
    pub fn alloc_str(&self, s: &str) -> &str {
        self.arena.alloc_str(s)
    }
}

impl Default for CompilerArena {
    fn default() -> Self {
        Self::new()
    }
}

/// Compiler контекст с arena allocator
pub struct CompilerCtx<'a> {
    pub arena: &'a Bump,
    // Допълнителни полета могат да се добавят тук
}

impl<'a> CompilerCtx<'a> {
    /// Създава нов compiler контекст
    pub fn new(arena: &'a Bump) -> Self {
        Self { arena }
    }
    
    /// Алокира стойност в arena
    pub fn alloc<T>(&self, value: T) -> &'a T {
        self.arena.alloc(value)
    }
    
    /// Алокира string в arena
    pub fn alloc_str(&self, s: &str) -> &'a str {
        self.arena.alloc_str(s)
    }
}

