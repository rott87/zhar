#!/bin/bash
# Бързо тестване на Rust ядрото с оптимизации

set -e

cd "$(dirname "$0")"

export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
export CARGO_INCREMENTAL=1
export CARGO_NET_GIT_FETCH_WITH_CLI=true

echo "=========================================="
echo "Бързо тестване на Rust ядро"
echo "=========================================="
echo

# Използвай всички налични ядра за компилация (автоматично)
# CARGO_BUILD_JOBS се определя автоматично

echo "1. Бърза компилация (check)..."
time cargo check --lib 2>&1 | tail -5

echo
echo "2. Бързи unit тестове (error модул)..."
time cargo test --lib error:: --no-fail-fast 2>&1 | tail -10

echo
echo "=========================================="
echo "Готово!"
echo "=========================================="

