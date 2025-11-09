//! ЖАР Rust Core - Professional Implementation
//!
//! This is the high-performance Rust core for the ЖАР programming language.
//! It provides:
//!
//! - **Memory Safety**: Zero-cost abstractions with guaranteed memory safety
//! - **Performance**: Optimized for speed with SIMD, parallelism, and JIT compilation
//! - **Reliability**: Comprehensive error handling and logging
//! - **Integration**: Seamless Python integration via PyO3
//! - **Bulgarian Support**: Full support for Bulgarian language features
//!
//! # Example
//!
//! ```python
//! import zhar_core
//!
//! # Create Bulgarian keywords instance
//! bg = zhar_core.create_bulgarian_keywords()
//! print(bg.is_keyword("ако"))  # True
//!
//! # Use advanced optimizations
//! optimizer = zhar_core.create_advanced_optimizer()
//! optimizer.enable_simd()
//! ```

mod minimal;
pub use minimal::*;

mod advanced_optimizations;
pub use advanced_optimizations::*;

mod python_integration;
pub use python_integration::*;

mod bulgarian_support;
pub use bulgarian_support::*;

mod error;
pub use error::*;

mod logging;
pub use logging::*;