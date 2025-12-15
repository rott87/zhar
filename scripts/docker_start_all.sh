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
echo "  📚 Documentation: http://localhost:1000"
echo "  🎮 Playground: http://localhost:1001"
echo "  🧮 Calculator: http://localhost:1002"
echo "  🌐 Web Interpreter: http://localhost:1003"
echo "  🖥️  Dashboard: http://localhost:1004"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo "To check status: docker-compose ps"

