use std::env;
use std::fs;
use std::time::Instant;
/// ЖАР Core Benchmark Binary
///
/// Standalone binary for running comprehensive benchmarks
/// of the ЖАР Rust core performance.
// Binary uses the library crate name
use zhar_core::{
    advanced_memory::debug,
    benchmarking::{AdvancedBenchmark, BenchmarkConfig, ZharBenchmarkSuite},
    init, quick_perf_test, system_capabilities, version_info, ZharResult,
};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    println!("🚀 ЖАР Rust Core Benchmark Suite");
    println!("=====================================\n");

    // Parse command line arguments
    let args: Vec<String> = env::args().collect();
    let mode = args.get(1).map(|s| s.as_str()).unwrap_or("all");

    // Initialize core
    init()?;

    match mode {
        "quick" => run_quick_benchmark()?,
        "memory" => run_memory_benchmark()?,
        "simd" => run_simd_benchmark()?,
        "full" => run_full_benchmark()?,
        "report" => generate_report()?,
        "compare" => compare_with_baseline(&args)?,
        "help" | "--help" | "-h" => print_help(),
        _ => run_all_benchmarks()?,
    }

    Ok(())
}

fn run_quick_benchmark() -> ZharResult<()> {
    println!("🏃 Quick Performance Test");
    println!("-----------------------");

    let start = Instant::now();
    let results = quick_perf_test()?;
    let duration = start.elapsed();

    println!("✅ Quick test completed in {:?}\n", duration);

    for (name, ops_per_sec) in results {
        println!("  📊 {}: {:.2} ops/sec", name, ops_per_sec);
    }

    println!();
    Ok(())
}

fn run_memory_benchmark() -> ZharResult<()> {
    println!("🧠 Memory Subsystem Benchmark");
    println!("-----------------------------");

    let config = BenchmarkConfig {
        iterations: 50000,
        warmup_iterations: 5000,
        measure_memory: true,
        ..Default::default()
    };

    let benchmark = AdvancedBenchmark::with_config(config);

    // Memory allocation patterns
    let result = benchmark.benchmark("Memory Pool Allocation", || {
        use zhar_core::advanced_memory::{get_memory_manager, AllocationStrategy};
        let manager = get_memory_manager();
        let ptr = manager.allocate(64, 8, AllocationStrategy::Pool)?;
        manager.deallocate(ptr, 64, 8)?;
        Ok(())
    })?;

    println!("📊 Pool Allocation: {:.2} ops/sec", result.throughput);
    println!(
        "   Memory peak: {} KB",
        result.memory_usage.peak_heap / 1024
    );
    println!(
        "   Fragmentation: {:.2}%",
        result.memory_usage.fragmentation * 100.0
    );

    // Large object allocation
    let result = benchmark.benchmark("Large Object Allocation", || {
        use zhar_core::advanced_memory::{get_memory_manager, AllocationStrategy};
        let manager = get_memory_manager();
        let ptr = manager.allocate(1024 * 1024, 8, AllocationStrategy::LargeObject)?;
        manager.deallocate(ptr, 1024 * 1024, 8)?;
        Ok(())
    })?;

    println!(
        "📊 Large Object Allocation: {:.2} ops/sec",
        result.throughput
    );

    // Print detailed memory statistics
    debug::print_memory_stats();

    Ok(())
}

fn run_simd_benchmark() -> ZharResult<()> {
    println!("⚡ SIMD Operations Benchmark");
    println!("---------------------------");

    let config = BenchmarkConfig {
        iterations: 100000,
        warmup_iterations: 10000,
        ..Default::default()
    };

    let benchmark = AdvancedBenchmark::with_config(config);

    // Vector operations of different sizes
    let sizes = vec![64, 256, 1024, 4096];

    for size in sizes {
        let test_data: Vec<f64> = (0..size).map(|i| i as f64).collect();
        let test_data2: Vec<f64> = (0..size).map(|i| (i * 2) as f64).collect();

        let result = benchmark.benchmark(&format!("SIMD Add ({})", size), || {
            use zhar_core::AdvancedSIMD;
            let simd = AdvancedSIMD::new();
            let _result = simd.vector_add_f64(&test_data, &test_data2);
            Ok(())
        })?;

        println!("📊 SIMD Add ({}): {:.2} ops/sec", size, result.throughput);
        println!("   P95 latency: {:?}", result.percentiles.p95);
    }

    // Show SIMD capabilities
    let caps = system_capabilities();
    println!("\n🔧 SIMD Capabilities:");
    println!("   AVX2: {}", caps.get("simd_avx2").unwrap_or(&false));
    println!("   AVX512: {}", caps.get("simd_avx512").unwrap_or(&false));
    println!("   SSE4: {}", caps.get("simd_sse4").unwrap_or(&false));

    Ok(())
}

fn run_full_benchmark() -> ZharResult<()> {
    println!("🏁 Full Benchmark Suite");
    println!("=======================");

    let suite = ZharBenchmarkSuite::new();

    let start = Instant::now();
    let results = suite.run_all()?;
    let total_duration = start.elapsed();

    println!("✅ All benchmarks completed in {:?}\n", total_duration);

    // Summary table
    println!("📊 Performance Summary:");
    println!("{:-<80}", "");
    println!(
        "{:<30} {:>15} {:>15} {:>15}",
        "Benchmark", "Ops/Sec", "P95 Latency", "Memory"
    );
    println!("{:-<80}", "");

    for result in &results {
        println!(
            "{:<30} {:>15.2} {:>15?} {:>13} MB",
            result.name,
            result.throughput,
            result.percentiles.p95,
            result.memory_usage.peak_heap / 1024 / 1024
        );
    }
    println!("{:-<80}", "");

    // Export results
    let report = suite.generate_report();
    fs::write("zhar_benchmark_report.md", &report)?;
    println!("📄 Detailed report saved to: zhar_benchmark_report.md");

    let json = suite.export_json()?;
    fs::write("zhar_benchmark_results.json", &json)?;
    println!("📊 JSON results saved to: zhar_benchmark_results.json");

    Ok(())
}

fn run_all_benchmarks() -> ZharResult<()> {
    // Show system information first
    print_system_info();

    // Run quick test
    run_quick_benchmark()?;

    // Run focused benchmarks
    run_memory_benchmark()?;
    println!();
    run_simd_benchmark()?;

    println!("\n💡 Tip: Use 'zhar_bench full' for comprehensive benchmarking");
    println!("        or 'zhar_bench help' for all available options");

    Ok(())
}

fn generate_report() -> ZharResult<()> {
    println!("📄 Generating Performance Report");
    println!("-------------------------------");

    // Check if previous results exist
    if let Ok(json_data) = fs::read_to_string("zhar_benchmark_results.json") {
        println!("📊 Found previous benchmark results");

        // Parse and regenerate report
        let results: Vec<zhar_core::benchmarking::BenchmarkResult> =
            serde_json::from_str(&json_data).map_err(|e| {
                zhar_core::ZharError::io(
                    format!("Failed to parse results: {}", e),
                    "parse".to_string(),
                )
            })?;

        // Generate report
        let mut report = String::new();
        report.push_str("# ЖАР Rust Core Performance Report\n\n");

        for result in results {
            report.push_str(&format!("## {}\n\n", result.name));
            report.push_str(&format!("- Throughput: {:.2} ops/sec\n", result.throughput));
            report.push_str(&format!("- P95 Latency: {:?}\n", result.percentiles.p95));
            report.push_str(&format!(
                "- Memory Peak: {} MB\n",
                result.memory_usage.peak_heap / 1024 / 1024
            ));
            report.push_str(&format!("- Iterations: {}\n\n", result.iterations));
        }

        fs::write("zhar_performance_report.md", &report)?;
        println!("✅ Report generated: zhar_performance_report.md");
    } else {
        println!("❌ No previous benchmark results found");
        println!("   Run 'zhar_bench full' first to generate results");
    }

    Ok(())
}

fn compare_with_baseline(args: &[String]) -> ZharResult<()> {
    let default_baseline = "baseline_results.json".to_string();
    let baseline_file = args.get(2).unwrap_or(&default_baseline);

    println!("📊 Comparing with Baseline");
    println!("  Baseline file: {}", baseline_file);
    println!("-------------------------");

    // Load baseline results
    let baseline_data = fs::read_to_string(baseline_file).map_err(|e| {
        zhar_core::ZharError::io(
            format!("Cannot read baseline file: {}", e),
            "read".to_string(),
        )
    })?;

    let baseline_results: Vec<zhar_core::benchmarking::BenchmarkResult> =
        serde_json::from_str(&baseline_data).map_err(|e| {
            zhar_core::ZharError::io(
                format!("Invalid baseline format: {}", e),
                "parse".to_string(),
            )
        })?;

    // Load current results
    let current_data = fs::read_to_string("zhar_benchmark_results.json").map_err(|_| {
        zhar_core::ZharError::io(
            "No current results found. Run benchmarks first.".to_string(),
            "read".to_string(),
        )
    })?;

    let current_results: Vec<zhar_core::benchmarking::BenchmarkResult> =
        serde_json::from_str(&current_data).map_err(|e| {
            zhar_core::ZharError::io(
                format!("Invalid current results: {}", e),
                "parse".to_string(),
            )
        })?;

    // Simple comparison (since we can't access the comparison method directly)
    println!(
        "{:<30} {:>15} {:>15} {:>15}",
        "Benchmark", "Baseline", "Current", "Change"
    );
    println!("{:-<80}", "");

    for current in &current_results {
        if let Some(baseline) = baseline_results.iter().find(|b| b.name == current.name) {
            let change = (current.throughput - baseline.throughput) / baseline.throughput * 100.0;
            let change_indicator = if change > 5.0 {
                "🚀"
            } else if change < -5.0 {
                "⚠️"
            } else {
                "✅"
            };

            println!(
                "{:<30} {:>15.2} {:>15.2} {:>13.1}% {}",
                current.name, baseline.throughput, current.throughput, change, change_indicator
            );
        }
    }
    println!("{:-<80}", "");

    Ok(())
}

fn print_system_info() {
    println!("🔧 System Information");
    println!("-------------------");

    let version = version_info();
    let capabilities = system_capabilities();

    println!(
        "  ЖАР Core Version: {}",
        version.get("version").unwrap_or(&"unknown".to_string())
    );
    println!(
        "  Target Architecture: {}",
        version.get("target_arch").unwrap_or(&"unknown".to_string())
    );
    println!(
        "  Target OS: {}",
        version.get("target_os").unwrap_or(&"unknown".to_string())
    );
    println!(
        "  Features: {}",
        version.get("features").unwrap_or(&"none".to_string())
    );

    println!("\n  🧮 SIMD Support:");
    println!(
        "    AVX2: {}",
        capabilities.get("simd_avx2").unwrap_or(&false)
    );
    println!(
        "    AVX512: {}",
        capabilities.get("simd_avx512").unwrap_or(&false)
    );
    println!(
        "    SSE4: {}",
        capabilities.get("simd_sse4").unwrap_or(&false)
    );

    println!("\n  ⚡ Optimizations:");
    println!(
        "    JIT: {}",
        capabilities.get("jit_available").unwrap_or(&false)
    );
    println!(
        "    Async: {}",
        capabilities.get("async_available").unwrap_or(&false)
    );
    println!(
        "    Profiling: {}",
        capabilities.get("profiling_available").unwrap_or(&false)
    );

    println!();
}

fn print_help() {
    println!("ЖАР Core Benchmark Tool");
    println!("========================");
    println!();
    println!("USAGE:");
    println!("    zhar_bench [MODE] [OPTIONS]");
    println!();
    println!("MODES:");
    println!("    quick        Run quick performance test (default)");
    println!("    memory       Benchmark memory subsystem");
    println!("    simd         Benchmark SIMD operations");
    println!("    full         Run comprehensive benchmark suite");
    println!("    report       Generate report from previous results");
    println!("    compare      Compare with baseline results");
    println!("    help         Show this help message");
    println!();
    println!("EXAMPLES:");
    println!("    zhar_bench                    # Quick test");
    println!("    zhar_bench full               # Full benchmark");
    println!("    zhar_bench compare baseline.json  # Compare results");
    println!();
    println!("OUTPUT FILES:");
    println!("    zhar_benchmark_report.md      # Markdown report");
    println!("    zhar_benchmark_results.json   # JSON results");
    println!("    zhar_performance_report.md    # Generated report");
    println!();
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_main_functions() {
        // Test that functions don't panic
        print_system_info();
        print_help();
    }

    #[test]
    fn test_quick_benchmark() {
        // Should be able to run quick test
        assert!(run_quick_benchmark().is_ok());
    }
}
