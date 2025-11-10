#!/usr/bin/env python3
"""
Benchmark regression testing script.

Compares current benchmark results with baseline and fails if regression > 5%.
"""
import json
import sys
from pathlib import Path
from benchmarks.truth_set import TruthSetBenchmark, BenchmarkResult


def main():
    """Run benchmark regression tests."""
    baseline_file = Path("benchmarks/truth_set_baseline.json")
    current_file = Path("benchmarks/truth_set_results.json")
    threshold = 5.0  # 5% threshold
    
    # Load baseline
    if not baseline_file.exists():
        print(f"⚠️ Baseline file not found: {baseline_file}")
        print("Creating baseline from current results...")
        
        # Run benchmarks
        benchmark = TruthSetBenchmark()
        results = benchmark.run_all()
        benchmark.results = results
        benchmark.save_results(str(baseline_file))
        
        print(f"✅ Created baseline with {len(results)} benchmarks")
        return 0
    
    # Load baseline and current results
    benchmark = TruthSetBenchmark()
    baseline = benchmark.load_results(str(baseline_file))
    
    if not current_file.exists():
        print(f"⚠️ Current results file not found: {current_file}")
        print("Running benchmarks...")
        results = benchmark.run_all()
        benchmark.results = results
        benchmark.save_results(str(current_file))
        current = results
    else:
        current = benchmark.load_results(str(current_file))
    
    # Compare results
    comparison = benchmark.compare_results(baseline, current, threshold)
    
    # Report results
    print("\n📊 Benchmark Regression Results:")
    print(f"Threshold: {threshold}%")
    print(f"Baseline: {baseline_file}")
    print(f"Current: {current_file}\n")
    
    failed = []
    passed = []
    
    for name, passed_test in comparison.items():
        if name in baseline and name in current:
            baseline_result = baseline[name]
            current_result = current[name]
            
            if baseline_result.mean_time_ms > 0:
                change_percent = abs((current_result.mean_time_ms - baseline_result.mean_time_ms) / baseline_result.mean_time_ms * 100)
                status = "✅" if passed_test else "❌"
                print(f"{status} {name}: {change_percent:.2f}% change "
                      f"({baseline_result.mean_time_ms:.3f}ms → {current_result.mean_time_ms:.3f}ms)")
                
                if passed_test:
                    passed.append(name)
                else:
                    failed.append(name)
            else:
                print(f"⚠️ {name}: Baseline time is 0, skipping")
    
    print(f"\n✅ Passed: {len(passed)}/{len(comparison)}")
    print(f"❌ Failed: {len(failed)}/{len(comparison)}")
    
    if failed:
        print(f"\n❌ Regression detected in {len(failed)} benchmarks:")
        for name in failed:
            print(f"  - {name}")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

