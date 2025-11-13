#!/bin/bash
# Generate changelog for release
# Usage: ./generate_changelog.sh [version] [previous_tag]

set -e

# Colors
BLUE='\033[0;34m'
NC='\033[0m'

VERSION="${1:-$(grep '^version = ' pyproject.toml | sed 's/version = "\(.*\)"/\1/')}"
PREVIOUS_TAG="${2:-$(git describe --tags --abbrev=0 HEAD^ 2>/dev/null || echo "")}"

echo -e "${BLUE}📝 Generating changelog for v${VERSION}${NC}"
echo ""

if [ -z "$PREVIOUS_TAG" ]; then
    echo "## Release v${VERSION}" > CHANGELOG_RELEASE.md
    echo "" >> CHANGELOG_RELEASE.md
    echo "Initial release or first automated release." >> CHANGELOG_RELEASE.md
else
    echo "## Release v${VERSION}" > CHANGELOG_RELEASE.md
    echo "" >> CHANGELOG_RELEASE.md
    echo "### Changes since ${PREVIOUS_TAG}" >> CHANGELOG_RELEASE.md
    echo "" >> CHANGELOG_RELEASE.md
    
    # Get commits
    git log "${PREVIOUS_TAG}..HEAD" --pretty=format:'- %s (%h)' --no-merges >> CHANGELOG_RELEASE.md
    
    echo "" >> CHANGELOG_RELEASE.md
    echo "### Full Changelog" >> CHANGELOG_RELEASE.md
    echo "" >> CHANGELOG_RELEASE.md
    echo "\`\`\`" >> CHANGELOG_RELEASE.md
    git log "${PREVIOUS_TAG}..HEAD" --pretty=format:'%h - %s (%an, %ar)' --no-merges >> CHANGELOG_RELEASE.md
    echo "\`\`\`" >> CHANGELOG_RELEASE.md
fi

echo "✅ Changelog generated: CHANGELOG_RELEASE.md"
cat CHANGELOG_RELEASE.md

