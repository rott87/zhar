#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Test Runners - Quick Start Script
# ═══════════════════════════════════════════════════════════════════════════════
# 📅 Build: 01.12.2025
# ═══════════════════════════════════════════════════════════════════════════════

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Create test-results directories
mkdir -p test-results/{python,rust,integration,benchmarks}

echo "═══════════════════════════════════════════════════════════════════════════════"
echo "🔥 ЖАР Test Runners v3.1.0"
echo "📅 01.12.2025"
echo "═══════════════════════════════════════════════════════════════════════════════"

case "${1:-help}" in
    python|py)
        echo "🐍 Running Python tests..."
        sudo docker compose -f runners/docker-compose.yml up zhar-runner-python --build
        ;;
    
    rust|rs)
        echo "🦀 Running Rust tests..."
        sudo docker compose -f runners/docker-compose.yml up zhar-runner-rust --build
        ;;
    
    integration|int)
        echo "🔗 Running Integration tests..."
        sudo docker compose -f runners/docker-compose.yml up zhar-runner-integration --build
        ;;
    
    benchmark|bench)
        echo "📊 Running Benchmarks..."
        sudo docker compose -f runners/docker-compose.yml up zhar-runner-benchmark --build
        ;;
    
    all)
        echo "🧪 Running ALL tests..."
        sudo docker compose -f runners/docker-compose.yml up --build
        ;;
    
    ci)
        echo "🏃 Starting CI Runner..."
        sudo docker compose -f runners/docker-compose.yml run --rm zhar-runner-ci "$2"
        ;;
    
    build)
        echo "🔧 Building all runners..."
        sudo docker compose -f runners/docker-compose.yml build
        ;;
    
    clean)
        echo "🧹 Cleaning up..."
        sudo docker compose -f runners/docker-compose.yml down -v
        sudo docker system prune -f
        ;;
    
    status)
        echo "📋 Runner status..."
        sudo docker compose -f runners/docker-compose.yml ps
        ;;
    
    logs)
        echo "📜 Runner logs..."
        sudo docker compose -f runners/docker-compose.yml logs -f
        ;;
    
    dashboard|dash|ui)
        echo "🖥️ Starting Dashboard..."
        sudo docker compose -f runners/docker-compose.yml up zhar-runner-dashboard -d --build
        echo ""
        echo "✅ Dashboard running at: http://localhost:9000"
        ;;
    
    help|*)
        echo ""
        echo "Usage: ./runners/run.sh [command]"
        echo ""
        echo "Commands:"
        echo "  python, py      Run Python tests"
        echo "  rust, rs        Run Rust tests"
        echo "  integration     Run integration tests"
        echo "  benchmark       Run benchmarks"
        echo "  all             Run all tests"
        echo "  ci [cmd]        Run CI runner with command"
        echo "  dashboard       Start web dashboard (port 9000)"
        echo "  build           Build all runners"
        echo "  clean           Clean up containers"
        echo "  status          Show runner status"
        echo "  logs            Show runner logs"
        echo "  help            Show this help"
        echo ""
        echo "Examples:"
        echo "  ./runners/run.sh python"
        echo "  ./runners/run.sh all"
        echo "  ./runners/run.sh dashboard"
        echo "  ./runners/run.sh ci test-all"
        echo "  ./runners/run.sh ci lint"
        echo ""
        ;;
esac

