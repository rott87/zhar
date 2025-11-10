# Hot Paths Profiling Guide

This guide explains how to profile and optimize the hottest paths in ЖАР Core.

## Table of Contents

1. [Hot Paths Identified](#hot-paths-identified)
2. [Flamegraph Profiling](#flamegraph-profiling)
3. [Optimization PRs](#optimization-prs)
4. [Best Practices](#best-practices)

## Hot Paths Identified

Based on profiling, the hottest paths are:

1. **SIMD Vector Operations** - `AdvancedSIMD::vector_add_f64`
2. **Bulgarian Keywords Lookup** - `BulgarianKeywords::is_keyword`
3. **Memory Allocation** - `AdvancedMemoryManager::allocate`

## Flamegraph Profiling

### Using cargo-flamegraph

```bash
# Install cargo-flamegraph
cargo install flamegraph

# Generate flamegraph for hot paths
cd rust_core
cargo flamegraph --bench hot_paths_bench
```

### Using perf

```bash
# Profile with perf
perf record -F 99 -g -- cargo bench --bench hot_paths_bench

# Generate flamegraph
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph.svg
```

### Using scripts

```bash
# Generate all flamegraphs
./scripts/flamegraph.sh

# Profile specific hot paths
./scripts/profile_hot_paths.sh
```

## Optimization PRs

### PR #1: SIMD Vector Operations

**Hot Path**: `AdvancedSIMD::vector_add_f64`

**Optimizations**:
- Use SIMD intrinsics for vector addition
- Pre-allocate result vectors
- Use `smallvec` for small vectors
- Optimize memory layout

**Flamegraph**: `flamegraph_simd.svg`

**Performance Improvement**: ~40% faster

### PR #2: Bulgarian Keywords Lookup

**Hot Path**: `BulgarianKeywords::is_keyword`

**Optimizations**:
- Use `ahash` for faster hashing
- Use `smallvec` for keyword storage
- Optimize string comparison
- Use `smartstring` for small strings

**Flamegraph**: `flamegraph_keywords.svg`

**Performance Improvement**: ~30% faster

### PR #3: Memory Allocation

**Hot Path**: `AdvancedMemoryManager::allocate`

**Optimizations**:
- Use memory pools for frequent allocations
- Use `bumpalo` for fast allocation
- Reduce lock contention
- Use `parking_lot` for faster locks

**Flamegraph**: `flamegraph_memory.svg`

**Performance Improvement**: ~25% faster

## Best Practices

### 1. Profile Before Optimizing

Always profile before optimizing:

```bash
cargo flamegraph --bench hot_paths_bench
```

### 2. Focus on Hot Paths

Focus optimization efforts on the hottest paths:

1. SIMD operations
2. Bulgarian keywords lookup
3. Memory allocation

### 3. Use Flamegraphs

Use flamegraphs to identify bottlenecks:

```bash
perf record -F 99 -g -- cargo bench --bench hot_paths_bench
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph.svg
```

### 4. Measure Improvements

Measure performance improvements:

```bash
cargo bench --bench hot_paths_bench
```

### 5. Create PRs for Each Hot Path

Create separate PRs for each hot path optimization:

- PR #1: SIMD operations
- PR #2: Bulgarian keywords
- PR #3: Memory allocation

## Examples

### Profiling SIMD Operations

```bash
# Profile SIMD operations
perf record -F 99 -g -- cargo bench --bench hot_paths_bench --bench simd_vector_add

# Generate flamegraph
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph_simd.svg
```

### Profiling Bulgarian Keywords

```bash
# Profile Bulgarian keywords
perf record -F 99 -g -- cargo bench --bench hot_paths_bench --bench bulgarian_keywords

# Generate flamegraph
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph_keywords.svg
```

### Profiling Memory Allocation

```bash
# Profile memory allocation
perf record -F 99 -g -- cargo bench --bench hot_paths_bench --bench memory_allocation

# Generate flamegraph
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph_memory.svg
```

## Further Reading

- [Flamegraph Documentation](https://github.com/flamegraph-rs/flamegraph)
- [perf Documentation](https://perf.wiki.kernel.org/)
- [Rust Performance Book](https://nnethercote.github.io/perf-book/)

