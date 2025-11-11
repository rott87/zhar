# C++ Core v3 Benchmark Baselines

This directory contains benchmark baseline files for regression testing.

## Files

- `truth_set_baseline.json` - Baseline benchmark results (Google Benchmark JSON format)

## Usage

### Running Regression Tests

```bash
# Build with benchmarks enabled
cd core/native/cpp
cmake -B build-Release -DCMAKE_BUILD_TYPE=Release -DZHAR_ENABLE_BENCHMARKS=ON -DZHAR_V3=ON
cmake --build build-Release

# Run benchmarks
cd build-Release
./zhar_benchmarks --benchmark_min_time=0.5 --benchmark_format=json > benchmarks_current.json

# Check for regressions
python3 ../../scripts/check_benchmark_regression.py benchmarks_current.json ../benchmarks/truth_set_baseline.json
```

### Updating Baseline

```bash
# After verifying improvements, update baseline
cp build-Release/benchmarks_current.json ../benchmarks/truth_set_baseline.json
git add benchmarks/truth_set_baseline.json
git commit -m "Update benchmark baseline"
```

## Regression Thresholds

- 🟢 **GREEN**: < 2% change (acceptable)
- 🟡 **YELLOW**: 2-5% change (warning)
- 🔴 **RED**: > 5% change (fails CI)

## CI Integration

Benchmark regression tests run automatically in CI:
- On every push to main/develop
- On pull requests (warning only)
- Baseline updated automatically on main branch

## Benchmark Categories

1. **Lexer**: Tokenization performance
2. **Parser**: AST generation performance
3. **Compiler**: End-to-end compilation (lex + parse + ZIR)
4. **VM**: Execution performance
5. **End-to-end**: Full compile + execute cycle

