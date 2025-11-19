#!/bin/bash
# Helper script to create a new release
# Usage: ./create_release.sh [version] [message] [--channel alpha|beta|rc|stable]
#
# Examples:
#   ./create_release.sh 3.0.0-alpha.1 "First alpha" --channel alpha
#   ./create_release.sh 3.0.0-beta.1 "First beta" --channel beta
#   ./create_release.sh 3.0.0-rc.1 "Release candidate 1" --channel rc
#   ./create_release.sh 3.0.0 "Stable release" --channel stable

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

# Parse arguments
CHANNEL=""
VERSION=""
MESSAGE=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --channel)
            CHANNEL="$2"
            shift 2
            ;;
        *)
            if [ -z "$VERSION" ]; then
                VERSION="$1"
            elif [ -z "$MESSAGE" ]; then
                MESSAGE="$1"
            fi
            shift
            ;;
    esac
done

# Get version from argument or prompt
if [ -z "$VERSION" ]; then
    # Read current version from pyproject.toml
    CURRENT_VERSION=$(grep '^version = ' pyproject.toml | sed 's/version = "\(.*\)"/\1/')
    echo -e "${BLUE}Current version: ${CURRENT_VERSION}${NC}"
    read -p "Enter new version (SemVer, e.g., 3.0.0-beta.1): " VERSION
fi

# Auto-detect channel from version if not provided
if [ -z "$CHANNEL" ]; then
    if echo "$VERSION" | grep -qE '-alpha\.'; then
        CHANNEL="alpha"
    elif echo "$VERSION" | grep -qE '-beta\.'; then
        CHANNEL="beta"
    elif echo "$VERSION" | grep -qE '-rc\.'; then
        CHANNEL="rc"
    else
        CHANNEL="stable"
    fi
fi

# Validate SemVer format
if ! echo "$VERSION" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9\.-]+)?(\+[a-zA-Z0-9\.-]+)?$'; then
    echo -e "${RED}❌ Invalid version format. Use SemVer: MAJOR.MINOR.PATCH[-PRERELEASE]${NC}"
    exit 1
fi

# Validate channel
if [[ ! "$CHANNEL" =~ ^(alpha|beta|rc|stable)$ ]]; then
    echo -e "${RED}❌ Invalid channel. Use: alpha, beta, rc, or stable${NC}"
    exit 1
fi

# Extract MAJOR.MINOR from version
MAJOR_MINOR=$(echo "$VERSION" | sed -E 's/^([0-9]+\.[0-9]+)\..*/\1/')
RELEASE_BRANCH="release/${MAJOR_MINOR}"
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)

# Check branch policy
echo -e "${CYAN}📋 Release Channel: ${CHANNEL}${NC}"
echo -e "${CYAN}📋 Current Branch: ${CURRENT_BRANCH}${NC}"

if [ "$CHANNEL" == "alpha" ]; then
    if [ "$CURRENT_BRANCH" != "main" ]; then
        echo -e "${YELLOW}⚠️  Warning: Alpha releases should be from 'main' branch${NC}"
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
elif [[ "$CHANNEL" =~ ^(beta|rc|stable)$ ]]; then
    if [ "$CURRENT_BRANCH" != "$RELEASE_BRANCH" ] && [ "$CURRENT_BRANCH" != "main" ]; then
        echo -e "${YELLOW}⚠️  Warning: ${CHANNEL} releases should be from '${RELEASE_BRANCH}' branch${NC}"
        if [ "$CURRENT_BRANCH" == "main" ]; then
            echo -e "${BLUE}💡 Tip: Create release branch with: git checkout -b ${RELEASE_BRANCH}${NC}"
        fi
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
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
echo -e "${CYAN}📋 Release Summary:${NC}"
echo "  Version: ${VERSION}"
echo "  Channel: ${CHANNEL}"
echo "  Tag: ${TAG}"
echo "  Branch: ${CURRENT_BRANCH}"
echo ""
echo "Next steps:"
echo "  1. Review changes: git show HEAD"
echo "  2. Review tag: git show ${TAG}"
if [ "$CHANNEL" == "alpha" ]; then
    echo "  3. Push changes: git push origin main"
    echo "  4. Push tag: git push origin ${TAG}"
    echo ""
    echo "Or push everything at once:"
    echo -e "  ${YELLOW}git push origin main && git push origin ${TAG}${NC}"
elif [[ "$CHANNEL" =~ ^(beta|rc|stable)$ ]]; then
    if [ "$CURRENT_BRANCH" == "$RELEASE_BRANCH" ]; then
        echo "  3. Push changes: git push origin ${RELEASE_BRANCH}"
        echo "  4. Push tag: git push origin ${TAG}"
        echo ""
        echo "Or push everything at once:"
        echo -e "  ${YELLOW}git push origin ${RELEASE_BRANCH} && git push origin ${TAG}${NC}"
        if [ "$CHANNEL" == "stable" ]; then
            echo ""
            echo -e "${CYAN}💡 After stable release, merge to main:${NC}"
            echo "  git checkout main"
            echo "  git merge ${RELEASE_BRANCH}"
            echo "  git push origin main"
        fi
    else
        echo "  3. Create release branch: git checkout -b ${RELEASE_BRANCH}"
        echo "  4. Push branch: git push origin ${RELEASE_BRANCH}"
        echo "  5. Push tag: git push origin ${TAG}"
    fi
fi
echo ""
echo "The release workflow will automatically:"
echo "  - Build wheels for all platforms (manylinux, macOS, Windows)"
echo "  - Build Rust documentation"
echo "  - Build and push Docker images"
echo "  - Create GitHub Release (${CHANNEL} channel)"
echo "  - Upload all assets to release"
if [ "$CHANNEL" == "stable" ]; then
    echo "  - Upload to PyPI (if PYPI_API_TOKEN is set)"
fi

