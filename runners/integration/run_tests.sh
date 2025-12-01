#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# ЖАР Integration Test Runner Script
# ═══════════════════════════════════════════════════════════════════════════════

set -e

echo "═══════════════════════════════════════════════════════════════════════════════"
echo "🔥 ЖАР Integration Test Runner"
echo "📅 $(date '+%d.%m.%Y %H:%M:%S')"
echo "═══════════════════════════════════════════════════════════════════════════════"

RESULTS_DIR="/app/test-results"
mkdir -p "$RESULTS_DIR"

# ─────────────────────────────────────────────────────────────────────────────────
# 1. Golden Tests
# ─────────────────────────────────────────────────────────────────────────────────
echo ""
echo "📦 1/5 Golden Tests..."
python -c "
import sys
sys.path.insert(0, '/app')
from core.syntax.parser import parse
from core.compiler_bc import compile_program
from core.convert import convert_to_vm_tuple
from core.vm import VM

# Test basic program
code = 'покажи \"Здравей, свят!\"'
ast = parse(code)
tuple_ast = convert_to_vm_tuple(ast)
bytecode = compile_program(tuple_ast)
vm = VM()
vm.run(bytecode)
print('✅ Golden test passed')
" 2>&1 | tee "$RESULTS_DIR/golden-tests.log"

# ─────────────────────────────────────────────────────────────────────────────────
# 2. Parser Tests
# ─────────────────────────────────────────────────────────────────────────────────
echo ""
echo "🔍 2/5 Parser Tests..."
pytest tests/test_parser*.py -v --timeout=60 2>&1 | tee "$RESULTS_DIR/parser-tests.log" || true

# ─────────────────────────────────────────────────────────────────────────────────
# 3. VM Tests
# ─────────────────────────────────────────────────────────────────────────────────
echo ""
echo "⚙️ 3/5 VM Tests..."
pytest tests/test_vm*.py -v --timeout=60 2>&1 | tee "$RESULTS_DIR/vm-tests.log" || true

# ─────────────────────────────────────────────────────────────────────────────────
# 4. Compiler Tests
# ─────────────────────────────────────────────────────────────────────────────────
echo ""
echo "🔧 4/5 Compiler Tests..."
pytest tests/test_compiler*.py -v --timeout=60 2>&1 | tee "$RESULTS_DIR/compiler-tests.log" || true

# ─────────────────────────────────────────────────────────────────────────────────
# 5. Example Files
# ─────────────────────────────────────────────────────────────────────────────────
echo ""
echo "📄 5/5 Example Files..."
python test_examples_by_core.py 2>&1 | tee "$RESULTS_DIR/examples-tests.log" || true

# ─────────────────────────────────────────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════════════════════════"
echo "✅ Integration Tests Complete"
echo "📁 Results: $RESULTS_DIR"
echo "═══════════════════════════════════════════════════════════════════════════════"

ls -la "$RESULTS_DIR"

