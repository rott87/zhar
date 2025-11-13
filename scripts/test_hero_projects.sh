#!/bin/bash
# Test script for Hero Projects

set -e

echo "🧪 Testing Hero Projects..."

PROJECT_ROOT="$(dirname "$0")/.."
FAILED=0

# Test CLI Task Manager
echo ""
echo "📋 Testing CLI Task Manager..."
cd "$PROJECT_ROOT/hero_projects/cli_task_manager"
if python3 -m cli.zhar check task_manager.zhar 2>/dev/null; then
    echo "✅ CLI Task Manager: Syntax OK"
else
    echo "❌ CLI Task Manager: Syntax errors"
    FAILED=$((FAILED + 1))
fi

# Test IoT Simulator
echo ""
echo "🔌 Testing IoT Simulator..."
cd "$PROJECT_ROOT/hero_projects/iot_sensor_simulator"
if python3 -m cli.zhar check simulator.zhar 2>/dev/null; then
    echo "✅ IoT Simulator: Syntax OK"
else
    echo "❌ IoT Simulator: Syntax errors"
    FAILED=$((FAILED + 1))
fi

# Test Web Calculator (check if Flask is available)
echo ""
echo "🌐 Testing Web Calculator..."
cd "$PROJECT_ROOT/hero_projects/web_calculator"
if python3 -c "import flask" 2>/dev/null; then
    if python3 -c "import sys; sys.path.insert(0, '$PROJECT_ROOT'); from core.syntax.parser import parse; parse('печат(1+1)')" 2>/dev/null; then
        echo "✅ Web Calculator: Dependencies OK"
    else
        echo "⚠️  Web Calculator: ЖАР core not available (expected in development)"
    fi
else
    echo "⚠️  Web Calculator: Flask not installed (run: pip install flask flask-cors)"
fi

# Summary
echo ""
if [ $FAILED -eq 0 ]; then
    echo "✅ All tests passed!"
    exit 0
else
    echo "❌ $FAILED test(s) failed"
    exit 1
fi

