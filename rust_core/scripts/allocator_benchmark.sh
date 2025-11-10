#!/bin/bash
# Benchmark allocators (mimalloc/jemalloc) against real workloads

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUST_CORE_DIR="$PROJECT_ROOT/rust_core"

cd "$RUST_CORE_DIR"

echo "Benchmarking allocators against real workloads..."

# Benchmark with system allocator
echo "Benchmarking with system allocator..."
cargo test --release --test allocator_benchmark_test -- --nocapture || true

# Benchmark with mimalloc
if cargo test --features mimalloc --release --test allocator_benchmark_test -- --nocapture 2>/dev/null; then
    echo "Benchmarking with mimalloc..."
    cargo test --features mimalloc --release --test allocator_benchmark_test -- --nocapture || true
else
    echo "mimalloc feature not available"
fi

# Benchmark with jemalloc
if cargo test --features jemalloc --release --test allocator_benchmark_test -- --nocapture 2>/dev/null; then
    echo "Benchmarking with jemalloc..."
    cargo test --features jemalloc --release --test allocator_benchmark_test -- --nocapture || true
else
    echo "jemalloc feature not available"
fi

echo "Allocator benchmarks completed!"

