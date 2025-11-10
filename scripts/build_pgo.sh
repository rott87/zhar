#!/bin/bash
# Build script for PGO (Profile-Guided Optimization) builds

set -e

cd "$(dirname "$0")/../rust_core" || exit 1

echo "🔧 Building with PGO (Profile-Guided Optimization)"

# Step 1: Build with instrumentation
echo "Step 1: Building with instrumentation..."
RUSTFLAGS="-C profile-generate=/tmp/pgo-data" \
  cargo build --release --features python-bindings

# Step 2: Run benchmarks to collect profile data
echo "Step 2: Collecting profile data..."
cargo bench --bench hot_paths_bench || echo "⚠️ Benchmarks may have failed, continuing..."

# Step 3: Build with PGO
echo "Step 3: Building with PGO..."
RUSTFLAGS="-C profile-use=/tmp/pgo-data -C lto=thin" \
  cargo build --release --features python-bindings

echo "✅ PGO build completed"

