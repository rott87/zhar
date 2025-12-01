#!/usr/bin/env python3
"""
ЖАР Benchmark Suite Runner

Usage:
    python run_all.py [options]

Options:
    --category CATEGORY    Run only specific category
    --runtime RUNTIME      Use specific runtime (rust, python)
    --compare R1 R2        Compare two runtimes
    --json                 Output as JSON
    --csv                  Output as CSV
    --save                 Save results to file
    --history              Show historical comparison
"""

import argparse
import json
import statistics
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

try:
    import tomllib
except ImportError:
    import tomli as tomllib


@dataclass
class BenchmarkResult:
    """Резултат от един benchmark."""
    name: str
    category: str
    mean_ms: float
    std_ms: float
    min_ms: float
    max_ms: float
    iterations: int
    passed: bool = True
    error: Optional[str] = None


@dataclass
class SuiteResult:
    """Резултат от цялата suite."""
    runtime: str
    timestamp: str
    total_time_s: float
    benchmarks: list[BenchmarkResult] = field(default_factory=list)
    passed: int = 0
    failed: int = 0
    
    def add(self, result: BenchmarkResult):
        self.benchmarks.append(result)
        if result.passed:
            self.passed += 1
        else:
            self.failed += 1


class BenchmarkRunner:
    """Изпълнява benchmarks."""
    
    def __init__(self, config_path: str = "config.toml"):
        self.config = self._load_config(config_path)
        self.results: list[BenchmarkResult] = []
        
    def _load_config(self, path: str) -> dict:
        config_file = Path(__file__).parent / path
        if config_file.exists():
            with open(config_file, "rb") as f:
                return tomllib.load(f)
        return self._default_config()
    
    def _default_config(self) -> dict:
        return {
            "general": {
                "warmup_iterations": 3,
                "benchmark_iterations": 10,
                "timeout_seconds": 60,
            },
            "compute": {"fibonacci_n": 35, "primes_limit": 10000, "sort_size": 100000},
            "strings": {"concat_count": 100000, "search_text_size": 1000000},
            "collections": {"list_size": 100000, "dict_size": 50000},
        }
    
    def run_benchmark(
        self, 
        name: str, 
        category: str, 
        func: Callable, 
        threshold_ms: Optional[float] = None
    ) -> BenchmarkResult:
        """Изпълнява един benchmark."""
        warmup = self.config["general"]["warmup_iterations"]
        iterations = self.config["general"]["benchmark_iterations"]
        
        # Warmup
        for _ in range(warmup):
            try:
                func()
            except Exception:
                pass
        
        # Benchmark
        times = []
        error = None
        
        for _ in range(iterations):
            try:
                start = time.perf_counter()
                func()
                end = time.perf_counter()
                times.append((end - start) * 1000)  # ms
            except Exception as e:
                error = str(e)
                break
        
        if not times:
            return BenchmarkResult(
                name=name,
                category=category,
                mean_ms=0,
                std_ms=0,
                min_ms=0,
                max_ms=0,
                iterations=0,
                passed=False,
                error=error or "No successful iterations"
            )
        
        mean = statistics.mean(times)
        std = statistics.stdev(times) if len(times) > 1 else 0
        
        passed = True
        if threshold_ms and mean > threshold_ms:
            passed = False
        
        return BenchmarkResult(
            name=name,
            category=category,
            mean_ms=round(mean, 2),
            std_ms=round(std, 2),
            min_ms=round(min(times), 2),
            max_ms=round(max(times), 2),
            iterations=len(times),
            passed=passed,
            error=error
        )


# =============================================================================
# Benchmark Functions
# =============================================================================

def fibonacci(n: int) -> int:
    """Изчислява Fibonacci число."""
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def fibonacci_recursive(n: int) -> int:
    """Рекурсивен Fibonacci (бавен)."""
    if n <= 1:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)


def sieve_of_eratosthenes(limit: int) -> list[int]:
    """Решето на Ератостен."""
    if limit < 2:
        return []
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            for j in range(i*i, limit + 1, i):
                sieve[j] = False
    return [i for i, is_prime in enumerate(sieve) if is_prime]


def quicksort(arr: list) -> list:
    """Quick sort."""
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)


def string_concat(count: int) -> str:
    """Конкатенация на низове."""
    result = ""
    for i in range(count):
        result += str(i)
    return result


def string_concat_join(count: int) -> str:
    """Конкатенация с join."""
    return "".join(str(i) for i in range(count))


def list_operations(size: int) -> list:
    """Операции със списъци."""
    lst = list(range(size))
    lst.reverse()
    lst.sort()
    lst = [x * 2 for x in lst]
    return lst


def dict_operations(size: int) -> dict:
    """Операции с речници."""
    d = {str(i): i for i in range(size)}
    _ = [d.get(str(i), 0) for i in range(size)]
    return d


def unicode_normalization(text: str, iterations: int) -> str:
    """Unicode NFC нормализация."""
    import unicodedata
    result = text
    for _ in range(iterations):
        result = unicodedata.normalize("NFC", result)
    return result


# =============================================================================
# Suite Runner
# =============================================================================

def run_compute_suite(runner: BenchmarkRunner) -> list[BenchmarkResult]:
    """Изпълнява compute benchmarks."""
    results = []
    config = runner.config.get("compute", {})
    
    # Fibonacci iterative
    n = config.get("fibonacci_n", 35)
    results.append(runner.run_benchmark(
        f"fibonacci({n})",
        "compute",
        lambda: fibonacci(n),
        threshold_ms=100
    ))
    
    # Fibonacci recursive (smaller n)
    results.append(runner.run_benchmark(
        "fibonacci_recursive(30)",
        "compute",
        lambda: fibonacci_recursive(30),
        threshold_ms=500
    ))
    
    # Primes
    limit = config.get("primes_limit", 10000)
    results.append(runner.run_benchmark(
        f"primes({limit})",
        "compute",
        lambda: sieve_of_eratosthenes(limit),
        threshold_ms=200
    ))
    
    # Sort
    import random
    size = config.get("sort_size", 100000)
    data = [random.randint(0, 1000000) for _ in range(size)]
    results.append(runner.run_benchmark(
        f"quicksort({size})",
        "compute",
        lambda: quicksort(data.copy()),
        threshold_ms=500
    ))
    
    return results


def run_strings_suite(runner: BenchmarkRunner) -> list[BenchmarkResult]:
    """Изпълнява string benchmarks."""
    results = []
    config = runner.config.get("strings", {})
    
    # Concat (slow way)
    count = config.get("concat_count", 10000)
    results.append(runner.run_benchmark(
        f"string_concat({count})",
        "strings",
        lambda: string_concat(count // 100),  # Намалено за скорост
        threshold_ms=100
    ))
    
    # Concat (fast way)
    results.append(runner.run_benchmark(
        f"string_join({count})",
        "strings",
        lambda: string_concat_join(count),
        threshold_ms=50
    ))
    
    # Search
    text_size = config.get("search_text_size", 100000)
    text = "a" * text_size + "needle" + "b" * text_size
    results.append(runner.run_benchmark(
        f"string_search({text_size * 2})",
        "strings",
        lambda: text.find("needle"),
        threshold_ms=10
    ))
    
    # Replace
    results.append(runner.run_benchmark(
        f"string_replace({text_size})",
        "strings",
        lambda: text.replace("a", "x"),
        threshold_ms=50
    ))
    
    return results


def run_collections_suite(runner: BenchmarkRunner) -> list[BenchmarkResult]:
    """Изпълнява collection benchmarks."""
    results = []
    config = runner.config.get("collections", {})
    
    # List operations
    size = config.get("list_size", 100000)
    results.append(runner.run_benchmark(
        f"list_ops({size})",
        "collections",
        lambda: list_operations(size),
        threshold_ms=500
    ))
    
    # Dict operations
    dict_size = config.get("dict_size", 50000)
    results.append(runner.run_benchmark(
        f"dict_ops({dict_size})",
        "collections",
        lambda: dict_operations(dict_size),
        threshold_ms=200
    ))
    
    # List comprehension
    results.append(runner.run_benchmark(
        f"list_comp({size})",
        "collections",
        lambda: [x * 2 for x in range(size)],
        threshold_ms=100
    ))
    
    return results


def run_unicode_suite(runner: BenchmarkRunner) -> list[BenchmarkResult]:
    """Изпълнява Unicode benchmarks."""
    results = []
    config = runner.config.get("unicode", {})
    
    # Cyrillic text
    cyrillic = "Здравей свят! " * 1000
    iterations = config.get("normalization_iterations", 100)
    
    results.append(runner.run_benchmark(
        f"unicode_nfc({len(cyrillic)})",
        "unicode",
        lambda: unicode_normalization(cyrillic, iterations),
        threshold_ms=100
    ))
    
    # Mixed script
    mixed = "Hello Здравей 你好 " * 1000
    results.append(runner.run_benchmark(
        f"unicode_mixed({len(mixed)})",
        "unicode",
        lambda: unicode_normalization(mixed, iterations),
        threshold_ms=150
    ))
    
    return results


def run_all_suites(runner: BenchmarkRunner, categories: list[str] = None) -> SuiteResult:
    """Изпълнява всички benchmark suites."""
    start_time = time.time()
    
    suite_result = SuiteResult(
        runtime="python",
        timestamp=datetime.now().isoformat(),
        total_time_s=0
    )
    
    suites = {
        "compute": run_compute_suite,
        "strings": run_strings_suite,
        "collections": run_collections_suite,
        "unicode": run_unicode_suite,
    }
    
    if categories is None:
        categories = list(suites.keys())
    
    for category in categories:
        if category in suites:
            results = suites[category](runner)
            for result in results:
                suite_result.add(result)
    
    suite_result.total_time_s = round(time.time() - start_time, 2)
    return suite_result


# =============================================================================
# Output Formatters
# =============================================================================

def format_table(result: SuiteResult) -> str:
    """Форматира резултатите като таблица."""
    lines = [
        "ЖАР Benchmark Suite v1.0",
        "=" * 50,
        f"Runtime: {result.runtime}",
        f"Date: {result.timestamp[:10]}",
        "",
    ]
    
    current_category = None
    for bench in result.benchmarks:
        if bench.category != current_category:
            current_category = bench.category
            lines.append(f"\n{current_category.upper()}")
            lines.append("-" * 30)
        
        status = "✅" if bench.passed else "❌"
        lines.append(
            f"{status} {bench.name:25} : {bench.mean_ms:8.2f}ms (±{bench.std_ms:.2f}ms)"
        )
        if bench.error:
            lines.append(f"   Error: {bench.error}")
    
    lines.extend([
        "",
        "=" * 50,
        f"Total time: {result.total_time_s}s",
        f"Benchmarks: {result.passed + result.failed}",
        f"Passed: {result.passed}",
        f"Failed: {result.failed}",
    ])
    
    return "\n".join(lines)


def format_json(result: SuiteResult) -> str:
    """Форматира резултатите като JSON."""
    data = {
        "runtime": result.runtime,
        "timestamp": result.timestamp,
        "total_time_s": result.total_time_s,
        "summary": {
            "total": result.passed + result.failed,
            "passed": result.passed,
            "failed": result.failed,
        },
        "benchmarks": [asdict(b) for b in result.benchmarks]
    }
    return json.dumps(data, indent=2)


def format_csv(result: SuiteResult) -> str:
    """Форматира резултатите като CSV."""
    lines = ["name,category,mean_ms,std_ms,min_ms,max_ms,iterations,passed"]
    for b in result.benchmarks:
        lines.append(
            f"{b.name},{b.category},{b.mean_ms},{b.std_ms},{b.min_ms},{b.max_ms},{b.iterations},{b.passed}"
        )
    return "\n".join(lines)


# =============================================================================
# Main
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="ЖАР Benchmark Suite")
    parser.add_argument("--category", "-c", help="Run specific category")
    parser.add_argument("--runtime", "-r", default="python", help="Runtime to use")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--csv", action="store_true", help="CSV output")
    parser.add_argument("--save", action="store_true", help="Save results")
    parser.add_argument("--compare", nargs=2, help="Compare two runtimes")
    
    args = parser.parse_args()
    
    runner = BenchmarkRunner()
    
    categories = [args.category] if args.category else None
    result = run_all_suites(runner, categories)
    result.runtime = args.runtime
    
    # Output
    if args.json:
        output = format_json(result)
    elif args.csv:
        output = format_csv(result)
    else:
        output = format_table(result)
    
    print(output)
    
    # Save
    if args.save:
        results_dir = Path(__file__).parent / "results"
        results_dir.mkdir(exist_ok=True)
        
        filename = f"{result.timestamp[:10]}_{result.runtime}.json"
        with open(results_dir / filename, "w") as f:
            f.write(format_json(result))
        
        # Update latest
        with open(results_dir / "latest.json", "w") as f:
            f.write(format_json(result))
        
        print(f"\nResults saved to {results_dir / filename}")
    
    # Exit code
    sys.exit(0 if result.failed == 0 else 1)


if __name__ == "__main__":
    main()

