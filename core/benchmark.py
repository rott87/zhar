"""
Benchmark инструменти за ЖАР 0.1 MVP
====================================

Инструменти за тестване на производителността на оптимизациите.
"""

from __future__ import annotations

from typing import Dict, List, Any, Callable, Optional
import time
import statistics
from dataclasses import dataclass, field


@dataclass
class BenchmarkResult:
    """Резултат от benchmark."""
    
    name: str
    iterations: int
    total_time: float
    average_time: float
    min_time: float
    max_time: float
    median_time: float
    std_dev: float
    operations_per_second: float
    memory_usage: Optional[float] = None
    
    def __repr__(self) -> str:
        return (f"BenchmarkResult(name='{self.name}', "
                f"iterations={self.iterations}, "
                f"avg_time={self.average_time:.6f}s, "
                f"ops/sec={self.operations_per_second:.2f})")


class Benchmark:
    """Benchmark инструмент за тестване на производителност."""
    
    def __init__(self):
        """Инициализира benchmark."""
        self.results: List[BenchmarkResult] = []
    
    def run(self, 
            func: Callable[[], Any],
            name: str,
            iterations: int = 100,
            warmup: int = 10) -> BenchmarkResult:
        """Изпълнява benchmark.
        
        Args:
            func: Функция за тестване
            name: Име на benchmark-а
            iterations: Брой итерации
            warmup: Брой warmup итерации
            
        Returns:
            BenchmarkResult
        """
        # Warmup
        for _ in range(warmup):
            func()
        
        # Измерване
        times = []
        for _ in range(iterations):
            start = time.perf_counter()
            func()
            end = time.perf_counter()
            times.append(end - start)
        
        # Статистики
        total_time = sum(times)
        average_time = total_time / iterations
        min_time = min(times)
        max_time = max(times)
        median_time = statistics.median(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0.0
        operations_per_second = 1.0 / average_time if average_time > 0 else 0.0
        
        result = BenchmarkResult(
            name=name,
            iterations=iterations,
            total_time=total_time,
            average_time=average_time,
            min_time=min_time,
            max_time=max_time,
            median_time=median_time,
            std_dev=std_dev,
            operations_per_second=operations_per_second
        )
        
        self.results.append(result)
        return result
    
    def compare(self, results: List[BenchmarkResult]) -> Dict[str, Any]:
        """Сравнява резултати от benchmark-и.
        
        Args:
            results: Списък от резултати
            
        Returns:
            Сравнителни статистики
        """
        if len(results) < 2:
            return {}
        
        baseline = results[0]
        comparisons = {}
        
        for result in results[1:]:
            speedup = baseline.average_time / result.average_time if result.average_time > 0 else 0.0
            comparisons[result.name] = {
                "speedup": speedup,
                "improvement": (1.0 - result.average_time / baseline.average_time) * 100 if baseline.average_time > 0 else 0.0,
                "baseline_time": baseline.average_time,
                "optimized_time": result.average_time
            }
        
        return comparisons
    
    def get_report(self) -> str:
        """Генерира отчет за всички benchmark-и.
        
        Returns:
            Отчет като низ
        """
        lines = ["=" * 80]
        lines.append("BENCHMARK REPORT")
        lines.append("=" * 80)
        lines.append("")
        
        for result in self.results:
            lines.append(f"Benchmark: {result.name}")
            lines.append(f"  Iterations: {result.iterations}")
            lines.append(f"  Total time: {result.total_time:.6f}s")
            lines.append(f"  Average time: {result.average_time:.6f}s")
            lines.append(f"  Min time: {result.min_time:.6f}s")
            lines.append(f"  Max time: {result.max_time:.6f}s")
            lines.append(f"  Median time: {result.median_time:.6f}s")
            lines.append(f"  Std dev: {result.std_dev:.6f}s")
            lines.append(f"  Operations/sec: {result.operations_per_second:.2f}")
            if result.memory_usage:
                lines.append(f"  Memory usage: {result.memory_usage:.2f} MB")
            lines.append("")
        
        # Сравнения
        if len(self.results) >= 2:
            lines.append("=" * 80)
            lines.append("COMPARISONS")
            lines.append("=" * 80)
            lines.append("")
            
            comparisons = self.compare(self.results)
            baseline = self.results[0]
            
            for name, comp in comparisons.items():
                lines.append(f"{name} vs {baseline.name}:")
                lines.append(f"  Speedup: {comp['speedup']:.2f}x")
                lines.append(f"  Improvement: {comp['improvement']:.2f}%")
                lines.append("")
        
        lines.append("=" * 80)
        return "\n".join(lines)
    
    def clear(self) -> None:
        """Изчиства резултатите."""
        self.results.clear()


def benchmark_compilation(source: str, iterations: int = 100) -> BenchmarkResult:
    """Benchmark на компилация.
    
    Args:
        source: Изходният код
        iterations: Брой итерации
        
    Returns:
        BenchmarkResult
    """
    from .compiler import compile_source_to_vm
    from .performance_optimizations import compile_with_cache
    
    bench = Benchmark()
    
    # Стандартна компилация
    def standard_compile():
        compile_source_to_vm(source, strict_types=True, optimize=True)
    
    # Оптимизирана компилация (с кеш)
    def optimized_compile():
        compile_with_cache(source, use_cache=True)
    
    # Benchmark-и
    result1 = bench.run(standard_compile, "Standard Compilation", iterations=iterations)
    result2 = bench.run(optimized_compile, "Optimized Compilation (with cache)", iterations=iterations)
    
    return bench


def benchmark_execution(code, iterations: int = 1000) -> BenchmarkResult:
    """Benchmark на изпълнение.
    
    Args:
        code: Компилиран код
        iterations: Брой итерации
        
    Returns:
        BenchmarkResult
    """
    from .vm import VM
    from .vm_profiled import ProfiledVM
    
    bench = Benchmark()
    
    # Стандартен VM
    vm1 = VM()
    def standard_run():
        vm1.run(code, {})
    
    # Профилиран VM
    vm2 = ProfiledVM()
    vm2.enable_profiling()
    def profiled_run():
        vm2.run(code, {})
    
    # Benchmark-и
    result1 = bench.run(standard_run, "Standard VM", iterations=iterations)
    result2 = bench.run(profiled_run, "Profiled VM", iterations=iterations)
    
    return bench

