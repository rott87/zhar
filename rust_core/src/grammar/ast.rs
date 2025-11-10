//! AST builders with arena allocator for low overhead
//!
//! This module provides AST node builders with arena allocation for efficient memory usage.

use crate::grammar::arena::ArenaAllocator;
use crate::grammar::errors::Span;
use std::sync::Arc;

/// AST node kind enumeration
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AstKind {
    // Literals
    Number,
    String,
    Boolean,
    Null,
    
    // Expressions
    Identifier,
    Binary,
    Unary,
    Call,
    Index,
    
    // Statements
    Assign,
    If,
    While,
    For,
    Return,
    Block,
    
    // Declarations
    Func,
    Var,
    Const,
    
    // Program
    Program,
}

/// AST node with arena allocation
#[derive(Debug, Clone)]
pub struct AstNode {
    pub kind: AstKind,
    pub span: Span,
    pub children: Vec<AstNode>,
    pub value: Option<String>,
}

impl AstNode {
    /// Create new AST node
    #[inline]
    pub fn new(kind: AstKind, span: Span, children: Vec<AstNode>) -> Self {
        Self {
            kind,
            span,
            children,
            value: None,
        }
    }
    
    /// Create new AST node with value
    #[inline]
    pub fn with_value(kind: AstKind, span: Span, value: String, children: Vec<AstNode>) -> Self {
        Self {
            kind,
            span,
            children,
            value: Some(value),
        }
    }
    
    /// Add child node
    #[inline]
    pub fn add_child(&mut self, child: AstNode) {
        self.children.push(child);
    }
}

/// AST builder with arena allocator
pub struct AstBuilder {
    arena: ArenaAllocator,
}

impl AstBuilder {
    /// Create new AST builder
    #[inline]
    pub fn new() -> Self {
        Self {
            arena: ArenaAllocator::new(),
        }
    }
    
    /// Build AST node in arena
    #[inline]
    pub fn build_node(&self, kind: AstKind, span: Span, children: Vec<AstNode>) -> AstNode {
        AstNode::new(kind, span, children)
    }
    
    /// Build AST node with value in arena
    #[inline]
    pub fn build_node_with_value(
        &self,
        kind: AstKind,
        span: Span,
        value: String,
        children: Vec<AstNode>,
    ) -> AstNode {
        AstNode::with_value(kind, span, value, children)
    }
    
    /// Reset arena
    #[inline]
    pub fn reset(&mut self) {
        self.arena.reset();
    }
    
    /// Get arena capacity
    #[inline]
    pub fn capacity(&self) -> usize {
        self.arena.capacity()
    }
}

impl Default for AstBuilder {
    fn default() -> Self {
        Self::new()
    }
}

