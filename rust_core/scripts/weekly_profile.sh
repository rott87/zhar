#!/bin/bash
# Generate weekly profile for regression detection

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUST_CORE_DIR="$PROJECT_ROOT/rust_core"
PROFILE_DIR="$RUST_CORE_DIR/profiles"

cd "$RUST_CORE_DIR"

# Create profile directory if it doesn't exist
mkdir -p "$PROFILE_DIR"

echo "Generating weekly profile..."

# Set up environment for profiling
export RUSTFLAGS="-C force-frame-pointers=yes"
export CARGO_PROFILE_RELEASE_DEBUG=true

# Generate profile with pprof
cargo run --release --features profiling --bin profile_weekly || {
    echo "Weekly profile binary not found, using test instead"
    cargo test --features profiling --release --test weekly_profiles || true
}

echo "Weekly profile generated in $PROFILE_DIR"

