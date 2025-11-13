//! Allocator benchmark for testing mimalloc/jemalloc
//!
//! This module provides benchmarks for testing different allocators
//! against real workloads.

use std::time::{Duration, Instant};

#[allow(unused_imports)]
use std::collections::HashMap;

/// Allocator benchmark results
#[derive(Debug, Clone)]
pub struct AllocatorBenchmarkResult {
    pub allocator_name: String,
    pub total_time: Duration,
    pub allocations: usize,
    pub deallocations: usize,
    pub peak_memory: usize,
    pub throughput: f64, // allocations per second
}

/// Allocator benchmark
pub struct AllocatorBenchmark {
    iterations: usize,
    allocation_size: usize,
    allocation_count: usize,
}

impl AllocatorBenchmark {
    /// Create new allocator benchmark
    pub fn new(iterations: usize, allocation_size: usize, allocation_count: usize) -> Self {
        Self {
            iterations,
            allocation_size,
            allocation_count,
        }
    }

    /// Run benchmark with system allocator
    pub fn benchmark_system(&self) -> AllocatorBenchmarkResult {
        let start = Instant::now();
        let mut allocations = 0;
        let mut deallocations = 0;
        let mut peak_memory = 0;

        for _ in 0..self.iterations {
            let mut vecs = Vec::new();
            for _ in 0..self.allocation_count {
                let vec = vec![0u8; self.allocation_size];
                allocations += 1;
                peak_memory = peak_memory.max(vec.len());
                vecs.push(vec);
            }
            deallocations += vecs.len();
        }

        let total_time = start.elapsed();
        let throughput = (allocations as f64) / total_time.as_secs_f64();

        AllocatorBenchmarkResult {
            allocator_name: "system".to_string(),
            total_time,
            allocations,
            deallocations,
            peak_memory,
            throughput,
        }
    }

    /// Run benchmark with mimalloc
    #[cfg(feature = "mimalloc")]
    pub fn benchmark_mimalloc(&self) -> AllocatorBenchmarkResult {
        // Same as system allocator, but mimalloc is set as global allocator
        self.benchmark_system()
    }

    /// Run benchmark with jemalloc
    #[cfg(feature = "jemalloc")]
    pub fn benchmark_jemalloc(&self) -> AllocatorBenchmarkResult {
        // Same as system allocator, but jemalloc is set as global allocator
        self.benchmark_system()
    }

    /// Run all benchmarks and compare
    pub fn run_all(&self) -> Vec<AllocatorBenchmarkResult> {
        let mut results = Vec::new();

        // System allocator
        results.push(self.benchmark_system());

        // mimalloc
        #[cfg(feature = "mimalloc")]
        {
            results.push(self.benchmark_mimalloc());
        }

        // jemalloc
        #[cfg(feature = "jemalloc")]
        {
            results.push(self.benchmark_jemalloc());
        }

        results
    }

    /// Compare allocators and return best
    pub fn compare_allocators(&self) -> (String, Vec<AllocatorBenchmarkResult>) {
        let results = self.run_all();
        
        let best = results
            .iter()
            .max_by(|a, b| a.throughput.partial_cmp(&b.throughput).unwrap())
            .map(|r| r.allocator_name.clone())
            .unwrap_or_else(|| "system".to_string());

        (best, results)
    }
}

/// Real workload benchmark
pub struct RealWorkloadBenchmark {
    simd_iterations: usize,
    keyword_checks: usize,
    memory_allocations: usize,
}

impl RealWorkloadBenchmark {
    /// Create new real workload benchmark
    pub fn new(simd_iterations: usize, keyword_checks: usize, memory_allocations: usize) -> Self {
        Self {
            simd_iterations,
            keyword_checks,
            memory_allocations,
        }
    }

    /// Run benchmark with real workload
    pub fn run(&self) -> AllocatorBenchmarkResult {
        use crate::advanced_optimizations::AdvancedSIMD;
        use crate::bulgarian_support::BulgarianKeywords;
        use crate::advanced_memory::AdvancedMemoryManager;

        let start = Instant::now();
        let mut allocations = 0;
        let mut deallocations = 0;
        let mut peak_memory = 0;

        // SIMD operations
        let simd = AdvancedSIMD::new();
        let a: Vec<f64> = (0..1000).map(|i| i as f64).collect();
        let b: Vec<f64> = (0..1000).map(|i| (i * 2) as f64).collect();
        
        for _ in 0..self.simd_iterations {
            let result = simd.vector_add_f64(&a, &b);
            allocations += 1;
            peak_memory = peak_memory.max(result.len() * std::mem::size_of::<f64>());
            deallocations += 1;
        }

        // Bulgarian keywords
        let keywords = BulgarianKeywords::new();
        for _ in 0..self.keyword_checks {
            let _ = keywords.is_keyword("ако");
        }

        // Memory allocations
        let memory_manager = AdvancedMemoryManager::new();
        for _ in 0..self.memory_allocations {
            if let Ok(_) = memory_manager.allocate(64, 8, crate::advanced_memory::AllocationStrategy::Pool) {
                allocations += 1;
            }
        }
        deallocations += self.memory_allocations;

        let total_time = start.elapsed();
        let throughput = (allocations as f64) / total_time.as_secs_f64();

        AllocatorBenchmarkResult {
            allocator_name: "real_workload".to_string(),
            total_time,
            allocations,
            deallocations,
            peak_memory,
            throughput,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_allocator_benchmark() {
        let benchmark = AllocatorBenchmark::new(100, 64, 1000);
        let results = benchmark.run_all();
        assert!(!results.is_empty());
    }

    #[test]
    fn test_real_workload_benchmark() {
        let benchmark = RealWorkloadBenchmark::new(1000, 10000, 1000);
        let result = benchmark.run();
        assert!(result.throughput > 0.0);
    }
}

