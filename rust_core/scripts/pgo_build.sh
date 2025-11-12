#!/bin/bash
# Profile-Guided Optimization (PGO) Build Script
#
# This script builds ЖАР Rust Core with PGO for maximum performance.
# PGO uses runtime profiling data to optimize hot paths.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUST_CORE_DIR="$PROJECT_ROOT/rust_core"

cd "$RUST_CORE_DIR"

echo "🔧 Building with PGO instrumentation..."

# Step 1: Build with instrumentation
RUSTFLAGS="-C profile-generate=/tmp/zhar_pgo" cargo build --release --profile release-pgo

echo "✅ Build with instrumentation complete"
echo "📊 Running benchmarks to generate profile data..."

# Step 2: Run benchmarks to generate profile data
RUSTFLAGS="-C profile-generate=/tmp/zhar_pgo" cargo bench --bench truth_set_bench --bench lexer_parser_bench

echo "✅ Benchmark run complete"
echo "🔄 Merging profile data..."

# Step 3: Merge profile data
if command -v llvm-profdata &> /dev/null; then
    llvm-profdata merge -o /tmp/zhar_pgo/merged.profdata /tmp/zhar_pgo/*.profraw
    echo "✅ Profile data merged to /tmp/zhar_pgo/merged.profdata"
else
    echo "⚠️  llvm-profdata not found. Install with: sudo apt-get install llvm"
    exit 1
fi

echo "🔧 Rebuilding with PGO..."

# Step 4: Rebuild with PGO
RUSTFLAGS="-C profile-use=/tmp/zhar_pgo/merged.profdata" cargo build --release --profile release-pgo

echo "✅ PGO build complete!"
echo "📊 Performance improvements should be visible in benchmarks"

