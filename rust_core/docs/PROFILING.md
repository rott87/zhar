# Performance Profiling Guide

This guide explains how to profile and optimize the ЖАР Rust Core for maximum performance.

## Table of Contents

1. [Benchmarking with Criterion](#benchmarking-with-criterion)
2. [Flamegraph Profiling](#flamegraph-profiling)
3. [Perf Profiling](#perf-profiling)
4. [Production Profiling with pprof](#production-profiling-with-pprof)
5. [Performance Optimization Tips](#performance-optimization-tips)

## Benchmarking with Criterion

Criterion is used for stable, reproducible benchmarks with statistical analysis.

### Running Benchmarks

```bash
# Run all benchmarks
cargo bench

# Run specific benchmark
cargo bench --bench simd_bench
cargo bench --bench memory_bench
cargo bench --bench multithreading_bench
cargo bench --bench bulgarian_keywords_bench
```

### Benchmark Results

Results are stored in `target/criterion/` with HTML reports for visualization.

### Comparing Benchmarks

```bash
# Run baseline
cargo bench --bench simd_bench

# Make changes, then run again
cargo bench --bench simd_bench

# Criterion automatically compares results
```

## Flamegraph Profiling

Flamegraphs provide visual representation of where time is spent in your code.

### Prerequisites

```bash
# Install perf (Linux)
sudo apt-get install linux-perf  # Ubuntu/Debian
sudo yum install perf            # RHEL/CentOS

# Install cargo-flamegraph
cargo install flamegraph
```

### Generating Flamegraphs

```bash
# Using the provided script
./scripts/flamegraph.sh

# Or manually
RUSTFLAGS="-C force-frame-pointers=yes" cargo flamegraph --bench simd_bench
```

### Viewing Flamegraphs

Open the generated `flamegraph.svg` in a web browser to visualize performance hotspots.

## Perf Profiling

Perf provides detailed CPU profiling with call graphs.

### Prerequisites

```bash
# Install perf (Linux)
sudo apt-get install linux-perf  # Ubuntu/Debian
sudo yum install perf            # RHEL/CentOS
```

### Generating Perf Profiles

```bash
# Using the provided script
./scripts/perf_profile.sh "cargo test --all-features"

# Or manually
RUSTFLAGS="-C force-frame-pointers=yes -g" sudo perf record --call-graph dwarf --freq=1000 cargo test
```

### Viewing Perf Reports

```bash
# Interactive report
sudo perf report -i perf.data

# Generate report to file
sudo perf report -i perf.data > perf_report.txt
```

## Production Profiling with pprof

pprof provides production-ready profiling with HTTP endpoints for CPU and heap profiling.

### Enabling Profiling

```rust
use zhar_core::profiling::ProductionProfiler;

// Start CPU profiling
let mut profiler = ProductionProfiler::new();
profiler.start_cpu_profiling(100)?; // 100 Hz sample rate

// Your code here...

// Stop profiling and get report
let profile_data = profiler.stop_cpu_profiling()?;
```

### HTTP Profiling Server

```rust
use zhar_core::profiling::start_profiling_server;

// Start HTTP server on port 8080
let profiler = start_profiling_server(8080)?;

// Access profiling endpoints:
// - http://localhost:8080/debug/pprof/profile?seconds=30 (CPU profile)
// - http://localhost:8080/debug/pprof/heap (Heap profile)
```

### Using pprof with Go tool

```bash
# Download profile from HTTP endpoint
curl http://localhost:8080/debug/pprof/profile?seconds=30 > cpu.prof

# Analyze with pprof
go tool pprof cpu.prof
```

## Performance Optimization Tips

### 1. Use Release Builds

Always profile with release builds for accurate results:

```bash
cargo bench --release
cargo flamegraph --release --bench simd_bench
```

### 2. Enable Frame Pointers

Frame pointers are required for accurate profiling:

```bash
export RUSTFLAGS="-C force-frame-pointers=yes"
```

### 3. Profile Realistic Workloads

Profile with realistic data sizes and workloads that match production usage.

### 4. Use Statistical Analysis

Criterion provides statistical analysis to identify real performance changes vs. noise.

### 5. Monitor Memory Usage

Use heap profiling to identify memory leaks and excessive allocations:

```bash
# With pprof
curl http://localhost:8080/debug/pprof/heap > heap.prof
go tool pprof heap.prof
```

### 6. Profile Hot Paths

Focus optimization efforts on hot paths identified by profiling.

### 7. Use Benchstat for Regression Detection

```bash
# Install benchstat
go install golang.org/x/perf/cmd/benchstat@latest

# Compare benchmark results
benchstat old.txt new.txt
```

## CI Integration

Benchmarks can be run in CI to detect performance regressions:

```yaml
- name: Run benchmarks
  run: cargo bench --all-features -- --output-format json > bench_results.json

- name: Compare with baseline
  run: benchstat baseline.txt bench_results.txt
```

## Troubleshooting

### Flamegraph shows no data

- Ensure `RUSTFLAGS="-C force-frame-pointers=yes"` is set
- Check that perf is installed and working
- Verify the code path is actually being executed

### Perf requires sudo

Perf needs elevated privileges. Use `sudo` or configure perf to run without sudo:

```bash
echo -1 | sudo tee /proc/sys/kernel/perf_event_paranoid
```

### pprof HTTP server not accessible

- Check firewall settings
- Verify the server is running
- Ensure the port is not blocked

## Further Reading

- [Criterion Documentation](https://docs.rs/criterion/)
- [Flamegraph Guide](https://github.com/flamegraph-rs/flamegraph)
- [Perf Tutorial](https://perf.wiki.kernel.org/index.php/Tutorial)
- [pprof Documentation](https://github.com/tikv/pprof-rs)

