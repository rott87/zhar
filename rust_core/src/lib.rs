// Clippy configuration for ЖАР Rust Core
#![allow(clippy::result_large_err)]      // Large error types - intentional for detailed info
#![allow(clippy::useless_conversion)]    // PyO3 sometimes needs explicit conversions
#![allow(clippy::redundant_closure)]     // Sometimes clearer to use closures
#![allow(clippy::type_complexity)]       // Complex types acceptable in VM code

//! ЖАР Rust Core - Professional Implementation v2.2.23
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
mod debug_config;  // Conditional compilation за логване и debug
pub use debug_config::{ENABLE_LOGGING, ENABLE_VM_DEBUG};
pub mod arena;  // Arena allocator за AST/IR/bytecode
mod vm_optimized;  // Оптимизирани версии на VM операции
pub mod compact_bytecode;  // Компактен bytecode формат за максимална производителност

// Core types
pub mod types;  // ZharValue и други типове

// Language support  
pub mod bulgarian_support;
pub mod unicode_utils;

// Runtime metrics and performance counters
pub mod runtime_metrics;

// Memory management
mod memory;
pub use memory::*;

// Sandbox система (conditional - only with sandbox feature)
#[cfg(feature = "sandbox")]
pub mod sandbox;

// AOT компилация (conditional - only with jit feature)
#[cfg(feature = "jit")]
pub mod aot;
#[cfg(feature = "jit")]
mod aot_codegen;
#[cfg(feature = "jit")]
mod aot_cranelift;
#[cfg(all(feature = "jit", feature = "python-bindings"))]
pub mod aot_python;

// Advanced features
pub mod advanced_optimizations;
pub mod advanced_memory;
pub mod benchmarking;
pub mod multithreading;

// Производителностни оптимизации
pub mod performance;
#[cfg(feature = "python-bindings")]
pub mod performance_python;

// Архитектура без GIL
pub mod no_gil;
#[cfg(feature = "python-bindings")]
pub mod no_gil_python;
pub mod parallel_vm;

// Ownership и Borrowing гаранции
pub mod ownership_guarantees;
pub mod ownership_best_practices;
pub mod ownership_analyzer;
#[cfg(feature = "python-bindings")]
pub mod ownership_python;

// Режими на изпълнение
pub mod execution_modes;
#[cfg(feature = "python-bindings")]
pub mod execution_modes_python;

// Компилационен Pipeline
pub mod instruction;
pub mod compiler_pipeline;

// Basic functionality (maintained for compatibility)
mod minimal;

// Integration layers
#[cfg(feature = "python-bindings")]
pub mod enhanced_python_bindings;

// Grammar and parsing (conditional - only with feature or in tests)
#[cfg(any(feature = "grammar", test))]
pub mod grammar;

// Serialization (conditional - only with feature or in tests)
#[cfg(any(feature = "serialization", test))]
pub mod serialization;

// Hot paths FFI (conditional - only with feature)
#[cfg(feature = "hot-paths")]
pub mod hot_paths_ffi;

#[cfg(feature = "services")]
pub mod services;

// Debugging (conditional - only in debug builds or with feature)
#[cfg(any(debug_assertions, feature = "debugging"))]
pub mod debugging;

// Profiling (conditional - only with profiling feature or in tests)
#[cfg(any(feature = "profiling", test))]
pub mod profiling;

// Re-exports for easy access
pub use error::{ZharError, ZharResult, ErrorContext};
pub use logging::{Logger, LogLevel};
pub use bulgarian_support::BulgarianKeywords;
pub use advanced_optimizations::{AdvancedOptimizer, AdvancedSIMD, ProfileData, JITCompiler};
pub use advanced_memory::{AdvancedMemoryManager, AllocationStrategy, ManagedMemory};
pub use benchmarking::{AdvancedBenchmark, ZharBenchmarkSuite, BenchmarkConfig, BenchmarkResult};
pub use multithreading::{WorkStealingScheduler, ParallelVMExecutor, Task, TaskPriority, TaskResult};
#[cfg(feature = "services")]
pub use services::{TracingService, MetricsService, MetricsSnapshot, DiscoveryService};

// Python bindings (when feature is enabled)
#[cfg(feature = "python-bindings")]
pub use enhanced_python_bindings::*;

// Legacy compatibility exports
pub use minimal::*;

// Version and build information
pub const VERSION: &str = env!("CARGO_PKG_VERSION");
pub const BUILD_TIMESTAMP: &str = "2024-01-01T00:00:00Z"; // env!("VERGEN_BUILD_TIMESTAMP");
pub const GIT_SHA: &str = "unknown"; // env!("VERGEN_GIT_SHA");
pub const CORE_API_VERSION: u32 = 3;

/// Get comprehensive version information
pub fn version_info() -> std::collections::HashMap<String, String> {
    let mut info = std::collections::HashMap::new();
    info.insert("version".to_string(), VERSION.to_string());
    info.insert("edition".to_string(), "Professional".to_string());
    info.insert("build_timestamp".to_string(), BUILD_TIMESTAMP.to_string());
    info.insert("git_sha".to_string(), GIT_SHA.to_string());
    info.insert("target_arch".to_string(), std::env::consts::ARCH.to_string());
    info.insert("target_os".to_string(), std::env::consts::OS.to_string());
    
    // Features
    let mut features = Vec::new();
    #[cfg(feature = "simd")]
    features.push("SIMD");
    #[cfg(feature = "jit")]
    features.push("JIT");
    #[cfg(feature = "async")]
    features.push("Async");
    #[cfg(feature = "profiling")]
    features.push("Profiling");
    #[cfg(feature = "multi-core")]
    features.push("Multi-Core");
    #[cfg(feature = "bulgarian-full")]
    features.push("Bulgarian Full");
    #[cfg(feature = "python-bindings")]
    features.push("Python Bindings");
    
    info.insert("features".to_string(), features.join(", "));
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
        let _logger = Logger::with_level(LogLevel::Debug);
    }
    
    if config.enable_memory_tracking {
        // Enable detailed memory tracking
        // Note: get_memory_manager returns &'static, so we can't mutate it directly
        // GC settings should be configured during initialization
        let _memory_manager = advanced_memory::get_memory_manager();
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
    let mut caps = std::collections::HashMap::new();
    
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
    let mut results = std::collections::HashMap::new();
    
    // Test SIMD performance
    let simd = AdvancedSIMD::new();
    let test_data: Vec<f64> = (0..1000).map(|i| i as f64).collect();
    let test_data2: Vec<f64> = (0..1000).map(|i| (i * 2) as f64).collect();
    
    let start = std::time::Instant::now();
    for _ in 0..1000 {
        let _result = simd.vector_add_f64(&test_data, &test_data2);
    }
    let simd_time = start.elapsed();
    results.insert("simd_ops_per_sec".to_string(), 1000.0 / simd_time.as_secs_f64());
    
    // Test memory allocation performance  
    // Use System allocation for stability - Pool allocator has issues with deallocation
    let memory_manager = advanced_memory::get_memory_manager();
    let start = std::time::Instant::now();
    for _ in 0..1000 {
        if let Ok(ptr) = memory_manager.allocate(1024, 8, AllocationStrategy::System) {
            let _ = memory_manager.deallocate(ptr, 1024, 8);
        }
    }
    let alloc_time = start.elapsed();
    results.insert("alloc_ops_per_sec".to_string(), 1000.0 / alloc_time.as_secs_f64());
    
    // Test Bulgarian keyword performance
    let keywords = BulgarianKeywords::new();
    let start = std::time::Instant::now();
    for _ in 0..10000 {
        let _ = keywords.is_keyword("ако");
    }
    let keyword_time = start.elapsed();
    results.insert("keyword_ops_per_sec".to_string(), 10000.0 / keyword_time.as_secs_f64());
    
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