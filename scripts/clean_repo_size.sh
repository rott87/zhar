#!/bin/bash
# Скрипт за почистване на repo size - премахва build артефакти от git

set -e

echo "🧹 Cleaning repository size..."
echo ""

# Премахва build артефакти от git index (но запазва файловете локално)
echo "📦 Removing build artifacts from git..."

REMOVED=0

# CMake dependencies - използваме git ls-files за да намерим всички
echo "  - Removing CMake _deps directories..."
while IFS= read -r file; do
    git rm -r --cached "$file" 2>/dev/null && REMOVED=$((REMOVED + 1)) || true
done < <(git ls-files | grep -E "(build.*_deps|_deps/)" | head -100)

# Rust target directories
echo "  - Removing Rust target directories..."
while IFS= read -r file; do
    git rm -r --cached "$file" 2>/dev/null && REMOVED=$((REMOVED + 1)) || true
done < <(git ls-files | grep -E "target/" | head -100)

# Compiled binaries (.so files)
echo "  - Removing compiled binaries..."
while IFS= read -r file; do
    git rm --cached "$file" 2>/dev/null && REMOVED=$((REMOVED + 1)) || true
done < <(git ls-files | grep -E '\.(so|dll|dylib)$' | head -50)

# CMake build artifacts
echo "  - Removing CMake build artifacts..."
while IFS= read -r file; do
    git rm -r --cached "$file" 2>/dev/null && REMOVED=$((REMOVED + 1)) || true
done < <(git ls-files | grep -E "(CMakeFiles|CMakeCache|cmake_install|Makefile)" | head -50)

echo ""
echo "✅ Removed $REMOVED files/directories from git index"
echo ""
echo "📊 Current repository size:"
git count-objects -vH | grep "size-pack" || true
echo ""
echo "⚠️  Note: Files are still on disk but removed from git."
echo "   Next steps:"
echo "   1. Review changes: git status"
echo "   2. Commit: git commit -m 'chore: Remove build artifacts from git'"
echo "   3. Clean git history: git gc --prune=now --aggressive"

