#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЖАР Benchmarking Tool - Reproducible Performance Tests
======================================================

Професионални benchmark тестове за ЖАР с фиксирани параметри,
затопляне, seed контрол и BLAS информация.

Използване:
    python tools/bench.py --test matmul --size 1000 --runs 5
    python tools/bench.py --test all --verbose
    
Environment Variables:
    ZHAR_LOG_LEVEL=DEBUG     # За подробно логиране
    ZHAR_NATIVE=true         # Принуждаване на native backend
    OMP_NUM_THREADS=4        # OpenMP нишки
    GOMAXPROCS=4             # Go максимални процеси
"""

import os
import time
import json
import argparse
import platform
from typing import Dict, List, Any, Optional, TYPE_CHECKING
from dataclasses import dataclass, asdict
import logging

# Условни imports за optional dependencies
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    np = None
    print("Warning: NumPy не е инсталиран - някои тестове ще бъдат пропуснати")

if TYPE_CHECKING:
    import numpy as np

# Setup logging
logging.basicConfig(level=getattr(logging, os.getenv("ZHAR_LOG_LEVEL", "INFO")))
logger = logging.getLogger("zhar.bench")

@dataclass
class BenchmarkResult:
    """Структура за резултат от benchmark"""
    test_name: str
    backend: str
    size: int
    mean_time_ms: float
    std_dev_ms: float
    min_time_ms: float
    max_time_ms: float
    runs: int
    throughput_ops_sec: Optional[float] = None
    memory_mb: Optional[float] = None


class EnvironmentInfo:
    """Информация за средата за възпроизводимост"""
    
    @staticmethod
    def get_system_info() -> Dict[str, Any]:
        """Събира системна информация"""
        return {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
            "machine": platform.machine(),
            "architecture": platform.architecture(),
        }
    
    @staticmethod  
    def get_env_vars() -> Dict[str, str]:
        """Събира релевантни environment variables"""
        relevant_vars = [
            "ZHAR_LOG_LEVEL", "ZHAR_NATIVE", "OMP_NUM_THREADS", 
            "GOMAXPROCS", "PYTHONPATH", "PATH"
        ]
        return {var: os.getenv(var, "не е зададен") for var in relevant_vars}
    
    @staticmethod
    def get_blas_info() -> Dict[str, Any]:
        """Информация за BLAS конфигурацията"""
        blas_info = {"available": False, "library": "unknown", "threads": "unknown"}
        
        if not HAS_NUMPY:
            return blas_info
            
        try:
            # Опит да получим BLAS информация от NumPy
            if HAS_NUMPY and np is not None:
                blas_info["available"] = True
            
            # Опция 1: numpy.show_config() (по-старо API)
            if np is not None and hasattr(np, "show_config"):
                config = np.show_config()
                blas_info["details"] = str(config)
            
            # Опция 2: __config__ (по-ново API)  
            if np is not None and hasattr(np, "__config__"):
                config = np.__config__.show()
                blas_info["config"] = config
                
        except (AttributeError, ImportError, RuntimeError) as e:
            blas_info["error"] = str(e)
            
        return blas_info


class ZharBenchmark:
    """Основен benchmark клас"""
    
    # Фиксирани размери за reproducibility
    STANDARD_SIZES = [100, 500, 1000, 2000]
    WARMUP_RUNS = 3
    DEFAULT_RUNS = 5
    DEFAULT_SEED = 42
    
    def __init__(self, seed: int = DEFAULT_SEED):
        self.seed = seed
        self.env_info = EnvironmentInfo()
        self._last_result: Optional[BenchmarkResult] = None
        
        # Set random seed за reproducibility
        if HAS_NUMPY and np is not None:
            np.random.seed(seed)
            
        # Проверка за ЖАР kernels
        try:
            from core.rt.kernels import KERNELS_INSTANCE
            self.kernels = KERNELS_INSTANCE
            self.has_kernels = True
            logger.info("ЖАР kernels заредени: %s", self.kernels.backend)
        except ImportError:
            self.has_kernels = False
            logger.warning("ЖАР kernels не са налични")
    
    def _warmup(self, func, *args, **kwargs) -> None:
        """Затопляне преди benchmark"""
        logger.debug("Затопляне с %d runs...", self.WARMUP_RUNS)
        for _ in range(self.WARMUP_RUNS):
            func(*args, **kwargs)
    
    def _time_function(self, func, *args, runs: int = DEFAULT_RUNS, **kwargs) -> List[float]:
        """Измерва времето на функция с множество runs"""
        times = []
        
        # Затопляне
        self._warmup(func, *args, **kwargs)
        
        # Реални измервания
        for i in range(runs):
            start = time.perf_counter()
            result = func(*args, **kwargs)
            end = time.perf_counter()
            
            elapsed_ms = (end - start) * 1000
            times.append(elapsed_ms)
            
            if i == 0:
                # Запазваме резултата за верификация
                self._last_result = result
                
        return times
    
    def benchmark_matmul(self, size: int, runs: int = DEFAULT_RUNS) -> BenchmarkResult:
        """Benchmark на матрично умножение"""
        if not self.has_kernels or not HAS_NUMPY or np is None:
            raise RuntimeError("Matmul benchmark изисква ЖАР kernels и NumPy")
        
        # Генериране на тестови данни
        np.random.seed(self.seed)
        A = np.random.randn(size, size).astype(np.float32)
        B = np.random.randn(size, size).astype(np.float32)
        
        logger.info("Benchmark matmul %dx%d, %d runs", size, size, runs)
        
        times = self._time_function(self.kernels.matmul, A, B, runs=runs)
        
        # Статистики
        mean_time = float(np.mean(times))
        std_time = float(np.std(times))
        min_time = float(np.min(times))
        max_time = float(np.max(times))
        
        # Throughput (FLOPS)
        flops = 2.0 * size**3  # Матрично умножение complexity
        throughput = flops / (mean_time / 1000)  # ops/sec
        
        return BenchmarkResult(
            test_name="matmul",
            backend=self.kernels.backend or "unknown",
            size=size,
            mean_time_ms=mean_time,
            std_dev_ms=std_time,
            min_time_ms=min_time,
            max_time_ms=max_time,
            runs=runs,
            throughput_ops_sec=throughput
        )
    
    def benchmark_relu(self, size: int, runs: int = DEFAULT_RUNS) -> BenchmarkResult:
        """Benchmark на ReLU активация"""
        if not self.has_kernels or not HAS_NUMPY or np is None:
            raise RuntimeError("ReLU benchmark изисква ЖАР kernels и NumPy")
        
        # Генериране на тестови данни
        np.random.seed(self.seed)
        X = np.random.randn(size, size).astype(np.float32)
        
        logger.info("Benchmark ReLU %dx%d, %d runs", size, size, runs)
        
        times = self._time_function(self.kernels.relu, X, runs=runs)
        
        # Статистики
        mean_time = float(np.mean(times))
        std_time = float(np.std(times))
        min_time = float(np.min(times))
        max_time = float(np.max(times))
        
        # Throughput (elements/sec)
        elements = size**2
        throughput = elements / (mean_time / 1000)
        
        return BenchmarkResult(
            test_name="relu",
            backend=self.kernels.backend or "unknown",
            size=size,
            mean_time_ms=mean_time,
            std_dev_ms=std_time,
            min_time_ms=min_time,
            max_time_ms=max_time,
            runs=runs,
            throughput_ops_sec=throughput
        )
    
    def run_all_benchmarks(self, sizes: Optional[List[int]] = None, runs: int = DEFAULT_RUNS) -> List[BenchmarkResult]:
        """Стартира всички benchmark тестове"""
        if sizes is None:
            sizes = self.STANDARD_SIZES
            
        results = []
        
        for size in sizes:
            try:
                # MatMul benchmark
                if self.has_kernels:
                    result = self.benchmark_matmul(size, runs)
                    results.append(result)
                    
                    # ReLU benchmark  
                    result = self.benchmark_relu(size, runs)
                    results.append(result)
                    
            except (RuntimeError, ImportError, ValueError) as e:
                logger.error("Грешка при benchmark размер %d: %s", size, e)
                continue
                
        return results
    
    def generate_report(self, results: List[BenchmarkResult], output_file: Optional[str] = None) -> Dict[str, Any]:
        """Генерира детайлен доклад"""
        report = {
            "metadata": {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "seed": self.seed,
                "system_info": self.env_info.get_system_info(),
                "environment": self.env_info.get_env_vars(), 
                "blas_info": self.env_info.get_blas_info(),
            },
            "results": [asdict(result) for result in results]
        }
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            logger.info("Доклад записан в %s", output_file)
            
        return report


def main():
    """Главна функция"""
    parser = argparse.ArgumentParser(
        description="ЖАР Reproducible Benchmark Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument("--test", choices=["matmul", "relu", "all"], 
                       default="all", help="Тип на теста")
    parser.add_argument("--size", type=int, nargs="+", 
                       help="Размери за тестване (по подразбиране: стандартни)")
    parser.add_argument("--runs", type=int, default=5,
                       help="Брой runs за всеки тест")
    parser.add_argument("--seed", type=int, default=42,
                       help="Random seed за reproducibility")
    parser.add_argument("--output", "-o", 
                       help="Файл за запис на резултатите (JSON)")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Подробен изход")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Създаване на benchmark instance
    benchmark = ZharBenchmark(seed=args.seed)
    
    # Изпълнение на тестове
    results = []
    sizes = args.size if args.size else benchmark.STANDARD_SIZES
    
    if args.test == "all":
        results = benchmark.run_all_benchmarks(sizes, args.runs)
    elif args.test == "matmul":
        for size in sizes:
            result = benchmark.benchmark_matmul(size, args.runs)
            results.append(result)
    elif args.test == "relu":
        for size in sizes:
            result = benchmark.benchmark_relu(size, args.runs) 
            results.append(result)
    
    # Генериране на доклад
    benchmark.generate_report(results, args.output)
    
    # Кратък изход в конзолата
    print("\n🚀 ЖАР Benchmark Резултати:")
    print("="*50)
    for result in results:
        print(f"{result.test_name:>8} {result.size:>6}x{result.size:<6} "
              f"{result.mean_time_ms:>8.2f}ms ±{result.std_dev_ms:>6.2f} "
              f"[{result.backend}]")
        if result.throughput_ops_sec:
            if result.throughput_ops_sec > 1e9:
                print(f"         Throughput: {result.throughput_ops_sec/1e9:.2f} GFLOPS")
            elif result.throughput_ops_sec > 1e6:
                print(f"         Throughput: {result.throughput_ops_sec/1e6:.2f} MFLOPS")
            else:
                print(f"         Throughput: {result.throughput_ops_sec:.0f} ops/sec")
    
    if args.output:
        print(f"\n📄 Пълен доклад записан в: {args.output}")


if __name__ == "__main__":
    main()