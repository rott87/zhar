//! Debugging and error diagnosis
//!
//! This module provides debugging and error diagnosis support for ЖАР Core.

pub mod error_context;
pub mod repro_tests;
pub mod fuzz_targets;

// Re-export commonly used types
pub use error_context::{init_error_handler, init_error_reporting};
pub use repro_tests::{ReproTest, FixedSeedTest};
pub use fuzz_targets::FuzzTarget;

