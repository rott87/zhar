#!/bin/bash
echo "=== Rust Analyzer Debug ==="
echo ""
echo "1. Workspace folder:"
pwd
echo ""
echo "2. Rust core Cargo.toml:"
ls -la rust_core/Cargo.toml
echo ""
echo "3. Rust-analyzer процес:"
ps aux | grep rust-analyzer | grep -v grep | head -1
echo ""
echo "4. Cargo check:"
cd rust_core && cargo check --lib 2>&1 | tail -2
echo ""
echo "5. VS Code settings:"
cat .vscode/settings.json | grep -A 5 "rust-analyzer"
