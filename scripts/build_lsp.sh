#!/bin/bash
# Build script for ЖАР Language Server

set -e

echo "🔨 Building ЖАР Language Server..."

# Navigate to lsp directory
cd "$(dirname "$0")/../lsp"

# Build release version
echo "📦 Building release version..."
cargo build --release

# Copy binary to releases directory
echo "📋 Copying binary to releases directory..."
mkdir -p ../releases/lsp
cp target/release/zhar_lsp ../releases/lsp/
chmod +x ../releases/lsp/zhar_lsp

echo "✅ Build complete! Binary: ../releases/lsp/zhar_lsp"

