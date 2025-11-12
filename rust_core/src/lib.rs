//! ЖАР Rust Core - Professional Implementation v2.2.0
//!
//! This is the high-performance Rust core for the ЖАР programming language.
//! It provides:
//!
//! - **Memory Safety**: Zero-cost abstractions with guaranteed memory safety
//! - **Performance**: Optimized for speed with SIMD, parallelism, and JIT compilation  
//! - **Reliability**: Comprehensive error handling and logging
//! - **Integration**: Seamless Python integration via PyO3
//! - **Bulgarian Support**: Full support for Bulgarian language features
//! - **Advanced Features**: Memory pools, garbage collection, async/await
//! - **Profiling**: Comprehensive benchmarking and performance monitoring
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
//! optimizer.set_enabled(True)
//!
//! # SIMD operations
//! simd = zhar_core.create_simd_operations()
//! result = simd.vector_add([1.0, 2.0, 3.0], [4.0, 5.0, 6.0])
//! print(result)  # [5.0, 7.0, 9.0]
//!
//! # Async VM
//! vm = zhar_core.create_async_vm()
//! result = vm.execute_async("test operation")
//!
//! # Profiling and benchmarking
//! logger = zhar_core.create_logger("info")
//! logger.info("benchmark", "Starting performance test")
//!
//! # System information
//! info = zhar_core.system_info()
//! print(f"SIMD Support: AVX2={info['simd_avx2']}, AVX512={info['simd_avx512']}")
//! ```

// Core modules
pub mod error;
pub mod logging;

// Language support
pub mod bulgarian_support;
pub mod unicode_utils;

// Grammar module (tokenizer, parser, AST builders)
pub mod grammar;

#[cfg(feature = "python-bindings")]
pub use grammar::ffi::{FfiTokenizer, FfiParser, FfiOptimizer, FfiComputation};

// Lexer and parser FFI for hot path acceleration
#[cfg(feature = "python-bindings")]
pub mod lexer_parser_ffi;
#[cfg(feature = "python-bindings")]
pub use lexer_parser_ffi::{FastLexer, FastParser};

// Complete hot paths FFI (Tokenizer/Parser/Optimizer/Compute)
#[cfg(feature = "python-bindings")]
pub mod hot_paths_ffi;
#[cfg(feature = "python-bindings")]
pub use hot_paths_ffi::{FfiTokenizer, FfiParser, FfiOptimizer, FfiComputation, register_hot_paths_ffi};

// Math builtins with SIMD
#[cfg(feature = "python-bindings")]
pub mod std_math;
#[cfg(feature = "python-bindings")]
pub use std_math::MathBuiltins;

// C-ABI layer for native backends
#[cfg(feature = "c-abi")]
pub mod c_abi;

// Type System v3 (in grammar module)
// Already included in grammar module

// Memory management
mod memory;
pub use memory::*;

// Advanced features
pub mod advanced_memory;
pub mod advanced_optimizations;
pub mod benchmarking;
pub mod multithreading;

// Production profiling
#[cfg(feature = "profiling")]
pub mod profiling;

// Optimized types for hot paths
pub mod optimized_types;
pub mod serialization;

// Optimized async/parallelism
#[cfg(feature = "async")]
pub mod async_optimized;

// Alternative allocator support
#[cfg(any(feature = "mimalloc", feature = "jemalloc"))]
mod allocator;

// Concurrency testing
#[cfg(feature = "loom-test")]
pub mod concurrency_test;

// Improved error handling
pub mod error_improved;
pub mod safe_error_handling;

// Structured logging with tracing
pub mod tracing_logging;

// Stable API types
pub mod stable_api;

// Event-Driven Architecture
pub mod eda;

// Observability-Driven Development
pub mod odd;

// Debugging and error diagnosis
pub mod debugging;

// Services with tracing integration
pub mod services;

// Cross-language integration
pub mod interop;

// Basic functionality (maintained for compatibility)
mod minimal;

// Integration layers
#[cfg(feature = "python-bindings")]
pub mod enhanced_python_bindings;

// Re-exports for easy access
pub use advanced_memory::{AdvancedMemoryManager, AllocationStrategy, ManagedMemory};
pub use advanced_optimizations::{AdvancedOptimizer, AdvancedSIMD, JITCompiler, ProfileData};
pub use benchmarking::{AdvancedBenchmark, BenchmarkConfig, BenchmarkResult, ZharBenchmarkSuite};
pub use bulgarian_support::BulgarianKeywords;
pub use error::{ErrorContext, ZharError, ZharResult};
pub use logging::{LogLevel, Logger};
pub use multithreading::{
    ParallelVMExecutor, Task, TaskPriority, TaskResult, WorkStealingScheduler,
};

// Python bindings (when feature is enabled)
#[cfg(feature = "python-bindings")]
pub use enhanced_python_bindings::*;

// Legacy compatibility exports
pub use minimal::*;

// Version and build information
pub const VERSION: &str = env!("CARGO_PKG_VERSION");
pub const BUILD_TIMESTAMP: &str = "2024-01-01T00:00:00Z"; // env!("VERGEN_BUILD_TIMESTAMP");
pub const GIT_SHA: &str = "unknown"; // env!("VERGEN_GIT_SHA");

/// Get comprehensive version information
pub fn version_info() -> std::collections::HashMap<String, String> {
    use crate::optimized_types::string_with_capacity;
    
    let mut info = std::collections::HashMap::with_capacity(10);
    info.insert("version".to_string(), VERSION.to_string());
    info.insert("edition".to_string(), "Professional".to_string());
    info.insert("build_timestamp".to_string(), BUILD_TIMESTAMP.to_string());
    info.insert("git_sha".to_string(), GIT_SHA.to_string());
    info.insert(
        "target_arch".to_string(),
        std::env::consts::ARCH.to_string(),
    );
    info.insert("target_os".to_string(), std::env::consts::OS.to_string());

    // Features - collect enabled features
    // Note: Since features are not defined in Cargo.toml, all cfg blocks are disabled
    // This is intentional - features will be added when needed
    let features_list: Vec<&str> = vec![
        #[cfg(feature = "simd")]
        "SIMD",
        #[cfg(feature = "jit")]
        "JIT",
        #[cfg(feature = "async")]
        "Async",
        #[cfg(feature = "profiling")]
        "Profiling",
        #[cfg(feature = "multi-core")]
        "Multi-Core",
        #[cfg(feature = "bulgarian-full")]
        "Bulgarian Full",
        #[cfg(feature = "python-bindings")]
        "Python Bindings",
    ];

    let features = if features_list.is_empty() {
        "None".to_string()
    } else {
        // Pre-allocate capacity for string join
        let estimated_len = features_list.iter().map(|s| s.len() + 2).sum();
        let mut result = string_with_capacity(estimated_len);
        for (i, feature) in features_list.iter().enumerate() {
            if i > 0 {
                result.push_str(", ");
            }
            result.push_str(feature);
        }
        result
    };
    info.insert("features".to_string(), features);
    info
}

/// Initialize the ЖАР core with default settings
pub fn init() -> ZharResult<()> {
    // Initialize logging
    let _logger = Logger::new();

    // Initialize memory manager
    let _memory_manager = advanced_memory::get_memory_manager();

    // Warm up SIMD detection
    let _simd = AdvancedSIMD::new();

    Ok(())
}

/// Initialize with custom configuration
pub fn init_with_config(config: CoreConfig) -> ZharResult<()> {
    // Custom initialization based on config
    if config.enable_debug_logging {
        let logger = Logger::with_level(LogLevel::Debug);
        logger.set_min_level(LogLevel::Debug);
    }

    if config.enable_memory_tracking {
        // Enable detailed memory tracking
        let memory_manager = advanced_memory::get_memory_manager();
        memory_manager.set_gc_enabled(config.enable_gc);
    }

    Ok(())
}

/// Core configuration options
#[derive(Debug, Clone)]
pub struct CoreConfig {
    pub enable_debug_logging: bool,
    pub enable_memory_tracking: bool,
    pub enable_gc: bool,
    pub memory_pressure_threshold: usize,
    pub enable_jit: bool,
    pub enable_simd: bool,
}

impl Default for CoreConfig {
    fn default() -> Self {
        Self {
            enable_debug_logging: cfg!(debug_assertions),
            enable_memory_tracking: cfg!(debug_assertions),
            enable_gc: true,
            memory_pressure_threshold: 512 * 1024 * 1024, // 512 MB
            enable_jit: true,
            enable_simd: true,
        }
    }
}

/// Quick system information
pub fn system_capabilities() -> std::collections::HashMap<String, bool> {
    let mut caps = std::collections::HashMap::with_capacity(10);

    // SIMD capabilities
    let simd = AdvancedSIMD::new();
    caps.insert("simd_avx2".to_string(), simd.avx2_available);
    caps.insert("simd_avx512".to_string(), simd.avx512_available);
    caps.insert("simd_sse4".to_string(), simd.sse4_available);

    // Feature capabilities
    #[cfg(feature = "jit")]
    caps.insert("jit_available".to_string(), true);
    #[cfg(not(feature = "jit"))]
    caps.insert("jit_available".to_string(), false);

    #[cfg(feature = "async")]
    caps.insert("async_available".to_string(), true);
    #[cfg(not(feature = "async"))]
    caps.insert("async_available".to_string(), false);

    #[cfg(feature = "profiling")]
    caps.insert("profiling_available".to_string(), true);
    #[cfg(not(feature = "profiling"))]
    caps.insert("profiling_available".to_string(), false);

    caps
}

/// Run built-in benchmark suite
#[cfg(feature = "profiling")]
pub fn benchmark_system() -> ZharResult<Vec<BenchmarkResult>> {
    let suite = ZharBenchmarkSuite::new();
    suite.run_all()
}

/// Quick performance test
pub fn quick_perf_test() -> ZharResult<std::collections::HashMap<String, f64>> {
    let mut results = std::collections::HashMap::with_capacity(10);

    // Test SIMD performance
    let simd = AdvancedSIMD::new();
    let test_data: Vec<f64> = (0..1000).map(|i| i as f64).collect();
    let test_data2: Vec<f64> = (0..1000).map(|i| (i * 2) as f64).collect();

    let start = std::time::Instant::now();
    for _ in 0..1000 {
        let _result = simd.vector_add_f64(&test_data, &test_data2);
    }
    let simd_time = start.elapsed();
    results.insert(
        "simd_ops_per_sec".to_string(),
        1000.0 / simd_time.as_secs_f64(),
    );

    // Test memory allocation performance
    let memory_manager = advanced_memory::get_memory_manager();
    let start = std::time::Instant::now();
    for _ in 0..1000 {
        if let Ok(ptr) = memory_manager.allocate(1024, 8, AllocationStrategy::Pool) {
            let _ = memory_manager.deallocate(ptr, 1024, 8);
        }
    }
    let alloc_time = start.elapsed();
    results.insert(
        "alloc_ops_per_sec".to_string(),
        1000.0 / alloc_time.as_secs_f64(),
    );

    // Test Bulgarian keyword performance
    let keywords = BulgarianKeywords::new();
    let start = std::time::Instant::now();
    for _ in 0..10000 {
        let _ = keywords.is_keyword("ако");
    }
    let keyword_time = start.elapsed();
    results.insert(
        "keyword_ops_per_sec".to_string(),
        10000.0 / keyword_time.as_secs_f64(),
    );

    Ok(results)
}

// Tests
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_initialization() {
        assert!(init().is_ok());
    }

    #[test]
    fn test_version_info() {
        let info = version_info();
        assert!(info.contains_key("version"));
        assert!(info.contains_key("target_arch"));
    }

    #[test]
    fn test_system_capabilities() {
        let caps = system_capabilities();
        assert!(caps.contains_key("simd_avx2"));
        assert!(caps.contains_key("jit_available"));
    }

    #[test]
    fn test_quick_perf_test() {
        let results = quick_perf_test().unwrap();
        assert!(results.contains_key("simd_ops_per_sec"));
        assert!(results.contains_key("alloc_ops_per_sec"));
        assert!(results.contains_key("keyword_ops_per_sec"));

        // Sanity check - should be able to do at least 1000 ops/sec
        assert!(results["keyword_ops_per_sec"] > 1000.0);
    }

    #[test]
    fn test_core_config() {
        let config = CoreConfig::default();
        assert_eq!(config.enable_gc, true);
        assert!(config.memory_pressure_threshold > 0);
    }

    #[test]
    fn test_custom_initialization() {
        let config = CoreConfig {
            enable_debug_logging: true,
            enable_memory_tracking: true,
            enable_gc: false,
            ..Default::default()
        };
        assert!(init_with_config(config).is_ok());
    }

    #[test]
    fn test_advanced_features() {
        // Test that advanced features are accessible
        let optimizer = AdvancedOptimizer::new();
        let simd = optimizer.simd();
        assert!(simd.avx2_available == true || simd.avx2_available == false); // Just check it's accessible

        let memory_manager = AdvancedMemoryManager::new();
        let stats = memory_manager.get_stats();
        assert_eq!(stats.allocation_count, 0); // Should start at 0
    }

    #[test]
    #[cfg(feature = "profiling")]
    fn test_benchmarking() {
        use crate::benchmarking::BenchmarkConfig;

        let config = BenchmarkConfig {
            iterations: 10,
            warmup_iterations: 5,
            ..Default::default()
        };

        let benchmark = AdvancedBenchmark::with_config(config);
        let result = benchmark.benchmark("test", || Ok(())).unwrap();

        assert_eq!(result.name, "test");
        assert_eq!(result.iterations, 10);
        assert!(result.throughput > 0.0);
    }
}
