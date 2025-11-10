//! Cross-language integration (Rust ↔ Python/C++/Go)
//!
//! This module provides cross-language integration between Rust and Python/C++/Go.

pub mod python;
pub mod cpp;
pub mod go;

// Re-export commonly used types
pub use python::PythonInterop;
pub use cpp::CppInterop;
pub use go::GoInterop;

