#!/bin/bash
# Profile hot paths and generate flamegraphs

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUST_CORE_DIR="$PROJECT_ROOT/rust_core"

cd "$RUST_CORE_DIR"

# Check if perf is available
if ! command -v perf &> /dev/null; then
    echo "perf is not available. Install with: sudo apt-get install linux-perf"
    exit 1
fi

# Set up environment for profiling
export RUSTFLAGS="-C force-frame-pointers=yes"
export CARGO_PROFILE_RELEASE_DEBUG=true

# Profile SIMD operations (hottest path #1)
echo "Profiling SIMD operations (hottest path #1)..."
perf record -F 99 -g -- cargo bench --bench hot_paths_bench --bench simd_vector_add
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph_simd.svg
echo "Flamegraph saved to rust_core/flamegraph_simd.svg"

# Profile Bulgarian keywords (hottest path #2)
echo "Profiling Bulgarian keywords (hottest path #2)..."
perf record -F 99 -g -- cargo bench --bench hot_paths_bench --bench bulgarian_keywords
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph_keywords.svg
echo "Flamegraph saved to rust_core/flamegraph_keywords.svg"

# Profile memory allocation (hottest path #3)
echo "Profiling memory allocation (hottest path #3)..."
perf record -F 99 -g -- cargo bench --bench hot_paths_bench --bench memory_allocation
perf script | stackcollapse-perf.pl | flamegraph.pl > flamegraph_memory.svg
echo "Flamegraph saved to rust_core/flamegraph_memory.svg"

echo "All flamegraphs generated successfully!"

