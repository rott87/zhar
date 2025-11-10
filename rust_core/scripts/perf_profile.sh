#!/bin/bash
# Generate perf profile for Rust code
# Usage: ./scripts/perf_profile.sh [command]

set -e

COMMAND="${1:-cargo test --all-features}"
OUTPUT="${2:-perf.data}"

echo "📊 Generating perf profile for: $COMMAND"

# Check if perf is available
if ! command -v perf &> /dev/null; then
    echo "❌ perf is not installed. Please install it first:"
    echo "   sudo apt-get install linux-perf  # Ubuntu/Debian"
    echo "   sudo yum install perf            # RHEL/CentOS"
    exit 1
fi

# Set environment variables for profiling
export RUSTFLAGS="-C force-frame-pointers=yes -g"
export CARGO_PROFILE_BENCH_DEBUG=true

# Generate perf profile
echo "🔍 Recording performance data..."
sudo perf record \
    --call-graph dwarf \
    --freq=1000 \
    --output "$OUTPUT" \
    -- $COMMAND

echo "📈 Generating report..."
sudo perf report \
    --input "$OUTPUT" \
    --call-graph \
    --stdio

echo "✅ Perf profile generated: $OUTPUT"
echo "   View with: sudo perf report -i $OUTPUT"

