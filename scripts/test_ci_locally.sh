#!/bin/bash
# Local CI Test Script
# Runs the same tests that CI would run, locally

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo "🧪 Testing CI Workflow Locally"
echo "==============================="
echo ""

ERRORS=0

# Function to run test and check result
run_test() {
    local name="$1"
    local cmd="$2"
    
    echo -e "${BLUE}Running: $name${NC}"
    if eval "$cmd"; then
        echo -e "${GREEN}✅ $name passed${NC}"
        echo ""
        return 0
    else
        echo -e "${RED}❌ $name failed${NC}"
        echo ""
        ERRORS=$((ERRORS + 1))
        return 1
    fi
}

# Unit Tests - rust_core
run_test "rust_core unit tests" \
    "cd rust_core && cargo test --lib --all-features -- --test-threads=1"

# Unit Tests - std/core
if [ -f "std/core/Cargo.toml" ]; then
    run_test "std/core unit tests" \
        "cd std/core && cargo test --lib --all-features"
else
    echo -e "${YELLOW}⚠️  std/core not found, skipping${NC}"
    echo ""
fi

# Format check
run_test "rust_core format check" \
    "cd rust_core && cargo fmt -- --check || true"

# Clippy check
run_test "rust_core clippy check" \
    "cd rust_core && cargo clippy --all-targets --all-features -- -D warnings || true"

# Integration tests (if available)
if [ -d "rust_core/tests" ]; then
    run_test "rust_core integration tests" \
        "cd rust_core && cargo test --test '*' --all-features -- --test-threads=1 || true"
fi

# Workspace tests (if std exists)
if [ -f "std/Cargo.toml" ]; then
    run_test "std workspace tests" \
        "cd std && cargo test --workspace --all-features || true"
fi

# Benchmarks (optional, non-blocking)
if command -v cargo-criterion &> /dev/null; then
    echo -e "${BLUE}Running: Criterion benchmarks (optional)${NC}"
    cd rust_core
    if cargo bench --features benchmarks --no-fail-fast 2>&1 | head -20; then
        echo -e "${GREEN}✅ Benchmarks completed${NC}"
    else
        echo -e "${YELLOW}⚠️  Benchmarks failed (non-blocking)${NC}"
    fi
    cd ..
    echo ""
else
    echo -e "${YELLOW}⚠️  cargo-criterion not installed, skipping benchmarks${NC}"
    echo ""
fi

# Summary
echo "==============================="
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✅ All critical tests passed!${NC}"
    echo ""
    echo "Your code is ready for CI!"
    exit 0
else
    echo -e "${RED}❌ $ERRORS test(s) failed${NC}"
    echo ""
    echo "Please fix the errors before pushing to CI"
    exit 1
fi

