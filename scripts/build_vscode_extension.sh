#!/bin/bash
# Build script for VS Code extension

set -e

echo "🔨 Building VS Code extension..."

# Navigate to extension directory
cd "$(dirname "$0")/../releases/lsp/vscode"

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed. Please install Node.js and npm."
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
npm install

# Compile TypeScript
echo "🔧 Compiling TypeScript..."
npm run compile

# Check if vsce is installed
if ! command -v vsce &> /dev/null; then
    echo "⚠️  vsce is not installed. Installing globally..."
    npm install -g @vscode/vsce
fi

# Package extension
echo "📦 Packaging extension..."
vsce package

echo "✅ Build complete! Extension package created in releases/lsp/vscode/"

