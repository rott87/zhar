#!/bin/bash
# Build all Docker images for ЖАР

set -e

echo "🐳 Building all ЖАР Docker images..."

PROJECT_ROOT="$(dirname "$0")/.."
cd "$PROJECT_ROOT"

# Build Playground
echo ""
echo "📦 Building Playground..."
docker build -t zhar-playground:latest -f playground_v3/Dockerfile .

# Build Web Calculator
echo ""
echo "📦 Building Web Calculator..."
docker build -t zhar-calculator:latest -f hero_projects/web_calculator/Dockerfile .

echo ""
echo "✅ All images built successfully!"
echo ""
echo "Available images:"
docker images | grep zhar

