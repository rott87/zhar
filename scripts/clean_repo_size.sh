#!/bin/bash
# Скрипт за почистване на repo size - премахва build артефакти от git

set -e

echo "🧹 Cleaning repository size..."
echo ""

# Премахва build артефакти от git index (но запазва файловете локално)
echo "📦 Removing build artifacts from git..."

# CMake dependencies
git rm -r --cached core/native/cpp/build*/_deps/ 2>/dev/null || true
git rm -r --cached core/native/cpp/*/build*/_deps/ 2>/dev/null || true

# Rust target directories
git rm -r --cached core/native/cpp/bindings/rust/target/ 2>/dev/null || true
git rm -r --cached **/target/ 2>/dev/null || true

# Compiled binaries (.so files)
git rm --cached core/native/cpp/build*/lib*.so* 2>/dev/null || true
git rm --cached core/native/go/lib*.so 2>/dev/null || true
git rm --cached lsp/target/**/*.so 2>/dev/null || true

# CMake build artifacts
git rm -r --cached core/native/cpp/build*/CMakeFiles/ 2>/dev/null || true
git rm --cached core/native/cpp/build*/CMakeCache.txt 2>/dev/null || true
git rm --cached core/native/cpp/build*/cmake_install.cmake 2>/dev/null || true
git rm --cached core/native/cpp/build*/Makefile 2>/dev/null || true

echo "✅ Build artifacts removed from git index"
echo ""
echo "📊 Current repository size:"
git count-objects -vH | grep "size-pack" || true
echo ""
echo "⚠️  Note: Files are still on disk but removed from git."
echo "   Run 'git commit' to finalize the cleanup."

