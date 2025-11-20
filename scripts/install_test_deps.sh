#!/bin/bash
# Скрипт за инсталация на тестови зависимости

set -e

echo "=========================================="
echo "Инсталация на Тестови Зависимости"
echo "=========================================="
echo ""

# Проверка дали сме в правилната директория
if [ ! -f "pyproject.toml" ]; then
    echo "❌ Грешка: pyproject.toml не е намерен"
    echo "   Изпълни скрипта от корена на проекта"
    exit 1
fi

echo "Инсталиране на dev dependencies..."
pip install -e ".[dev]"

echo ""
echo "Проверка на инсталацията..."

# Проверка на hypothesis
if python3 -c "import hypothesis" 2>/dev/null; then
    echo "✅ hypothesis - инсталиран"
else
    echo "❌ hypothesis - НЕ е инсталиран"
    exit 1
fi

# Проверка на pytest
if python3 -c "import pytest" 2>/dev/null; then
    echo "✅ pytest - инсталиран"
else
    echo "❌ pytest - НЕ е инсталиран"
    exit 1
fi

echo ""
echo "✅ Всички тестови зависимости са инсталирани!"
echo ""
echo "Можеш да изпълниш тестовете:"
echo "  pytest tests/"

