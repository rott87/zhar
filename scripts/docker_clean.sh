#!/bin/bash
# Clean Docker images and containers for ЖАР

set -e

echo "🧹 Cleaning ЖАР Docker resources..."

# Stop and remove containers
echo "Stopping containers..."
docker-compose down 2>/dev/null || true

# Remove images
echo "Removing images..."
docker rmi zhar-playground:latest 2>/dev/null || true
docker rmi zhar-calculator:latest 2>/dev/null || true

# Remove unused resources
echo "Pruning unused resources..."
docker system prune -f

echo "✅ Cleanup complete!"

