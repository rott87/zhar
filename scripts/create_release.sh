#!/bin/bash
# Helper script to create a new release
# Usage: ./create_release.sh [version] [message]

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

# Get version from argument or prompt
if [ -n "$1" ]; then
    VERSION="$1"
else
    # Read current version from pyproject.toml
    CURRENT_VERSION=$(grep '^version = ' pyproject.toml | sed 's/version = "\(.*\)"/\1/')
    echo -e "${BLUE}Current version: ${CURRENT_VERSION}${NC}"
    read -p "Enter new version (SemVer, e.g., 2.2.17): " VERSION
fi

# Validate SemVer format
if ! echo "$VERSION" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9\.-]+)?(\+[a-zA-Z0-9\.-]+)?$'; then
    echo -e "${RED}❌ Invalid version format. Use SemVer: MAJOR.MINOR.PATCH${NC}"
    exit 1
fi

# Pre-release validation
echo -e "${BLUE}🔍 Running pre-release validation...${NC}"
if ! ./scripts/validate_release.sh "$VERSION"; then
    echo -e "${RED}❌ Pre-release validation failed${NC}"
    exit 1
fi

echo ""
echo -e "${GREEN}📦 Creating release: v${VERSION}${NC}"

# Sync versions
echo -e "${BLUE}🔄 Syncing versions...${NC}"
python3 scripts/sync_versions.py

# Update version in main pyproject.toml
echo -e "${BLUE}📝 Updating version in pyproject.toml...${NC}"
sed -i "s/^version = \".*\"/version = \"${VERSION}\"/" pyproject.toml

# Sync again
python3 scripts/sync_versions.py

# Check if there are uncommitted changes
if ! git diff --quiet pyproject.toml rust_core/Cargo.toml rust_core/pyproject.toml; then
    echo -e "${BLUE}📝 Committing version changes...${NC}"
    git add pyproject.toml rust_core/Cargo.toml rust_core/pyproject.toml
    git commit -m "chore: bump version to ${VERSION}"
fi

# Create tag
TAG="v${VERSION}"
echo -e "${BLUE}🏷️  Creating tag: ${TAG}${NC}"

# Generate changelog
echo -e "${BLUE}📝 Generating changelog...${NC}"
./scripts/generate_changelog.sh "$VERSION"

# Get release message
if [ -n "$2" ]; then
    MESSAGE="$2"
else
    # Use changelog if available
    if [ -f "CHANGELOG_RELEASE.md" ]; then
        MESSAGE=$(head -20 CHANGELOG_RELEASE.md | tail -n +2)
    else
        MESSAGE="Release ${VERSION}"
    fi
fi

# Create annotated tag
git tag -a "${TAG}" -m "${MESSAGE}"

echo ""
echo -e "${GREEN}✅ Release prepared!${NC}"
echo ""
echo "Next steps:"
echo "  1. Review changes: git show HEAD"
echo "  2. Review tag: git show ${TAG}"
echo "  3. Push changes: git push origin main"
echo "  4. Push tag: git push origin ${TAG}"
echo ""
echo "Or push everything at once:"
echo -e "  ${YELLOW}git push origin main && git push origin ${TAG}${NC}"
echo ""
echo "The release workflow will automatically:"
echo "  - Build wheels for all platforms"
echo "  - Create GitHub Release"
echo "  - Upload assets to release"
echo "  - (Optional) Upload to PyPI if PYPI_API_TOKEN is set"

