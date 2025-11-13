#!/bin/bash
# Stop all ЖАР services

set -e

PROJECT_ROOT="$(dirname "$0")/.."
cd "$PROJECT_ROOT"

echo "🛑 Stopping all ЖАР services..."

docker-compose down

echo "✅ All services stopped!"

