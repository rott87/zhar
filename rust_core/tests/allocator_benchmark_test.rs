//! Allocator benchmark tests
//!
//! These tests compare different allocators against real workloads.

#[cfg(feature = "profiling")]
use zhar_core::profiling::allocator_benchmark::{AllocatorBenchmark, RealWorkloadBenchmark};

#[test]
#[cfg(feature = "profiling")]
fn test_allocator_benchmark() {
    let benchmark = AllocatorBenchmark::new(100, 64, 1000);
    let results = benchmark.run_all();
    
    assert!(!results.is_empty());
    
    // System allocator should always be present
    assert!(results.iter().any(|r| r.allocator_name == "system"));
}

#[test]
#[cfg(feature = "profiling")]
fn test_allocator_comparison() {
    let benchmark = AllocatorBenchmark::new(100, 64, 1000);
    let (best, results) = benchmark.compare_allocators();
    
    assert!(!best.is_empty());
    assert!(!results.is_empty());
    
    // Best allocator should have highest throughput
    let best_result = results.iter().find(|r| r.allocator_name == best).unwrap();
    for result in &results {
        assert!(best_result.throughput >= result.throughput);
    }
}

#[test]
#[cfg(feature = "profiling")]
fn test_real_workload_benchmark() {
    let benchmark = RealWorkloadBenchmark::new(1000, 10000, 1000);
    let result = benchmark.run();
    
    assert!(result.throughput > 0.0);
    assert!(result.allocations > 0);
    assert!(result.deallocations > 0);
}

#[tokio::test]
#[cfg(feature = "profiling")]
async fn test_allocator_benchmark_async() {
    let benchmark = AllocatorBenchmark::new(100, 64, 1000);
    let results = benchmark.run_all();
    
    // Should complete without errors
    assert!(!results.is_empty());
}

