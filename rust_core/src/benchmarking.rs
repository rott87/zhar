use crate::advanced_memory::{AdvancedMemoryManager, AllocationStrategy};
/// Comprehensive Benchmarking System for ЖАР Core
///
/// This module provides extensive benchmarking capabilities including:
/// - Performance regression testing
/// - Memory usage profiling  
/// - Cross-platform performance comparison
/// - Real-world workload simulation
/// - Automated performance reporting
use crate::advanced_optimizations::{AdvancedOptimizer, AdvancedSIMD};
use crate::bulgarian_support::BulgarianKeywords;
use crate::error::{ZharError, ZharResult};

use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

/// Benchmark result with comprehensive metrics
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BenchmarkResult {
    pub name: String,
    pub duration: Duration,
    pub throughput: f64, // operations per second
    pub memory_usage: MemoryUsage,
    pub cpu_usage: f64, // percentage
    pub iterations: usize,
    pub error_rate: f64, // percentage of failed operations
    pub percentiles: Percentiles,
    pub metadata: HashMap<String, String>,
}

/// Memory usage statistics during benchmark
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MemoryUsage {
    pub peak_rss: usize,         // Peak resident set size
    pub peak_heap: usize,        // Peak heap usage
    pub total_allocated: usize,  // Total bytes allocated
    pub allocation_count: usize, // Number of allocations
    pub gc_count: usize,         // Garbage collection runs
    pub fragmentation: f64,      // Memory fragmentation ratio
}

/// Performance percentiles
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Percentiles {
    pub p50: Duration, // Median
    pub p90: Duration, // 90th percentile
    pub p95: Duration, // 95th percentile
    pub p99: Duration, // 99th percentile
    pub min: Duration, // Minimum time
    pub max: Duration, // Maximum time
}

impl Default for MemoryUsage {
    fn default() -> Self {
        Self {
            peak_rss: 0,
            peak_heap: 0,
            total_allocated: 0,
            allocation_count: 0,
            gc_count: 0,
            fragmentation: 0.0,
        }
    }
}

impl Default for Percentiles {
    fn default() -> Self {
        Self {
            p50: Duration::ZERO,
            p90: Duration::ZERO,
            p95: Duration::ZERO,
            p99: Duration::ZERO,
            min: Duration::ZERO,
            max: Duration::ZERO,
        }
    }
}

/// Benchmark configuration
#[derive(Debug, Clone)]
pub struct BenchmarkConfig {
    pub iterations: usize,
    pub warmup_iterations: usize,
    pub parallel: bool,
    pub measure_memory: bool,
    pub timeout: Option<Duration>,
    pub target_throughput: Option<f64>,
    pub variance_threshold: f64, // Maximum allowed variance (0.0-1.0)
}

impl Default for BenchmarkConfig {
    fn default() -> Self {
        Self {
            iterations: 10000,
            warmup_iterations: 1000,
            parallel: false,
            measure_memory: true,
            timeout: Some(Duration::from_secs(30)),
            target_throughput: None,
            variance_threshold: 0.1, // 10% variance
        }
    }
}

/// Main benchmarking framework
pub struct AdvancedBenchmark {
    memory_manager: Arc<AdvancedMemoryManager>,
    optimizer: Arc<Mutex<AdvancedOptimizer>>,
    results: Arc<Mutex<Vec<BenchmarkResult>>>,
    config: BenchmarkConfig,
}

impl AdvancedBenchmark {
    /// Create new benchmark instance
    pub fn new() -> Self {
        Self {
            memory_manager: Arc::new(AdvancedMemoryManager::new()),
            optimizer: Arc::new(Mutex::new(AdvancedOptimizer::new())),
            results: Arc::new(Mutex::new(Vec::new())),
            config: BenchmarkConfig::default(),
        }
    }

    /// Create benchmark with custom configuration
    pub fn with_config(config: BenchmarkConfig) -> Self {
        Self {
            memory_manager: Arc::new(AdvancedMemoryManager::new()),
            optimizer: Arc::new(Mutex::new(AdvancedOptimizer::new())),
            results: Arc::new(Mutex::new(Vec::new())),
            config,
        }
    }

    /// Run a benchmark with the given name and operation
    pub fn benchmark<F>(&self, name: &str, operation: F) -> ZharResult<BenchmarkResult>
    where
        F: Fn() -> ZharResult<()> + Send + Sync,
    {
        println!("🏁 Running benchmark: {}", name);

        // Warmup phase
        if self.config.warmup_iterations > 0 {
            self.warmup(&operation)?;
        }

        // Main benchmark
        let mut timings = Vec::with_capacity(self.config.iterations);
        let mut errors = 0;
        let memory_start = self.get_memory_usage();
        let benchmark_start = Instant::now();

        if self.config.parallel {
            // Parallel execution
            let results: Vec<_> = (0..self.config.iterations)
                .into_par_iter()
                .map(|_| {
                    let start = Instant::now();
                    let result = operation();
                    let duration = start.elapsed();
                    (duration, result.is_err())
                })
                .collect();

            for (duration, is_error) in results {
                timings.push(duration);
                if is_error {
                    errors += 1;
                }
            }
        } else {
            // Sequential execution
            for _ in 0..self.config.iterations {
                let start = Instant::now();
                let result = operation();
                let duration = start.elapsed();

                timings.push(duration);
                if result.is_err() {
                    errors += 1;
                }

                // Check timeout
                if let Some(timeout) = self.config.timeout {
                    if benchmark_start.elapsed() > timeout {
                        return Err(ZharError::runtime(format!(
                            "Benchmark '{}' exceeded timeout of {:?}",
                            name, timeout
                        )));
                    }
                }
            }
        }

        let total_duration = benchmark_start.elapsed();
        let memory_end = self.get_memory_usage();

        // Calculate statistics
        let percentiles = self.calculate_percentiles(&timings);
        let throughput = self.config.iterations as f64 / total_duration.as_secs_f64();
        let error_rate = errors as f64 / self.config.iterations as f64;

        let memory_usage = MemoryUsage {
            peak_rss: memory_end.peak_rss.max(memory_start.peak_rss),
            peak_heap: memory_end.peak_heap.max(memory_start.peak_heap),
            total_allocated: memory_end.total_allocated - memory_start.total_allocated,
            allocation_count: memory_end.allocation_count - memory_start.allocation_count,
            gc_count: memory_end.gc_count - memory_start.gc_count,
            fragmentation: memory_end.fragmentation,
        };

        // Create result
        let result = BenchmarkResult {
            name: name.to_string(),
            duration: total_duration,
            throughput,
            memory_usage,
            cpu_usage: self.estimate_cpu_usage(&total_duration),
            iterations: self.config.iterations,
            error_rate,
            percentiles,
            metadata: self.collect_metadata(),
        };

        // Store result
        self.results.lock().unwrap().push(result.clone());

        println!(
            "✅ Benchmark '{}' completed: {:.2} ops/sec",
            name, throughput
        );

        Ok(result)
    }

    /// Warmup phase to stabilize JIT and caches
    fn warmup<F>(&self, operation: &F) -> ZharResult<()>
    where
        F: Fn() -> ZharResult<()>,
    {
        println!(
            "🔥 Warming up ({} iterations)...",
            self.config.warmup_iterations
        );

        for _ in 0..self.config.warmup_iterations {
            let _ = operation();
        }

        // Force GC to start with clean slate
        self.memory_manager.force_gc();

        Ok(())
    }

    /// Calculate performance percentiles
    fn calculate_percentiles(&self, timings: &[Duration]) -> Percentiles {
        if timings.is_empty() {
            return Percentiles::default();
        }

        let mut sorted_timings = timings.to_vec();
        sorted_timings.sort();

        let len = sorted_timings.len();

        Percentiles {
            min: sorted_timings[0],
            max: sorted_timings[len - 1],
            p50: sorted_timings[len / 2],
            p90: sorted_timings[(len * 90) / 100],
            p95: sorted_timings[(len * 95) / 100],
            p99: sorted_timings[(len * 99) / 100],
        }
    }

    /// Get current memory usage
    fn get_memory_usage(&self) -> MemoryUsage {
        let stats = self.memory_manager.get_stats();

        MemoryUsage {
            peak_rss: get_peak_rss(),
            peak_heap: stats.peak_usage,
            total_allocated: stats.total_allocated,
            allocation_count: stats.allocation_count,
            gc_count: stats.gc_runs,
            fragmentation: stats.fragmentation_ratio,
        }
    }

    /// Estimate CPU usage (simplified)
    fn estimate_cpu_usage(&self, duration: &Duration) -> f64 {
        // This is a simplified estimation
        // In a real implementation, you'd measure actual CPU time
        let seconds = duration.as_secs_f64();
        if seconds > 0.0 {
            (self.config.iterations as f64 / seconds / 1000000.0 * 100.0).min(100.0)
        } else {
            0.0
        }
    }

    /// Collect benchmark metadata
    fn collect_metadata(&self) -> HashMap<String, String> {
        let mut metadata = HashMap::new();

        metadata.insert("rust_version".to_string(), "1.80+".to_string()); // env!("RUSTC_VERSION")
        metadata.insert(
            "target_arch".to_string(),
            std::env::consts::ARCH.to_string(),
        );
        metadata.insert("target_os".to_string(), std::env::consts::OS.to_string());
        metadata.insert("timestamp".to_string(), chrono::Utc::now().to_rfc3339());
        metadata.insert("cpu_count".to_string(), num_cpus::get().to_string());

        // SIMD capabilities
        let simd = AdvancedSIMD::new();
        metadata.insert("simd_avx2".to_string(), simd.avx2_available.to_string());
        metadata.insert("simd_avx512".to_string(), simd.avx512_available.to_string());
        metadata.insert("simd_sse4".to_string(), simd.sse4_available.to_string());

        metadata
    }

    /// Get all benchmark results
    pub fn get_results(&self) -> Vec<BenchmarkResult> {
        self.results.lock().unwrap().clone()
    }

    /// Clear all results
    pub fn clear_results(&self) {
        self.results.lock().unwrap().clear();
    }

    /// Generate benchmark report
    pub fn generate_report(&self) -> String {
        let results = self.get_results();
        let mut report = String::new();

        report.push_str("# ЖАР Rust Core Performance Report\n\n");
        report.push_str(&format!(
            "Generated: {}\n",
            chrono::Utc::now().format("%Y-%m-%d %H:%M:%S UTC")
        ));
        report.push_str(&format!("Total benchmarks: {}\n\n", results.len()));

        // Summary table
        report.push_str("## Performance Summary\n\n");
        report.push_str(
            "| Benchmark | Throughput (ops/sec) | P95 Latency | Memory Peak | Error Rate |\n",
        );
        report.push_str(
            "|-----------|---------------------|-------------|-------------|------------|\n",
        );

        for result in &results {
            report.push_str(&format!(
                "| {} | {:.2} | {:?} | {} MB | {:.2}% |\n",
                result.name,
                result.throughput,
                result.percentiles.p95,
                result.memory_usage.peak_heap / 1024 / 1024,
                result.error_rate * 100.0
            ));
        }

        // Detailed results
        report.push_str("\n## Detailed Results\n\n");

        for result in &results {
            report.push_str(&format!("### {}\n\n", result.name));
            report.push_str(&format!(
                "- **Throughput**: {:.2} operations/second\n",
                result.throughput
            ));
            report.push_str(&format!("- **Total Duration**: {:?}\n", result.duration));
            report.push_str(&format!("- **Iterations**: {}\n", result.iterations));
            report.push_str(&format!(
                "- **Error Rate**: {:.2}%\n\n",
                result.error_rate * 100.0
            ));

            report.push_str("**Latency Percentiles:**\n");
            report.push_str(&format!("- P50 (median): {:?}\n", result.percentiles.p50));
            report.push_str(&format!("- P90: {:?}\n", result.percentiles.p90));
            report.push_str(&format!("- P95: {:?}\n", result.percentiles.p95));
            report.push_str(&format!("- P99: {:?}\n", result.percentiles.p99));
            report.push_str(&format!("- Min: {:?}\n", result.percentiles.min));
            report.push_str(&format!("- Max: {:?}\n\n", result.percentiles.max));

            report.push_str("**Memory Usage:**\n");
            report.push_str(&format!(
                "- Peak RSS: {} MB\n",
                result.memory_usage.peak_rss / 1024 / 1024
            ));
            report.push_str(&format!(
                "- Peak Heap: {} MB\n",
                result.memory_usage.peak_heap / 1024 / 1024
            ));
            report.push_str(&format!(
                "- Total Allocated: {} MB\n",
                result.memory_usage.total_allocated / 1024 / 1024
            ));
            report.push_str(&format!(
                "- Allocations: {}\n",
                result.memory_usage.allocation_count
            ));
            report.push_str(&format!("- GC Runs: {}\n", result.memory_usage.gc_count));
            report.push_str(&format!(
                "- Fragmentation: {:.2}%\n\n",
                result.memory_usage.fragmentation * 100.0
            ));
        }

        report
    }

    /// Export results to JSON
    pub fn export_json(&self) -> ZharResult<String> {
        let results = self.get_results();
        serde_json::to_string_pretty(&results).map_err(|e| {
            ZharError::io(
                format!("Failed to serialize results: {}", e),
                "serialize".to_string(),
            )
        })
    }

    /// Compare with baseline results
    pub fn compare_with_baseline(
        &self,
        baseline: &[BenchmarkResult],
    ) -> Vec<PerformanceComparison> {
        let current = self.get_results();
        let mut comparisons = Vec::new();

        for current_result in &current {
            if let Some(baseline_result) = baseline.iter().find(|b| b.name == current_result.name) {
                let throughput_change = (current_result.throughput - baseline_result.throughput)
                    / baseline_result.throughput;

                let latency_change = (current_result.percentiles.p95.as_nanos() as f64
                    - baseline_result.percentiles.p95.as_nanos() as f64)
                    / baseline_result.percentiles.p95.as_nanos() as f64;

                let memory_change = (current_result.memory_usage.peak_heap as f64
                    - baseline_result.memory_usage.peak_heap as f64)
                    / baseline_result.memory_usage.peak_heap as f64;

                comparisons.push(PerformanceComparison {
                    benchmark_name: current_result.name.clone(),
                    throughput_change,
                    latency_change,
                    memory_change,
                    regression: throughput_change < -0.05
                        || latency_change > 0.1
                        || memory_change > 0.2,
                });
            }
        }

        comparisons
    }
}

/// Performance comparison result
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PerformanceComparison {
    pub benchmark_name: String,
    pub throughput_change: f64, // Ratio change (+/-)
    pub latency_change: f64,    // Ratio change (+/-)
    pub memory_change: f64,     // Ratio change (+/-)
    pub regression: bool,       // True if performance regressed
}

impl Default for AdvancedBenchmark {
    fn default() -> Self {
        Self::new()
    }
}

/// Pre-defined benchmark suite for ЖАР core
pub struct ZharBenchmarkSuite {
    benchmark: AdvancedBenchmark,
}

// ZharBenchmarkSuite is safe to Send and Sync because all access to raw pointers
// is protected by RwLock/Mutex synchronization primitives
unsafe impl Send for ZharBenchmarkSuite {}
unsafe impl Sync for ZharBenchmarkSuite {}

// AdvancedBenchmark is safe to Send and Sync because all access to raw pointers
// is protected by RwLock/Mutex synchronization primitives
unsafe impl Send for AdvancedBenchmark {}
unsafe impl Sync for AdvancedBenchmark {}

impl ZharBenchmarkSuite {
    /// Create new benchmark suite
    pub fn new() -> Self {
        Self {
            benchmark: AdvancedBenchmark::new(),
        }
    }

    /// Run all core benchmarks
    pub fn run_all(&self) -> ZharResult<Vec<BenchmarkResult>> {
        let mut results = Vec::new();

        // SIMD operations benchmark
        results.push(self.benchmark_simd()?);

        // Memory allocation benchmark
        results.push(self.benchmark_memory_allocation()?);

        // Bulgarian keywords benchmark
        results.push(self.benchmark_bulgarian_keywords()?);

        // Parallel processing benchmark
        results.push(self.benchmark_parallel_processing()?);

        // JIT compilation benchmark
        results.push(self.benchmark_jit_compilation()?);

        // Garbage collection benchmark
        results.push(self.benchmark_garbage_collection()?);

        Ok(results)
    }

    /// Benchmark SIMD operations
    fn benchmark_simd(&self) -> ZharResult<BenchmarkResult> {
        let simd = AdvancedSIMD::new();
        let test_data: Vec<f64> = (0..1000).map(|i| i as f64).collect();
        let test_data2: Vec<f64> = (0..1000).map(|i| (i * 2) as f64).collect();

        self.benchmark.benchmark("SIMD Vector Addition", || {
            let _result = simd.vector_add_f64(&test_data, &test_data2);
            Ok(())
        })
    }

    /// Benchmark memory allocation
    fn benchmark_memory_allocation(&self) -> ZharResult<BenchmarkResult> {
        self.benchmark.benchmark("Memory Allocation", || {
            let _memory =
                self.benchmark
                    .memory_manager
                    .allocate(1024, 8, AllocationStrategy::System)?;
            Ok(())
        })
    }

    /// Benchmark Bulgarian keywords
    fn benchmark_bulgarian_keywords(&self) -> ZharResult<BenchmarkResult> {
        let keywords = BulgarianKeywords::new();
        let test_words = vec!["ако", "иначе", "за", "while", "function", "клас"];

        self.benchmark.benchmark("Bulgarian Keywords", || {
            for word in &test_words {
                let _ = keywords.is_keyword(word);
            }
            Ok(())
        })
    }

    /// Benchmark parallel processing
    fn benchmark_parallel_processing(&self) -> ZharResult<BenchmarkResult> {
        let data: Vec<i32> = (0..10000).collect();

        self.benchmark.benchmark("Parallel Processing", || {
            let _sum: i32 = data.par_iter().map(|x| x * x).sum();
            Ok(())
        })
    }

    /// Benchmark JIT compilation
    fn benchmark_jit_compilation(&self) -> ZharResult<BenchmarkResult> {
        let optimizer = self.benchmark.optimizer.clone();

        let optimizer_clone = optimizer.clone();
        self.benchmark.benchmark("JIT Compilation", || {
            let jit = {
                if let Ok(opt) = optimizer_clone.lock() {
                    opt.jit().clone() // Clone Arc to extend lifetime
                } else {
                    return Ok(());
                }
            };
            let bytecode = vec![0x01, 0x02, 0x03, 0x04]; // Sample bytecode
            if let Ok(mut compiler) = jit.lock() {
                let _compiled = compiler.compile_function("test_function".to_string(), &bytecode);
            }
            Ok(())
        })
    }

    /// Benchmark garbage collection
    fn benchmark_garbage_collection(&self) -> ZharResult<BenchmarkResult> {
        self.benchmark.benchmark("Garbage Collection", || {
            // Allocate some memory to trigger GC
            for _ in 0..100 {
                let _memory =
                    self.benchmark
                        .memory_manager
                        .allocate(1024, 8, AllocationStrategy::Bump)?;
            }

            // Force GC
            self.benchmark.memory_manager.force_gc();
            Ok(())
        })
    }

    /// Get benchmark results
    pub fn get_results(&self) -> Vec<BenchmarkResult> {
        self.benchmark.get_results()
    }

    /// Generate comprehensive report
    pub fn generate_report(&self) -> String {
        self.benchmark.generate_report()
    }

    /// Export results to JSON
    pub fn export_json(&self) -> ZharResult<String> {
        self.benchmark.export_json()
    }
}

impl Default for ZharBenchmarkSuite {
    fn default() -> Self {
        Self::new()
    }
}

/// Utility function to get peak RSS memory usage
fn get_peak_rss() -> usize {
    #[cfg(unix)]
    {
        unsafe {
            let mut rusage: libc::rusage = std::mem::zeroed();
            if libc::getrusage(libc::RUSAGE_SELF, &mut rusage) == 0 {
                rusage.ru_maxrss as usize * 1024 // Convert from KB to bytes
            } else {
                0
            }
        }
    }
    #[cfg(not(unix))]
    {
        // Fallback for non-Unix systems
        0
    }
}

/// Macro for easy benchmarking
#[macro_export]
macro_rules! bench {
    ($name:expr, $iterations:expr, $code:block) => {{
        let config = $crate::benchmarking::BenchmarkConfig {
            iterations: $iterations,
            ..Default::default()
        };
        let benchmark = $crate::benchmarking::AdvancedBenchmark::with_config(config);
        benchmark.benchmark($name, || {
            $code;
            Ok(())
        })
    }};
}

/// Macro for parallel benchmarking
#[macro_export]
macro_rules! bench_parallel {
    ($name:expr, $iterations:expr, $code:block) => {{
        let config = $crate::benchmarking::BenchmarkConfig {
            iterations: $iterations,
            parallel: true,
            ..Default::default()
        };
        let benchmark = $crate::benchmarking::AdvancedBenchmark::with_config(config);
        benchmark.benchmark($name, || {
            $code;
            Ok(())
        })
    }};
}

// Additional dependencies
use chrono;
use num_cpus;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_benchmark_creation() {
        let benchmark = AdvancedBenchmark::new();
        assert!(benchmark.get_results().is_empty());
    }

    #[test]
    fn test_simple_benchmark() {
        let benchmark = AdvancedBenchmark::with_config(BenchmarkConfig {
            iterations: 100,
            warmup_iterations: 10,
            ..Default::default()
        });

        let result = benchmark
            .benchmark("test_operation", || {
                std::thread::sleep(Duration::from_micros(1));
                Ok(())
            })
            .unwrap();

        assert_eq!(result.name, "test_operation");
        assert_eq!(result.iterations, 100);
        assert!(result.throughput > 0.0);
    }

    #[test]
    fn test_benchmark_suite() {
        let suite = ZharBenchmarkSuite::new();
        // Don't run full suite in tests as it's expensive
        // Just test creation
        assert!(suite.get_results().is_empty());
    }

    #[test]
    fn test_percentile_calculation() {
        let benchmark = AdvancedBenchmark::new();
        let timings = vec![
            Duration::from_millis(1),
            Duration::from_millis(2),
            Duration::from_millis(3),
            Duration::from_millis(4),
            Duration::from_millis(5),
        ];

        let percentiles = benchmark.calculate_percentiles(&timings);
        assert_eq!(percentiles.min, Duration::from_millis(1));
        assert_eq!(percentiles.max, Duration::from_millis(5));
        assert_eq!(percentiles.p50, Duration::from_millis(3));
    }

    #[test]
    fn test_memory_usage_calculation() {
        let benchmark = AdvancedBenchmark::new();
        let usage = benchmark.get_memory_usage();
        // Just verify it doesn't crash
        // total_allocated is usize, so it's always >= 0
        let _ = usage.total_allocated;
    }

    #[test]
    fn test_benchmark_macros() {
        let result = bench!("macro_test", 10, {
            let _x = 42;
        });

        assert!(result.is_ok());
        let result = result.unwrap();
        assert_eq!(result.name, "macro_test");
        assert_eq!(result.iterations, 10);
    }
}
