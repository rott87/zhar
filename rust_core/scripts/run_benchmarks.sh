#!/bin/bash
# Скрипт за изпълнение на benchmarks и логване на резултатите

set -e

cd "$(dirname "$0")/.."

echo "Running VM benchmarks..."
cargo bench --bench vm_benchmark -- --output-format json > benchmarks/vm_results.json

echo "Running regression tests..."
cargo bench --bench regression_tests -- --output-format json > benchmarks/regression_results.json

echo "Generating HTML reports..."
cargo bench --bench vm_benchmark
cargo bench --bench regression_tests

echo "Benchmarks completed!"
echo "Results saved in:"
echo "  - benchmarks/vm_results.json"
echo "  - benchmarks/regression_results.json"
echo "  - benchmark_results.csv"
echo "  - target/criterion/ (HTML reports)"

