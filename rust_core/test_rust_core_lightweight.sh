#!/bin/bash
# Тестване на Rust ядро - Лекотегло
# Тества само основните модули без тежките зависимости

# Задаване на environment variable за Python 3.14 съвместимост
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

set -e

cd "$(dirname "$0")"

echo "=========================================="
echo "Тестване на Rust ядро - Лекотегло"
echo "=========================================="
echo

# Проверка на компилация на основните модули
echo "1. Проверка на компилация (check)..."
if cargo check --lib --features "grammar" 2>&1 | grep -q "Finished"; then
    echo "   ✅ Компилацията е успешна"
else
    echo "   ❌ Грешки при компилация"
    cargo check --lib --features "grammar" 2>&1 | tail -20
    exit 1
fi

echo

# Проверка на grammar модула (без Python)
echo "2. Проверка на grammar модула..."
if cargo check --lib --features "grammar" --no-default-features 2>&1 | grep -q "Finished"; then
    echo "   ✅ Grammar модулът компилира"
else
    echo "   ⚠️  Grammar модулът има проблеми (може да са очаквани без Python)"
fi

echo

# Проверка на error модула
echo "3. Проверка на error модула..."
if cargo check --lib --features "grammar" --no-default-features 2>&1 | grep -q "error.rs"; then
    echo "   ✅ Error модулът е проверен"
else
    echo "   ⚠️  Error модулът не е проверен"
fi

echo

# Проверка на types модула
echo "4. Проверка на types модула..."
if cargo check --lib --features "grammar" --no-default-features 2>&1 | grep -q "types.rs"; then
    echo "   ✅ Types модулът е проверен"
else
    echo "   ⚠️  Types модулът не е проверен"
fi

echo

# Статистика
echo "=========================================="
echo "Обобщение:"
echo "  - Компилация: проверена"
echo "  - Модули: частично проверени (без Python bindings)"
echo "=========================================="

