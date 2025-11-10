#!/usr/bin/env python3
"""
Canary runner for examples.

Automatically tests examples to detect regressions.
"""
import json
import subprocess
import sys
import time
from pathlib import Path


def run_canary_tests():
    """Run canary tests on examples."""
    examples_dir = Path("examples")
    results = {}
    failures = []
    
    print("🧪 Running canary tests on examples...")
    
    for example_file in sorted(examples_dir.glob("**/*.zhar")):
        print(f"  Testing {example_file}...")
        
        try:
            start = time.perf_counter()
            result = subprocess.run(
                ["python", "cli/zhar.py", "run", str(example_file)],
                capture_output=True,
                timeout=30,
                text=True
            )
            end = time.perf_counter()
            
            if result.returncode == 0:
                results[str(example_file)] = {
                    "status": "success",
                    "time": end - start,
                    "stdout": result.stdout[:200],  # First 200 chars
                }
                print(f"    ✅ Success ({end - start:.3f}s)")
            else:
                results[str(example_file)] = {
                    "status": "failed",
                    "time": end - start,
                    "stdout": result.stdout[:200],
                    "stderr": result.stderr[:200],
                }
                failures.append(str(example_file))
                print(f"    ❌ Failed ({end - start:.3f}s)")
                
        except subprocess.TimeoutExpired:
            results[str(example_file)] = {
                "status": "timeout",
                "time": 30.0,
                "stderr": "Timeout after 30s",
            }
            failures.append(str(example_file))
            print(f"    ⏱️ Timeout")
            
        except Exception as e:
            results[str(example_file)] = {
                "status": "error",
                "error": str(e),
            }
            failures.append(str(example_file))
            print(f"    ❌ Error: {e}")
    
    # Summary
    total = len(results)
    successful = sum(1 for r in results.values() if r.get("status") == "success")
    failed = len(failures)
    
    print(f"\n📊 Canary Test Summary:")
    print(f"  Total: {total}")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    
    if failures:
        print(f"\n❌ Failed examples:")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    else:
        print(f"\n✅ All canary tests passed!")
        return 0


if __name__ == "__main__":
    exit_code = run_canary_tests()
    sys.exit(exit_code)

