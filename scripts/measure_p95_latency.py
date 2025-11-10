#!/usr/bin/env python3
"""
Measure P95 latency in REPL/CLI.

Measures P95 latency for compile/run operations in REPL and CLI.
"""
import time
import statistics
import sys
from pathlib import Path
from typing import List, Dict, Any


def measure_p95_latency_repl(code: str, iterations: int = 1000) -> Dict[str, float]:
    """Measure P95 latency in REPL."""
    from core.lexer import Lexer
    from core.parser import Parser
    from core.compiler import Compiler
    from core.vm import VM
    from core.observability import get_observability
    
    observability = get_observability()
    latencies: List[float] = []
    
    for _ in range(iterations):
        start = time.perf_counter()
        
        try:
            # Compile
            with observability.compile_span("repl", len(code)):
                lexer = Lexer(code)
                parser = Parser(lexer.tokenize())
                compiler = Compiler()
                bytecode = compiler.compile(parser.parse())
                compile_time = time.perf_counter() - start
            
            # Run
            run_start = time.perf_counter()
            with observability.run_span("repl", len(code)):
                vm = VM()
                vm.run_module(bytecode)
                run_time = time.perf_counter() - run_start
            
            total_time = time.perf_counter() - start
            latencies.append(total_time * 1000)  # Convert to ms
            
            # Record metrics
            observability.record_compile("repl", len(code), compile_time)
            observability.record_run("repl", len(code), run_time)
        except Exception:
            # Skip failed iterations
            continue
    
    if not latencies:
        return {
            "p50": 0.0,
            "p95": 0.0,
            "p99": 0.0,
            "mean": 0.0,
            "std": 0.0,
        }
    
    latencies.sort()
    p50_idx = int(len(latencies) * 0.50)
    p95_idx = int(len(latencies) * 0.95)
    p99_idx = int(len(latencies) * 0.99)
    
    return {
        "p50": latencies[p50_idx],
        "p95": latencies[p95_idx],
        "p99": latencies[p99_idx],
        "mean": statistics.mean(latencies),
        "std": statistics.stdev(latencies) if len(latencies) > 1 else 0.0,
    }


def measure_p95_latency_cli(filepath: Path, iterations: int = 100) -> Dict[str, float]:
    """Measure P95 latency in CLI."""
    from core.lexer import Lexer
    from core.parser import Parser
    from core.compiler import Compiler
    from core.vm import VM
    from core.observability import get_observability
    
    code = filepath.read_text(encoding="utf-8")
    observability = get_observability()
    latencies: List[float] = []
    
    for _ in range(iterations):
        start = time.perf_counter()
        
        try:
            # Compile
            with observability.compile_span(str(filepath), len(code)):
                lexer = Lexer(code)
                parser = Parser(lexer.tokenize())
                compiler = Compiler()
                bytecode = compiler.compile(parser.parse())
                compile_time = time.perf_counter() - start
            
            # Run
            run_start = time.perf_counter()
            with observability.run_span(str(filepath), len(code)):
                vm = VM()
                vm.run_module(bytecode)
                run_time = time.perf_counter() - run_start
            
            total_time = time.perf_counter() - start
            latencies.append(total_time * 1000)  # Convert to ms
            
            # Record metrics
            observability.record_compile(str(filepath), len(code), compile_time)
            observability.record_run(str(filepath), len(code), run_time)
        except Exception:
            # Skip failed iterations
            continue
    
    if not latencies:
        return {
            "p50": 0.0,
            "p95": 0.0,
            "p99": 0.0,
            "mean": 0.0,
            "std": 0.0,
        }
    
    latencies.sort()
    p50_idx = int(len(latencies) * 0.50)
    p95_idx = int(len(latencies) * 0.95)
    p99_idx = int(len(latencies) * 0.99)
    
    return {
        "p50": latencies[p50_idx],
        "p95": latencies[p95_idx],
        "p99": latencies[p99_idx],
        "mean": statistics.mean(latencies),
        "std": statistics.stdev(latencies) if len(latencies) > 1 else 0.0,
    }


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Measure P95 latency in REPL/CLI")
    parser.add_argument("--mode", choices=["repl", "cli"], default="repl", help="Mode: repl or cli")
    parser.add_argument("--code", type=str, help="Code to test (for REPL)")
    parser.add_argument("--file", type=Path, help="File to test (for CLI)")
    parser.add_argument("--iterations", type=int, default=1000, help="Number of iterations")
    
    args = parser.parse_args()
    
    if args.mode == "repl":
        if not args.code:
            args.code = "нека x = 10 + 20"
        
        print(f"🔬 Measuring P95 latency in REPL mode...")
        print(f"Code: {args.code}")
        print(f"Iterations: {args.iterations}")
        
        results = measure_p95_latency_repl(args.code, args.iterations)
        
        print(f"\n📊 P95 Latency Results:")
        print(f"  P50: {results['p50']:.3f}ms")
        print(f"  P95: {results['p95']:.3f}ms")
        print(f"  P99: {results['p99']:.3f}ms")
        print(f"  Mean: {results['mean']:.3f}ms")
        print(f"  Std: {results['std']:.3f}ms")
    else:
        if not args.file:
            print("Error: --file required for CLI mode")
            sys.exit(1)
        
        print(f"🔬 Measuring P95 latency in CLI mode...")
        print(f"File: {args.file}")
        print(f"Iterations: {args.iterations}")
        
        results = measure_p95_latency_cli(args.file, args.iterations)
        
        print(f"\n📊 P95 Latency Results:")
        print(f"  P50: {results['p50']:.3f}ms")
        print(f"  P95: {results['p95']:.3f}ms")
        print(f"  P99: {results['p99']:.3f}ms")
        print(f"  Mean: {results['mean']:.3f}ms")
        print(f"  Std: {results['std']:.3f}ms")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

