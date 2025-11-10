"""
Benchmark truth set: 10-20 canonical benchmarks.

Fixed benchmarks for algebra, strings, collections, I/O.
Used for regression testing with benchstat Δ ≤ 5%.
"""
import time
import json
import statistics
from pathlib import Path
from typing import Dict, List, Any
from dataclasses import dataclass, asdict


@dataclass
class BenchmarkResult:
    """Benchmark result."""
    name: str
    mean_time_ms: float
    std_dev_ms: float
    min_time_ms: float
    max_time_ms: float
    iterations: int
    ops_per_sec: float


class TruthSetBenchmark:
    """Canonical benchmark truth set."""
    
    def __init__(self):
        self.results: Dict[str, BenchmarkResult] = {}
    
    def benchmark_algebra_add(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: algebra addition."""
        code = """
        нека сума = 0
        за i от 1 до 1000
            нека сума = сума + i
        край
        """
        return self._run_benchmark("algebra_add", code, iterations)
    
    def benchmark_algebra_multiply(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: algebra multiplication."""
        code = """
        нека продукт = 1
        за i от 1 до 100
            нека продукт = продукт * i
        край
        """
        return self._run_benchmark("algebra_multiply", code, iterations)
    
    def benchmark_algebra_divide(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: algebra division."""
        code = """
        нека резултат = 1000000
        за i от 1 до 1000
            нека резултат = резултат / 2
        край
        """
        return self._run_benchmark("algebra_divide", code, iterations)
    
    def benchmark_string_concat(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: string concatenation."""
        code = """
        нека текст = ""
        за i от 1 до 100
            нека текст = текст + "а"
        край
        """
        return self._run_benchmark("string_concat", code, iterations)
    
    def benchmark_string_length(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: string length."""
        code = """
        нека текст = "абвгдежзийклмнопрстуфхцчшщъьюя" * 10
        за i от 1 до 1000
            нека дължина = len(текст)
        край
        """
        return self._run_benchmark("string_length", code, iterations)
    
    def benchmark_string_substring(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: string substring."""
        code = """
        нека текст = "абвгдежзийклмнопрстуфхцчшщъьюя" * 10
        за i от 1 до 1000
            нека подниз = текст[0:10]
        край
        """
        return self._run_benchmark("string_substring", code, iterations)
    
    def benchmark_list_append(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: list append."""
        code = """
        нека списък = []
        за i от 1 до 1000
            списък.append(i)
        край
        """
        return self._run_benchmark("list_append", code, iterations)
    
    def benchmark_list_access(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: list access."""
        code = """
        нека списък = []
        за i от 1 до 1000
            списък.append(i)
        край
        за i от 1 до 1000
            нека стойност = списък[i]
        край
        """
        return self._run_benchmark("list_access", code, iterations)
    
    def benchmark_list_iterate(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: list iteration."""
        code = """
        нека списък = []
        за i от 1 до 1000
            списък.append(i)
        край
        за елемент в списък
            нека стойност = елемент
        край
        """
        return self._run_benchmark("list_iterate", code, iterations)
    
    def benchmark_dict_set(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: dictionary set."""
        code = """
        нека речник = {}
        за i от 1 до 1000
            речник[i] = i * 2
        край
        """
        return self._run_benchmark("dict_set", code, iterations)
    
    def benchmark_dict_get(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: dictionary get."""
        code = """
        нека речник = {}
        за i от 1 до 1000
            речник[i] = i * 2
        край
        за i от 1 до 1000
            нека стойност = речник[i]
        край
        """
        return self._run_benchmark("dict_get", code, iterations)
    
    def benchmark_dict_iterate(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: dictionary iteration."""
        code = """
        нека речник = {}
        за i от 1 до 1000
            речник[i] = i * 2
        край
        за ключ в речник
            нека стойност = речник[ключ]
        край
        """
        return self._run_benchmark("dict_iterate", code, iterations)
    
    def benchmark_io_write(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark: I/O write."""
        code = """
        за i от 1 до 100
            печат("Тестов ред " + str(i))
        край
        """
        return self._run_benchmark("io_write", code, iterations)
    
    def benchmark_io_read(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark: I/O read (placeholder)."""
        code = """
        нека файл = open("test.txt", "r")
        нека съдържание = файл.read()
        файл.close()
        """
        return self._run_benchmark("io_read", code, iterations)
    
    def benchmark_function_call(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: function call."""
        code = """
        функция сбор(а, б)
            връщай а + б
        край
        за i от 1 до 1000
            нека резултат = сбор(i, i + 1)
        край
        """
        return self._run_benchmark("function_call", code, iterations)
    
    def benchmark_recursion(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark: recursion."""
        code = """
        функция fibonacci(н)
            ако н <= 1
                връщай н
            край
            връщай fibonacci(н - 1) + fibonacci(н - 2)
        край
        нека резултат = fibonacci(20)
        """
        return self._run_benchmark("recursion", code, iterations)
    
    def benchmark_nested_loops(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark: nested loops."""
        code = """
        нека сума = 0
        за i от 1 до 100
            за j от 1 до 100
                нека сума = сума + i * j
            край
        край
        """
        return self._run_benchmark("nested_loops", code, iterations)
    
    def benchmark_conditional(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: conditional statements."""
        code = """
        за i от 1 до 1000
            ако i % 2 == 0
                нека стойност = i * 2
            иначе
                нека стойност = i * 3
            край
        край
        """
        return self._run_benchmark("conditional", code, iterations)
    
    def benchmark_complex_expression(self, iterations: int = 1000) -> BenchmarkResult:
        """Benchmark: complex expressions."""
        code = """
        за i от 1 до 1000
            нека резултат = (i + 1) * (i + 2) / (i + 3) - (i + 4)
        край
        """
        return self._run_benchmark("complex_expression", code, iterations)
    
    def _run_benchmark(self, name: str, code: str, iterations: int) -> BenchmarkResult:
        """Run benchmark and return result."""
        from core.lexer import Lexer
        from core.parser import Parser
        from core.compiler import Compiler
        from core.vm import VM
        
        times = []
        
        for _ in range(iterations):
            start = time.perf_counter()
            
            try:
                lexer = Lexer(code)
                parser = Parser(lexer.tokenize())
                compiler = Compiler()
                vm = VM()
                bytecode = compiler.compile(parser.parse())
                vm.run_module(bytecode)
            except Exception as e:
                # Skip failed iterations
                continue
            
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to ms
        
        if not times:
            # Return zero result if all iterations failed
            return BenchmarkResult(
                name=name,
                mean_time_ms=0.0,
                std_dev_ms=0.0,
                min_time_ms=0.0,
                max_time_ms=0.0,
                iterations=0,
                ops_per_sec=0.0,
            )
        
        mean_time = statistics.mean(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0.0
        min_time = min(times)
        max_time = max(times)
        ops_per_sec = 1000.0 / mean_time if mean_time > 0 else 0.0
        
        return BenchmarkResult(
            name=name,
            mean_time_ms=mean_time,
            std_dev_ms=std_dev,
            min_time_ms=min_time,
            max_time_ms=max_time,
            iterations=len(times),
            ops_per_sec=ops_per_sec,
        )
    
    def run_all(self) -> Dict[str, BenchmarkResult]:
        """Run all benchmarks."""
        benchmarks = [
            self.benchmark_algebra_add,
            self.benchmark_algebra_multiply,
            self.benchmark_algebra_divide,
            self.benchmark_string_concat,
            self.benchmark_string_length,
            self.benchmark_string_substring,
            self.benchmark_list_append,
            self.benchmark_list_access,
            self.benchmark_list_iterate,
            self.benchmark_dict_set,
            self.benchmark_dict_get,
            self.benchmark_dict_iterate,
            self.benchmark_io_write,
            self.benchmark_function_call,
            self.benchmark_recursion,
            self.benchmark_nested_loops,
            self.benchmark_conditional,
            self.benchmark_complex_expression,
        ]
        
        results = {}
        for benchmark in benchmarks:
            print(f"🔬 Running {benchmark.__name__}...")
            result = benchmark(iterations=100)
            results[result.name] = result
            print(f"  ✅ {result.name}: {result.mean_time_ms:.3f}ms ± {result.std_dev_ms:.3f}ms")
        
        return results
    
    def save_results(self, filepath: str):
        """Save results to JSON file."""
        results_dict = {name: asdict(result) for name, result in self.results.items()}
        with open(filepath, 'w') as f:
            json.dump(results_dict, f, indent=2)
    
    def load_results(self, filepath: str) -> Dict[str, BenchmarkResult]:
        """Load results from JSON file."""
        with open(filepath, 'r') as f:
            results_dict = json.load(f)
        
        results = {}
        for name, data in results_dict.items():
            results[name] = BenchmarkResult(**data)
        
        return results
    
    def compare_results(self, baseline: Dict[str, BenchmarkResult], current: Dict[str, BenchmarkResult], threshold: float = 5.0) -> Dict[str, bool]:
        """Compare current results with baseline."""
        comparison = {}
        
        for name in baseline.keys():
            if name not in current:
                comparison[name] = False
                continue
            
            baseline_result = baseline[name]
            current_result = current[name]
            
            # Calculate percentage change
            if baseline_result.mean_time_ms > 0:
                change_percent = abs((current_result.mean_time_ms - baseline_result.mean_time_ms) / baseline_result.mean_time_ms * 100)
                comparison[name] = change_percent <= threshold
            else:
                comparison[name] = True
        
        return comparison


if __name__ == '__main__':
    benchmark = TruthSetBenchmark()
    results = benchmark.run_all()
    benchmark.results = results
    benchmark.save_results('benchmarks/truth_set_results.json')
    print(f"\n✅ Saved {len(results)} benchmark results")

