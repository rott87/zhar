#!/bin/bash
# Generate flamegraph for profiling hot paths

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUST_CORE_DIR="$PROJECT_ROOT/rust_core"

cd "$RUST_CORE_DIR"

# Check if cargo-flamegraph is installed
if ! command -v cargo-flamegraph &> /dev/null; then
    echo "Installing cargo-flamegraph..."
    cargo install flamegraph || true
fi

# Set up environment for profiling
export RUSTFLAGS="-C force-frame-pointers=yes"
export CARGO_PROFILE_RELEASE_DEBUG=true

# Generate flamegraph for benchmarks
echo "Generating flamegraph for hot path benchmarks..."
cargo flamegraph --bench hot_paths_bench -- --bench

# Generate flamegraph for specific hot paths
echo "Generating flamegraph for SIMD operations..."
cargo flamegraph --bench hot_paths_bench --bench simd_vector_add

echo "Generating flamegraph for Bulgarian keywords..."
cargo flamegraph --bench hot_paths_bench --bench bulgarian_keywords

echo "Generating flamegraph for memory allocation..."
cargo flamegraph --bench hot_paths_bench --bench memory_allocation

echo "Flamegraphs generated in rust_core/flamegraph.svg"
