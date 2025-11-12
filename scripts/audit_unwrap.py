#!/usr/bin/env python3
"""Audit unwrap() usage in Rust code.

This script finds all unwrap() calls in Rust code and categorizes them
by location (production code vs tests/benches) and criticality.
"""

import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Critical paths that should not have unwrap()
CRITICAL_PATHS = [
    "src/lib.rs",
    "src/vm.rs",
    "src/compiler.rs",
    "src/parser.rs",
    "src/lexer.rs",
    "src/typechecker.rs",
]

# Patterns to identify test/bench files
TEST_PATTERNS = [
    r"test",
    r"bench",
    r"#[cfg\(test\)]",
    r"#[test]",
    r"#\[bench\]",
]

def is_test_file(content: str, filepath: str) -> bool:
    """Check if file is a test or benchmark file."""
    # Check filename
    if any(pattern in filepath.lower() for pattern in ["test", "bench"]):
        return True
    
    # Check content for test attributes
    if any(re.search(pattern, content) for pattern in TEST_PATTERNS):
        return True
    
    return False

def find_unwrap_calls(filepath: Path) -> List[Tuple[int, str]]:
    """Find all unwrap() calls in a file."""
    unwrap_calls = []
    
    try:
        content = filepath.read_text(encoding="utf-8")
        lines = content.split("\n")
        
        for line_num, line in enumerate(lines, 1):
            # Find unwrap() calls (but not in comments)
            if re.search(r"\.unwrap\(\)", line) and not line.strip().startswith("//"):
                # Get context (previous and next lines)
                context_start = max(0, line_num - 2)
                context_end = min(len(lines), line_num + 2)
                context = "\n".join(lines[context_start:context_end])
                unwrap_calls.append((line_num, context))
    except Exception as e:
        print(f"⚠️  Error reading {filepath}: {e}", file=sys.stderr)
    
    return unwrap_calls

def audit_rust_code(base_path: Path) -> Dict[str, any]:
    """Audit Rust code for unwrap() usage."""
    results = {
        "production": [],
        "tests": [],
        "critical": [],
        "total_production": 0,
        "total_tests": 0,
        "total_critical": 0,
    }
    
    # Find all Rust files
    rust_files = list(base_path.rglob("*.rs"))
    
    for rust_file in rust_files:
        # Skip target directory
        if "target" in str(rust_file):
            continue
        
        relative_path = rust_file.relative_to(base_path)
        content = rust_file.read_text(encoding="utf-8")
        
        # Find unwrap() calls
        unwrap_calls = find_unwrap_calls(rust_file)
        
        if not unwrap_calls:
            continue
        
        is_test = is_test_file(content, str(relative_path))
        is_critical = str(relative_path) in CRITICAL_PATHS
        
        for line_num, context in unwrap_calls:
            entry = {
                "file": str(relative_path),
                "line": line_num,
                "context": context,
            }
            
            if is_critical:
                results["critical"].append(entry)
                results["total_critical"] += 1
            elif is_test:
                results["tests"].append(entry)
                results["total_tests"] += 1
            else:
                results["production"].append(entry)
                results["total_production"] += 1
    
    return results

def print_report(results: Dict[str, any]):
    """Print audit report."""
    print("=" * 70)
    print("Rust unwrap() Audit Report")
    print("=" * 70)
    print()
    
    print("📊 Summary:")
    print(f"  - Production code: {results['total_production']} unwrap() calls")
    print(f"  - Test/bench code: {results['total_tests']} unwrap() calls")
    print(f"  - Critical paths: {results['total_critical']} unwrap() calls")
    print()
    
    if results["total_critical"] > 0:
        print("🚨 CRITICAL: unwrap() calls in critical paths:")
        print("-" * 70)
        for entry in results["critical"][:10]:
            print(f"  {entry['file']}:{entry['line']}")
            print(f"    {entry['context'][:60]}...")
            print()
    
    if results["total_production"] > 0:
        print("⚠️  Production code unwrap() calls (first 10):")
        print("-" * 70)
        for entry in results["production"][:10]:
            print(f"  {entry['file']}:{entry['line']}")
            print(f"    {entry['context'][:60]}...")
            print()
    
    print("=" * 70)
    
    # Exit code based on critical issues
    if results["total_critical"] > 0:
        print("❌ Audit failed: unwrap() calls found in critical paths")
        sys.exit(1)
    elif results["total_production"] > 20:
        print("⚠️  Audit warning: many unwrap() calls in production code")
        sys.exit(0)
    else:
        print("✅ Audit passed: no critical issues found")
        sys.exit(0)

def main():
    """Main function."""
    if len(sys.argv) > 1:
        base_path = Path(sys.argv[1])
    else:
        base_path = Path("rust_core")
    
    if not base_path.exists():
        print(f"❌ Error: {base_path} does not exist", file=sys.stderr)
        sys.exit(1)
    
    results = audit_rust_code(base_path)
    print_report(results)

if __name__ == "__main__":
    main()

