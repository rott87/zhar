#!/usr/bin/env python3
"""
Helper script to run the truth-set benchmarks and enforce regression gates.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from truth_set import TruthSetBenchmark, BenchmarkResult  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
BASELINE_PATH = ROOT / "benchmarks" / "truth_set_baseline.json"
RESULTS_PATH = ROOT / "benchmarks" / "truth_set_results.json"
DEFAULT_THRESHOLD = 5.0  # percent


def load_baseline(path: Path) -> dict[str, BenchmarkResult]:
    if not path.exists():
        raise FileNotFoundError(f"Baseline file not found: {path}")
    benchmark = TruthSetBenchmark()
    return benchmark.load_results(str(path))


def main() -> None:
    threshold = float(os.environ.get("TRUTH_SET_THRESHOLD", DEFAULT_THRESHOLD))

    benchmark = TruthSetBenchmark()
    results = benchmark.run_all()
    benchmark.results = results
    benchmark.save_results(str(RESULTS_PATH))

    baseline = load_baseline(BASELINE_PATH)
    comparison = benchmark.compare_results(baseline, results, threshold)

    failing = [name for name, ok in comparison.items() if not ok]
    if failing:
        print("❌ Performance regression detected (>{:.1f}% change):".format(threshold))
        for name in failing:
            base = baseline[name]
            curr = results[name]
            delta = curr.mean_time_ms - base.mean_time_ms
            percent = (delta / base.mean_time_ms) * 100 if base.mean_time_ms else 0
            print(
                f"  - {name}: baseline {base.mean_time_ms:.3f} ms -> "
                f"{curr.mean_time_ms:.3f} ms ({percent:+.2f}%)"
            )
        sys.exit(1)

    print(
        "✅ Truth-set benchmarks within threshold (≤{:.1f}% change for all tests)".format(
            threshold
        )
    )


if __name__ == "__main__":
    main()

