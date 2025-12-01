#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Self-Hosted Runner Entrypoint
# ═══════════════════════════════════════════════════════════════════════════════

set -e

echo "═══════════════════════════════════════════════════════════════════════════════"
echo "🔥 ЖАР Self-Hosted CI Runner v3.1.0"
echo "📅 Build: 01.12.2025"
echo "⏰ Started: $(date '+%d.%m.%Y %H:%M:%S')"
echo "═══════════════════════════════════════════════════════════════════════════════"

# Show versions
echo ""
echo "📦 Installed versions:"
echo "  Python: $(python --version 2>&1)"
echo "  Rust:   $(rustc --version 2>&1)"
echo "  Cargo:  $(cargo --version 2>&1)"
echo "  Node:   $(node --version 2>&1)"
echo "  npm:    $(npm --version 2>&1)"
echo ""

case "$1" in
    --help|-h)
        echo "Usage: docker run zhar-runner [command]"
        echo ""
        echo "Commands:"
        echo "  test-python     Run Python tests"
        echo "  test-rust       Run Rust tests"
        echo "  test-all        Run all tests"
        echo "  lint            Run linters"
        echo "  build           Build all components"
        echo "  benchmark       Run benchmarks"
        echo "  shell           Start interactive shell"
        echo ""
        ;;
    
    test-python)
        echo "🐍 Running Python tests..."
        cd /runner/work
        pytest tests/ -v --cov=core --cov-report=term-missing
        ;;
    
    test-rust)
        echo "🦀 Running Rust tests..."
        cd /runner/work/rust_core
        cargo test --all-features
        ;;
    
    test-all)
        echo "🧪 Running all tests..."
        cd /runner/work
        
        echo ""
        echo "═══ Python Tests ═══"
        pytest tests/ -v --timeout=120 || true
        
        echo ""
        echo "═══ Rust Tests ═══"
        cd /runner/work/rust_core
        cargo test --all-features || true
        
        echo ""
        echo "✅ All tests complete"
        ;;
    
    lint)
        echo "🔍 Running linters..."
        cd /runner/work
        
        echo ""
        echo "═══ Python Lint ═══"
        ruff check core/ zpm/ cli/ tests/ || true
        black --check core/ zpm/ cli/ tests/ || true
        
        echo ""
        echo "═══ Rust Lint ═══"
        cd /runner/work/rust_core
        cargo fmt -- --check || true
        cargo clippy --all-targets -- -D warnings || true
        
        echo ""
        echo "✅ Linting complete"
        ;;
    
    build)
        echo "🔧 Building all components..."
        cd /runner/work
        
        echo ""
        echo "═══ Python Build ═══"
        pip install -e . || true
        
        echo ""
        echo "═══ Rust Build ═══"
        cd /runner/work/rust_core
        cargo build --release || true
        
        echo ""
        echo "═══ LSP Build ═══"
        cd /runner/work/lsp
        cargo build --release || true
        
        echo ""
        echo "✅ Build complete"
        ;;
    
    benchmark)
        echo "📊 Running benchmarks..."
        cd /runner/work
        python benchmarks/run_all.py
        ;;
    
    shell)
        echo "🐚 Starting interactive shell..."
        exec /bin/bash
        ;;
    
    *)
        echo "Running custom command: $@"
        exec "$@"
        ;;
esac

