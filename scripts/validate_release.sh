#!/bin/bash
# Pre-release validation script
# Validates that everything is ready for release

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

ERRORS=0
WARNINGS=0

echo "🔍 Pre-Release Validation"
echo "========================="
echo ""

# Check if version is provided
if [ -z "$1" ]; then
    echo -e "${RED}❌ Error: Version required${NC}"
    echo "Usage: $0 <version>"
    exit 1
fi

VERSION="$1"

# Validate SemVer format
if ! echo "$VERSION" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9\.-]+)?(\+[a-zA-Z0-9\.-]+)?$'; then
    echo -e "${RED}❌ Invalid version format: $VERSION${NC}"
    echo "Use SemVer: MAJOR.MINOR.PATCH"
    exit 1
fi

echo -e "${BLUE}📦 Validating release: v${VERSION}${NC}"
echo ""

# Check 1: Version sync
echo -n "Checking version synchronization... "
if python3 scripts/sync_versions.py 2>&1 | grep -q "already synchronized"; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  Versions may need synchronization"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 2: Git status
echo -n "Checking git status... "
if git diff --quiet && git diff --cached --quiet; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  Uncommitted changes detected"
    git status --short
    WARNINGS=$((WARNINGS + 1))
fi

# Check 3: Tag doesn't exist
echo -n "Checking if tag exists... "
if git rev-parse "v${VERSION}" >/dev/null 2>&1; then
    echo -e "${RED}❌${NC}"
    echo "  Tag v${VERSION} already exists"
    ERRORS=$((ERRORS + 1))
else
    echo -e "${GREEN}✅${NC}"
fi

# Check 4: Rust projects compile
echo -n "Checking rust_core compilation... "
if cd rust_core && cargo check --quiet 2>/dev/null; then
    echo -e "${GREEN}✅${NC}"
    cd ..
else
    echo -e "${RED}❌${NC}"
    echo "  rust_core does not compile"
    cd ..
    ERRORS=$((ERRORS + 1))
fi

# Check 5: Tests pass (quick check)
echo -n "Checking tests (quick)... "
if cd rust_core && cargo test --lib --quiet -- --test-threads=1 2>/dev/null; then
    echo -e "${GREEN}✅${NC}"
    cd ..
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  Some tests may be failing (run full test suite)"
    cd ..
    WARNINGS=$((WARNINGS + 1))
fi

# Check 6: Maturin is installed
echo -n "Checking maturin... "
if command -v maturin &> /dev/null; then
    MATURIN_VERSION=$(maturin --version | cut -d' ' -f2)
    echo -e "${GREEN}✅${NC} (${MATURIN_VERSION})"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  maturin not installed (required for wheel builds)"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 7: Python version
echo -n "Checking Python... "
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    echo -e "${GREEN}✅${NC} (${PYTHON_VERSION})"
else
    echo -e "${RED}❌${NC}"
    echo "  Python 3 not found"
    ERRORS=$((ERRORS + 1))
fi

# Check 8: Workflow file exists
echo -n "Checking release workflow... "
if [ -f ".github/workflows/release.yml" ]; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${RED}❌${NC}"
    echo "  .github/workflows/release.yml not found"
    ERRORS=$((ERRORS + 1))
fi

# Check 9: Version in files matches
echo -n "Checking version in files... "
MAIN_VERSION=$(grep '^version = ' pyproject.toml | sed 's/version = "\(.*\)"/\1/')
if [ "$MAIN_VERSION" = "$VERSION" ]; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${YELLOW}⚠️${NC}"
    echo "  Current version: ${MAIN_VERSION}, Release version: ${VERSION}"
    echo "  Run: python3 scripts/sync_versions.py"
    WARNINGS=$((WARNINGS + 1))
fi

# Summary
echo ""
echo "========================="
echo "Validation Summary"
echo "========================="
echo -e "Errors: ${RED}${ERRORS}${NC}"
echo -e "Warnings: ${YELLOW}${WARNINGS}${NC}"
echo ""

if [ $ERRORS -eq 0 ]; then
    if [ $WARNINGS -eq 0 ]; then
        echo -e "${GREEN}✅ All checks passed! Ready for release.${NC}"
        exit 0
    else
        echo -e "${YELLOW}⚠️  Ready for release, but some warnings exist.${NC}"
        exit 0
    fi
else
    echo -e "${RED}❌ Validation failed. Please fix errors before release.${NC}"
    exit 1
fi

