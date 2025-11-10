//! Grammar Module - Tokenizer, Parser, and AST Builders
//!
//! This module provides:
//! - Zero-copy tokenizer with &str/Bytes scanning
//! - Parser primitives with #[inline] optimizations
//! - AST builders with arena allocator for low overhead
//! - Nice-errors (span/line/col) integrated with PyO3 for Python error reporting
//!
//! # Example
//!
//! ```rust
//! use zhar_core::grammar::{Tokenizer, Parser, AstBuilder};
//!
//! let source = "нека x = 10";
//! let mut tokenizer = Tokenizer::new(source);
//! let tokens = tokenizer.tokenize()?;
//!
//! let mut parser = Parser::new(&tokens);
//! let ast = parser.parse()?;
//!
//! let mut builder = AstBuilder::new();
//! let node = builder.build_node(ast)?;
//! ```

pub mod tokenizer;
pub mod parser;
pub mod ast;
pub mod errors;
pub mod arena;
pub mod types;
pub mod publish;

#[cfg(feature = "python-bindings")]
pub mod ffi;

// Re-export commonly used types
pub use tokenizer::{Tokenizer, Token, TokenKind};
pub use parser::{Parser, ParseResult};
pub use ast::{AstBuilder, AstNode, AstKind};
pub use errors::{GrammarError, Span, ErrorReporter};
pub use arena::ArenaAllocator;
pub use types::{Type, TypeEnv, TypeUnifier, TypeChecker};
pub use publish::{PublishConfig, PublishFormat, PublishBackend};

