//! Production profiling module
//!
//! This module provides production profiling capabilities.

// Re-export ProductionProfiler from parent module
mod production_profiler;
pub use production_profiler::*;

pub mod pprof_server;
pub mod allocator_benchmark;
pub mod weekly_profiles;

// Re-export commonly used types
pub use pprof_server::PprofServer;
pub use allocator_benchmark::{AllocatorBenchmark, AllocatorBenchmarkResult, RealWorkloadBenchmark};
pub use weekly_profiles::{WeeklyProfileManager, WeeklyProfileScheduler, WeeklyProfile, Regression};
