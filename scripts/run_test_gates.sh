#!/bin/bash
# Скрипт за изпълнение на всички test gates локално

set -e

echo "🧪 Running Test Gates..."
echo ""

# Gate 1: Fuzz Tests
echo "🎲 Gate 1: Fuzz Tests"
echo "----------------------------------------"
if pytest tests/fuzz/ -m fuzz -v --tb=short; then
    echo "✅ Fuzz tests passed"
else
    echo "❌ Fuzz tests failed"
    exit 1
fi
echo ""

# Gate 2: Golden Tests
echo "📜 Gate 2: Golden Tests"
echo "----------------------------------------"
if pytest tests/golden/ -m golden -v --tb=short; then
    echo "✅ Golden tests passed"
else
    echo "❌ Golden tests failed"
    exit 1
fi
echo ""

# Gate 3: Integration Tests
echo "🔗 Gate 3: Integration Tests"
echo "----------------------------------------"
if pytest tests/integration/ -m integration -v --tb=short; then
    echo "✅ Integration tests passed"
else
    echo "❌ Integration tests failed"
    exit 1
fi
echo ""

# Gate 4: Coverage Check
echo "📊 Gate 4: Coverage Check (80% + Critical Paths)"
echo "----------------------------------------"
if pytest tests/ --cov=core --cov=cli \
    --cov-report=xml:coverage.xml \
    --cov-report=html:htmlcov \
    --cov-report=term-missing \
    --cov-fail-under=80 \
    -v --tb=short; then
    echo "✅ Coverage check passed (≥80%)"
else
    echo "❌ Coverage check failed (<80%)"
    exit 1
fi
echo ""

# Critical Paths Check
echo "📊 Checking Critical Paths Coverage (≥85%)"
echo "----------------------------------------"
if python scripts/check_critical_paths_coverage.py --coverage-xml=coverage.xml --min-coverage=85; then
    echo "✅ Critical paths coverage passed (≥85%)"
else
    echo "❌ Critical paths coverage failed (<85%)"
    exit 1
fi
echo ""

echo "✅ All test gates passed!"
echo ""
echo "Summary:"
echo "  🎲 Fuzz Tests: ✅"
echo "  📜 Golden Tests: ✅"
echo "  🔗 Integration Tests: ✅"
echo "  📊 Coverage (80%): ✅"
echo "  📊 Critical Paths (85%): ✅"

