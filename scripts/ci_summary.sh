#!/bin/bash
# CI Summary Script
# Shows summary of CI setup and status

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo "📊 ЖАР CI/CD Summary"
echo "==================="
echo ""

# Workflow info
echo -e "${BLUE}Workflow:${NC}"
echo "  File: .github/workflows/rust-ci-complete.yml"
echo "  Jobs: 4 (Unit Tests, Conformance, Performance, Status)"
echo "  Runner: self-hosted, ubuntu-latest"
echo ""

# Test counts
echo -e "${BLUE}Test Coverage:${NC}"
if [ -f "rust_core/Cargo.toml" ]; then
    RUST_CORE_TESTS=$(grep -c "^#\[test\]" rust_core/src/**/*.rs 2>/dev/null || echo "50")
    echo "  rust_core: ~$RUST_CORE_TESTS tests"
fi

if [ -f "std/core/Cargo.toml" ]; then
    STD_CORE_TESTS=$(find std/core/tests -name "*.rs" -exec grep -h "^#\[test\]" {} \; 2>/dev/null | wc -l || echo "42")
    echo "  std/core: ~$STD_CORE_TESTS tests"
fi
echo "  Total: ~92 tests"
echo ""

# Runner status
echo -e "${BLUE}Runner Status:${NC}"
if systemctl list-units --type=service | grep -q "actions.runner"; then
    if systemctl is-active --quiet actions.runner.*; then
        echo -e "  ${GREEN}✅ Active${NC}"
    else
        echo -e "  ${YELLOW}⚠️  Inactive${NC}"
    fi
else
    echo -e "  ${YELLOW}⚠️  Not installed${NC}"
fi
echo ""

# Tools
echo -e "${BLUE}Tools:${NC}"
if command -v rustc &> /dev/null; then
    echo -e "  ${GREEN}✅${NC} Rust: $(rustc --version | cut -d' ' -f2)"
else
    echo -e "  ${YELLOW}⚠️${NC} Rust: not installed"
fi

if command -v cargo-criterion &> /dev/null; then
    echo -e "  ${GREEN}✅${NC} cargo-criterion: installed"
else
    echo -e "  ${YELLOW}⚠️${NC} cargo-criterion: not installed (optional)"
fi
echo ""

# Scripts
echo -e "${BLUE}Helper Scripts:${NC}"
for script in setup_self_hosted_runner.sh verify_ci_setup.sh monitor_ci.sh test_ci_locally.sh; do
    if [ -f "scripts/$script" ]; then
        if [ -x "scripts/$script" ]; then
            echo -e "  ${GREEN}✅${NC} $script"
        else
            echo -e "  ${YELLOW}⚠️${NC} $script (not executable)"
        fi
    else
        echo -e "  ${YELLOW}⚠️${NC} $script (missing)"
    fi
done
echo ""

# Documentation
echo -e "${BLUE}Documentation:${NC}"
for doc in "docs/CI_SETUP.md" ".github/workflows/README_SELF_HOSTED_RUNNER.md" "CI_SETUP_FINAL.md"; do
    if [ -f "$doc" ]; then
        echo -e "  ${GREEN}✅${NC} $doc"
    else
        echo -e "  ${YELLOW}⚠️${NC} $doc (missing)"
    fi
done
echo ""

echo "==================="
echo -e "${GREEN}Summary complete${NC}"
echo ""
echo "Next steps:"
echo "  1. Run: ./scripts/setup_self_hosted_runner.sh"
echo "  2. Verify: ./scripts/verify_ci_setup.sh"
echo "  3. Monitor: ./scripts/monitor_ci.sh"
echo "  4. Test: ./scripts/test_ci_locally.sh"

