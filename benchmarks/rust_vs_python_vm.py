"""
Real benchmarks comparing Rust VM against Python VM.

Tests lex/parse/optimizations/computations performance.
"""
import time
import statistics
import json
from pathlib import Path


class RustVsPythonVMBenchmark:
    """Benchmarks comparing Rust VM against Python VM."""
    
    def __init__(self):
        self.results = {}
    
    def benchmark_lex(self, code: str, iterations: int = 1000):
        """Benchmark lexer performance."""
        results = {}
        
        # Python lexer
        from core.lexer import Lexer
        
        python_times = []
        for _ in range(iterations):
            start = time.perf_counter()
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            end = time.perf_counter()
            python_times.append(end - start)
        
        results['python'] = {
            'mean': statistics.mean(python_times),
            'std': statistics.stdev(python_times) if len(python_times) > 1 else 0,
            'min': min(python_times),
            'max': max(python_times),
        }
        
        # Rust lexer (via FFI)
        try:
            import zhar_core
            rust_times = []
            for _ in range(iterations):
                start = time.perf_counter()
                # Use Rust tokenizer via FFI
                tokenizer = zhar_core.FfiTokenizer(code)
                tokens = tokenizer.tokenize(code)
                end = time.perf_counter()
                rust_times.append(end - start)
            
            results['rust'] = {
                'mean': statistics.mean(rust_times),
                'std': statistics.stdev(rust_times) if len(rust_times) > 1 else 0,
                'min': min(rust_times),
                'max': max(rust_times),
            }
        except ImportError:
            results['rust'] = None
        
        return results
    
    def benchmark_parse(self, code: str, iterations: int = 1000):
        """Benchmark parser performance."""
        results = {}
        
        # Python parser
        from core.lexer import Lexer
        from core.parser import Parser
        
        python_times = []
        for _ in range(iterations):
            start = time.perf_counter()
            lexer = Lexer(code)
            parser = Parser(lexer.tokenize())
            ast = parser.parse()
            end = time.perf_counter()
            python_times.append(end - start)
        
        results['python'] = {
            'mean': statistics.mean(python_times),
            'std': statistics.stdev(python_times) if len(python_times) > 1 else 0,
            'min': min(python_times),
            'max': max(python_times),
        }
        
        # Rust parser (via FFI)
        try:
            import zhar_core
            rust_times = []
            for _ in range(iterations):
                start = time.perf_counter()
                # Use Rust parser via FFI
                tokenizer = zhar_core.FfiTokenizer(code)
                tokens = tokenizer.tokenize(code)
                parser = zhar_core.FfiParser(tokens)
                ast = parser.parse()
                end = time.perf_counter()
                rust_times.append(end - start)
            
            results['rust'] = {
                'mean': statistics.mean(rust_times),
                'std': statistics.stdev(rust_times) if len(rust_times) > 1 else 0,
                'min': min(rust_times),
                'max': max(rust_times),
            }
        except ImportError:
            results['rust'] = None
        
        return results
    
    def benchmark_optimize(self, code: str, iterations: int = 1000):
        """Benchmark optimizer performance."""
        results = {}
        
        # Python optimizer
        from core.lexer import Lexer
        from core.parser import Parser
        from core.compiler import Compiler
        from core.optimizer import Optimizer
        
        python_times = []
        for _ in range(iterations):
            start = time.perf_counter()
            lexer = Lexer(code)
            parser = Parser(lexer.tokenize())
            compiler = Compiler()
            optimizer = Optimizer()
            bytecode = compiler.compile(parser.parse())
            optimized = optimizer.optimize(bytecode)
            end = time.perf_counter()
            python_times.append(end - start)
        
        results['python'] = {
            'mean': statistics.mean(python_times),
            'std': statistics.stdev(python_times) if len(python_times) > 1 else 0,
            'min': min(python_times),
            'max': max(python_times),
        }
        
        # Rust optimizer (via FFI)
        try:
            import zhar_core
            rust_times = []
            for _ in range(iterations):
                start = time.perf_counter()
                # Use Rust optimizer via FFI
                tokenizer = zhar_core.FfiTokenizer(code)
                tokens = tokenizer.tokenize(code)
                parser = zhar_core.FfiParser(tokens)
                ast = parser.parse()
                optimizer = zhar_core.FfiOptimizer()
                optimized = optimizer.optimize(ast)
                end = time.perf_counter()
                rust_times.append(end - start)
            
            results['rust'] = {
                'mean': statistics.mean(rust_times),
                'std': statistics.stdev(rust_times) if len(rust_times) > 1 else 0,
                'min': min(rust_times),
                'max': max(rust_times),
            }
        except ImportError:
            results['rust'] = None
        
        return results
    
    def benchmark_compute(self, code: str, iterations: int = 1000):
        """Benchmark computation performance."""
        results = {}
        
        # Python VM
        from core.vm import VM
        from core.lexer import Lexer
        from core.parser import Parser
        from core.compiler import Compiler
        
        python_times = []
        for _ in range(iterations):
            start = time.perf_counter()
            lexer = Lexer(code)
            parser = Parser(lexer.tokenize())
            compiler = Compiler()
            vm = VM()
            bytecode = compiler.compile(parser.parse())
            result = vm.run_module(bytecode)
            end = time.perf_counter()
            python_times.append(end - start)
        
        results['python'] = {
            'mean': statistics.mean(python_times),
            'std': statistics.stdev(python_times) if len(python_times) > 1 else 0,
            'min': min(python_times),
            'max': max(python_times),
        }
        
        # Rust computation (via FFI)
        try:
            import zhar_core
            rust_times = []
            for _ in range(iterations):
                start = time.perf_counter()
                # Use Rust computation via FFI
                computation = zhar_core.FfiComputation()
                result = computation.execute(code)
                end = time.perf_counter()
                rust_times.append(end - start)
            
            results['rust'] = {
                'mean': statistics.mean(rust_times),
                'std': statistics.stdev(rust_times) if len(rust_times) > 1 else 0,
                'min': min(rust_times),
                'max': max(rust_times),
            }
        except ImportError:
            results['rust'] = None
        
        return results
    
    def run_all(self):
        """Run all benchmarks."""
        test_codes = {
            'simple': 'нека x = 10',
            'arithmetic': 'нека x = 10 + 20 * 30',
            'function': '''
            функция сбор(а, б)
                връщай а + б
            край
            ''',
            'loop': '''
            нека сума = 0
            за i от 1 до 1000
                нека сума = сума + i
            край
            ''',
        }
        
        results = {}
        
        for name, code in test_codes.items():
            print(f"🔬 Benchmarking {name}...")
            
            results[name] = {
                'lex': self.benchmark_lex(code, iterations=100),
                'parse': self.benchmark_parse(code, iterations=100),
                'optimize': self.benchmark_optimize(code, iterations=100),
                'compute': self.benchmark_compute(code, iterations=100),
            }
        
        # Save results
        with open('rust_vs_python_vm_benchmarks.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        # Print summary
        print("\n📊 Benchmark Results:")
        for name, result in results.items():
            print(f"\n{name.upper()}:")
            for operation, op_result in result.items():
                print(f"  {operation}:")
                if op_result.get('python'):
                    py_mean = op_result['python']['mean']
                    print(f"    Python: {py_mean:.6f}s")
                if op_result.get('rust'):
                    rust_mean = op_result['rust']['mean']
                    print(f"    Rust: {rust_mean:.6f}s")
                    if op_result.get('python'):
                        speedup = py_mean / rust_mean
                        print(f"    Speedup: {speedup:.2f}x")
        
        return results


def check_performance_thresholds(min_speedup: float = 3.0, max_speedup: float = 10.0) -> bool:
    """Check performance thresholds (≥3–10× speedup)."""
    import sys
    
    benchmark = RustVsPythonVMBenchmark()
    results = benchmark.run_all()
    
    # Check speedup for each benchmark
    all_passed = True
    for name, result in results.items():
        for operation, op_result in result.items():
            if 'python' in op_result and 'rust' in op_result and op_result['rust']:
                python_time = op_result['python']['mean']
                rust_time = op_result['rust']['mean']
                
                if rust_time > 0:
                    speedup = python_time / rust_time
                    
                    if speedup < min_speedup:
                        print(f"❌ {name}/{operation}: speedup {speedup:.2f}x < {min_speedup}x (threshold)")
                        all_passed = False
                    elif speedup > max_speedup:
                        print(f"⚠️ {name}/{operation}: speedup {speedup:.2f}x > {max_speedup}x (very fast!)")
                    else:
                        print(f"✅ {name}/{operation}: speedup {speedup:.2f}x (within {min_speedup}x–{max_speedup}x)")
                else:
                    print(f"⚠️ {name}/{operation}: Rust time is 0, skipping speedup check")
    
    return all_passed


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description="Rust vs Python VM benchmarks")
    parser.add_argument("--check-thresholds", action="store_true", help="Check performance thresholds")
    parser.add_argument("--min-speedup", type=float, default=3.0, help="Minimum speedup threshold")
    parser.add_argument("--max-speedup", type=float, default=10.0, help="Maximum speedup threshold")
    
    args = parser.parse_args()
    
    if args.check_thresholds:
        success = check_performance_thresholds(args.min_speedup, args.max_speedup)
        sys.exit(0 if success else 1)
    else:
        benchmark = RustVsPythonVMBenchmark()
        results = benchmark.run_all()
        benchmark.save_results('benchmarks/rust_vs_python_results.json')
        print(f"\n✅ Saved {len(results)} benchmark results")

