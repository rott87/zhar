#!/bin/bash
# Generate flamegraph for Rust profiling
# Usage: ./scripts/flamegraph.sh [target]

set -e

TARGET="${1:-release}"
OUTPUT="${2:-flamegraph.svg}"

echo "🔥 Generating flamegraph for target: $TARGET"

# Check if perf is available
if ! command -v perf &> /dev/null; then
    echo "❌ perf is not installed. Please install it first:"
    echo "   sudo apt-get install linux-perf  # Ubuntu/Debian"
    echo "   sudo yum install perf            # RHEL/CentOS"
    exit 1
fi

# Check if cargo-flamegraph is installed
if ! command -v cargo-flamegraph &> /dev/null; then
    echo "📦 Installing cargo-flamegraph..."
    cargo install flamegraph
fi

# Set environment variables for profiling
export RUSTFLAGS="-C force-frame-pointers=yes"
export CARGO_PROFILE_BENCH_DEBUG=true

# Generate flamegraph
echo "📊 Running benchmark with profiling..."
cargo flamegraph \
    --bench simd_bench \
    -- \
    --bench \
    --output "$OUTPUT"

echo "✅ Flamegraph generated: $OUTPUT"
echo "   Open with: xdg-open $OUTPUT  # Linux"
echo "   Open with: open $OUTPUT      # macOS"

