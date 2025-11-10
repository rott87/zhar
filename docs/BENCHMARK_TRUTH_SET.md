# Benchmark Truth Set

Canonical benchmarks for regression testing with benchstat Δ ≤ 5%.

## Overview

The benchmark truth set consists of 18 canonical benchmarks covering:
- **Algebra**: addition, multiplication, division
- **Strings**: concatenation, length, substring
- **Collections**: list append/access/iterate, dict set/get/iterate
- **I/O**: write, read
- **Functions**: function calls, recursion
- **Control Flow**: nested loops, conditionals
- **Expressions**: complex expressions

## Benchmarks

### Algebra
1. **algebra_add** - Sum of numbers from 1 to 1000
2. **algebra_multiply** - Product of numbers from 1 to 100
3. **algebra_divide** - Division by 2, 1000 times

### Strings
4. **string_concat** - String concatenation, 100 iterations
5. **string_length** - String length calculation, 1000 iterations
6. **string_substring** - String substring extraction, 1000 iterations

### Collections
7. **list_append** - List append, 1000 elements
8. **list_access** - List access by index, 1000 iterations
9. **list_iterate** - List iteration, 1000 elements
10. **dict_set** - Dictionary set, 1000 keys
11. **dict_get** - Dictionary get, 1000 keys
12. **dict_iterate** - Dictionary iteration, 1000 keys

### I/O
13. **io_write** - I/O write (print), 100 iterations
14. **io_read** - I/O read (placeholder)

### Functions
15. **function_call** - Function call, 1000 iterations
16. **recursion** - Recursive Fibonacci(20)

### Control Flow
17. **nested_loops** - Nested loops, 100x100
18. **conditional** - Conditional statements, 1000 iterations
19. **complex_expression** - Complex expressions, 1000 iterations

## Usage

### Run Benchmarks

```bash
# Run all benchmarks
python benchmarks/truth_set.py

# Results saved to benchmarks/truth_set_results.json
```

### Regression Testing

```bash
# Check for regressions
python scripts/benchmark_regression.py

# Compares current results with baseline
# Fails if regression > 5%
```

### CI Integration

Benchmark regression tests run automatically in CI:
- On every push to main/develop
- On pull requests
- Daily at 2 AM

## Regression Threshold

- **Threshold**: ≤ 5% change (benchstat Δ ≤ 5%)
- **Baseline**: `benchmarks/truth_set_baseline.json`
- **Current**: `benchmarks/truth_set_results.json`

## Baseline Update

Baseline is updated automatically on main branch:
- After successful benchmark runs
- Baseline stored in `benchmarks/truth_set_baseline.json`

## Benchmark Format

```json
{
  "name": "algebra_add",
  "mean_time_ms": 10.5,
  "std_dev_ms": 0.2,
  "min_time_ms": 10.0,
  "max_time_ms": 11.0,
  "iterations": 100,
  "ops_per_sec": 95.24
}
```

## CI Workflow

```yaml
# .github/workflows/benchmark-regression.yml
- Run truth set benchmarks
- Check for regressions (≤ 5% threshold)
- Update baseline on main branch
```

## Best Practices

1. **Run benchmarks on stable hardware** - Consistent results require stable environment
2. **Warm up before benchmarking** - Allow system to stabilize
3. **Multiple iterations** - Average over multiple runs for accuracy
4. **Monitor regressions** - Alert on > 5% performance degradation
5. **Update baseline regularly** - Keep baseline current with improvements

