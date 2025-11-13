#!/bin/bash
# Start all ЖАР services with Docker Compose

set -e

PROJECT_ROOT="$(dirname "$0")/.."
cd "$PROJECT_ROOT"

echo "🚀 Starting all ЖАР services..."

# Start with docker-compose
docker-compose up -d

echo ""
echo "✅ All services started!"
echo ""
echo "Services:"
echo "  - Playground: http://localhost:8080"
echo "  - Web Calculator: http://localhost:5000"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"

