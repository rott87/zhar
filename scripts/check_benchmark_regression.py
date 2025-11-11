#!/usr/bin/env python3
"""
Benchmark regression checker for C++ Core.

Compares current benchmark results with baseline and fails if regression > 5%.
Uses Google Benchmark JSON format.

Usage:
    python scripts/check_benchmark_regression.py current.json baseline.json
"""

import json
import sys
import os
from pathlib import Path
from typing import Dict, List, Optional

# Regression threshold (5%)
REGRESSION_THRESHOLD = 0.05  # 5%

# Traffic light thresholds
GREEN_THRESHOLD = 0.02   # < 2% change = green
YELLOW_THRESHOLD = 0.05  # 2-5% change = yellow
# > 5% change = red (fails)


def load_benchmark_json(filepath: str) -> Optional[Dict]:
    """Load Google Benchmark JSON output."""
    if not os.path.exists(filepath):
        print(f"Warning: Baseline file not found: {filepath}")
        return None
    
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    # Google Benchmark JSON format: {"benchmarks": [...]}
    if isinstance(data, dict) and 'benchmarks' in data:
        return {b['name']: b for b in data['benchmarks']}
    elif isinstance(data, list):
        return {b['name']: b for b in data}
    else:
        print(f"Warning: Unknown JSON format in {filepath}")
        return None


def calculate_regression(current: Dict, baseline: Dict) -> Dict[str, float]:
    """Calculate regression percentage for each benchmark."""
    regressions = {}
    
    for name, current_bench in current.items():
        if name not in baseline:
            print(f"Warning: New benchmark '{name}' not in baseline")
            continue
        
        baseline_bench = baseline[name]
        
        # Use 'real_time' or 'cpu_time' (Google Benchmark format)
        current_time = current_bench.get('real_time', current_bench.get('cpu_time', 0))
        baseline_time = baseline_bench.get('real_time', baseline_bench.get('cpu_time', 0))
        
        if baseline_time == 0:
            print(f"Warning: Baseline time is 0 for '{name}'")
            continue
        
        # Calculate percentage change (positive = slower, negative = faster)
        regression = (current_time - baseline_time) / baseline_time
        regressions[name] = regression
    
    return regressions


def get_traffic_light_status(regression: float) -> str:
    """Get traffic light status for regression."""
    abs_regression = abs(regression)
    
    if abs_regression < GREEN_THRESHOLD:
        return "🟢 GREEN"
    elif abs_regression < YELLOW_THRESHOLD:
        return "🟡 YELLOW"
    else:
        return "🔴 RED"


def main():
    if len(sys.argv) < 2:
        print("Usage: python check_benchmark_regression.py current.json [baseline.json]")
        sys.exit(1)
    
    current_file = sys.argv[1]
    baseline_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Try to find baseline in standard location
    if not baseline_file:
        baseline_file = "core/native/cpp/benchmarks/truth_set_baseline.json"
        if not os.path.exists(baseline_file):
            baseline_file = "benchmarks/truth_set_baseline.json"
    
    # Load benchmarks
    current = load_benchmark_json(current_file)
    if not current:
        print(f"Error: Could not load current benchmarks from {current_file}")
        sys.exit(1)
    
    baseline = load_benchmark_json(baseline_file) if baseline_file else None
    
    if not baseline:
        print(f"Warning: No baseline found. Creating baseline from current results.")
        # Create baseline directory
        baseline_dir = Path(baseline_file).parent if baseline_file else Path("benchmarks")
        baseline_dir.mkdir(parents=True, exist_ok=True)
        
        # Save current as baseline
        baseline_path = baseline_dir / "truth_set_baseline.json"
        with open(baseline_path, 'w') as f:
            json.dump({"benchmarks": list(current.values())}, f, indent=2)
        
        print(f"Baseline created at {baseline_path}")
        sys.exit(0)
    
    # Calculate regressions
    regressions = calculate_regression(current, baseline)
    
    if not regressions:
        print("No benchmarks to compare")
        sys.exit(0)
    
    # Print results
    print("\n" + "=" * 80)
    print("Benchmark Regression Report")
    print("=" * 80)
    print(f"{'Benchmark':<40} {'Change':>10} {'Status':>15}")
    print("-" * 80)
    
    has_regression = False
    has_improvement = False
    
    for name, regression in sorted(regressions.items()):
        percentage = regression * 100
        status = get_traffic_light_status(regression)
        
        if regression > REGRESSION_THRESHOLD:
            has_regression = True
            symbol = "⬆️"
        elif regression < -REGRESSION_THRESHOLD:
            has_improvement = True
            symbol = "⬇️"
        else:
            symbol = "➡️"
        
        change_str = f"{symbol} {percentage:+.2f}%"
        print(f"{name:<40} {change_str:>10} {status:>15}")
    
    print("-" * 80)
    
    # Summary
    total = len(regressions)
    regressed = sum(1 for r in regressions.values() if r > REGRESSION_THRESHOLD)
    improved = sum(1 for r in regressions.values() if r < -REGRESSION_THRESHOLD)
    stable = total - regressed - improved
    
    print(f"\nSummary:")
    print(f"  Total benchmarks: {total}")
    print(f"  🔴 Regressed (>5%): {regressed}")
    print(f"  🟡 Stable (-5% to +5%): {stable}")
    print(f"  🟢 Improved (>5% faster): {improved}")
    print("=" * 80)
    
    # Exit code
    if has_regression:
        print("\n❌ REGRESSION DETECTED: Some benchmarks are >5% slower")
        sys.exit(1)
    elif has_improvement:
        print("\n✅ IMPROVEMENT: Some benchmarks are >5% faster")
        sys.exit(0)
    else:
        print("\n✅ STABLE: All benchmarks within ±5% threshold")
        sys.exit(0)


if __name__ == "__main__":
    main()

