#!/bin/bash
# Verify CI setup script
# Checks if all CI components are properly configured

set -e

echo "🔍 Verifying CI Setup for ЖАР"
echo "=============================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

ERRORS=0
WARNINGS=0

# Check 1: Workflow file exists
echo -n "Checking workflow file... "
if [ -f ".github/workflows/rust-ci-complete.yml" ]; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${RED}❌${NC}"
    echo "  Missing: .github/workflows/rust-ci-complete.yml"
    ERRORS=$((ERRORS + 1))
fi

# Check 2: Setup script exists
echo -n "Checking setup script... "
if [ -f "scripts/setup_self_hosted_runner.sh" ]; then
    echo -e "${GREEN}✅${NC}"
    if [ -x "scripts/setup_self_hosted_runner.sh" ]; then
        echo "  Script is executable"
    else
        echo -e "  ${YELLOW}⚠️  Script is not executable${NC}"
        WARNINGS=$((WARNINGS + 1))
    fi
else
    echo -e "${RED}❌${NC}"
    echo "  Missing: scripts/setup_self_hosted_runner.sh"
    ERRORS=$((ERRORS + 1))
fi

# Check 3: Rust toolchain
echo -n "Checking Rust installation... "
if command -v rustc &> /dev/null; then
    RUST_VERSION=$(rustc --version)
    echo -e "${GREEN}✅${NC} ($RUST_VERSION)"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  Rust not installed (required for CI)"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 4: Rust components
if command -v rustc &> /dev/null; then
    echo -n "Checking Rust components... "
    COMPONENTS_OK=true
    for component in rustfmt clippy rust-src rust-analysis; do
        if ! rustup component list --installed | grep -q "$component"; then
            COMPONENTS_OK=false
            break
        fi
    done
    if [ "$COMPONENTS_OK" = true ]; then
        echo -e "${GREEN}✅${NC}"
    else
        echo -e "${YELLOW}⚠️${NC}"
        echo "  Some Rust components missing"
        WARNINGS=$((WARNINGS + 1))
    fi
fi

# Check 5: Cargo criterion
echo -n "Checking cargo-criterion... "
if command -v cargo-criterion &> /dev/null; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  cargo-criterion not installed (optional for benchmarks)"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 6: Rust projects exist
echo -n "Checking rust_core project... "
if [ -f "rust_core/Cargo.toml" ]; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${RED}❌${NC}"
    echo "  Missing: rust_core/Cargo.toml"
    ERRORS=$((ERRORS + 1))
fi

echo -n "Checking std/core project... "
if [ -f "std/core/Cargo.toml" ]; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  Missing: std/core/Cargo.toml (optional)"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 7: CI badge in README
echo -n "Checking CI badge in README... "
if grep -q "CI.*badge\|badge.*CI" README.md 2>/dev/null; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  CI badge not found in README.md"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 8: Documentation
echo -n "Checking CI documentation... "
DOCS_FOUND=0
for doc in "docs/CI_SETUP.md" ".github/workflows/README_SELF_HOSTED_RUNNER.md"; do
    if [ -f "$doc" ]; then
        DOCS_FOUND=$((DOCS_FOUND + 1))
    fi
done
if [ $DOCS_FOUND -ge 1 ]; then
    echo -e "${GREEN}✅${NC} ($DOCS_FOUND docs found)"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  CI documentation missing"
    WARNINGS=$((WARNINGS + 1))
fi

# Summary
echo ""
echo "=============================="
echo "Verification Summary"
echo "=============================="
echo -e "Errors: ${RED}$ERRORS${NC}"
echo -e "Warnings: ${YELLOW}$WARNINGS${NC}"

if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✅ CI setup looks good!${NC}"
    if [ $WARNINGS -gt 0 ]; then
        echo -e "${YELLOW}⚠️  Some optional components are missing${NC}"
    fi
    exit 0
else
    echo -e "${RED}❌ CI setup has errors that need to be fixed${NC}"
    exit 1
fi

