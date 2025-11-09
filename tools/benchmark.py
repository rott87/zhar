#!/usr/bin/env python3
"""
ЖАР Benchmark System - Научна методология за performance измервания
Сравнение с BLAS библиотеки (NumPy/OpenBLAS/MKL/BLIS)

Авторизация: VI Team Security Group Response
Версия: 2.1.0
"""

import time
import platform
import os
import json
import subprocess
from pathlib import Path
from typing import Dict, List, TYPE_CHECKING
from dataclasses import dataclass, asdict
import sys

if TYPE_CHECKING:
    import numpy as np
    import psutil
else:
    try:
        import numpy as np
    except ImportError:
        np = None
    try:
        import psutil
    except ImportError:
        psutil = None

# Добавяме пътя към ЖАР core
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from core.native import ffi
    ZHAR_FFI_AVAILABLE = True
except ImportError:
    ZHAR_FFI_AVAILABLE = False
    print("⚠️ ЖАР FFI не е наличен, benchmark ще използва само NumPy")

@dataclass
class SystemInfo:
    """Информация за системата"""
    cpu_model: str
    cpu_cores: int
    cpu_threads: int
    ram_total_gb: float
    python_version: str
    numpy_version: str
    blas_info: Dict
    os_info: str

@dataclass 
class BenchmarkResult:
    """Резултат от benchmark"""
    operation: str
    matrix_size: str
    backend: str
    time_ms: float
    gflops: float
    memory_mb: float
    iterations: int
    
@dataclass
class BenchmarkReport:
    """Пълен benchmark отчет"""
    system_info: SystemInfo
    results: List[BenchmarkResult]
    methodology: str
    timestamp: str

class ZharBenchmark:
    """ЖАР Benchmark система с научна методология"""
    
    def __init__(self):
        self.system_info = self._get_system_info()
        self.results = []
        
    def _get_system_info(self) -> SystemInfo:
        """Събира системна информация"""
        cpu_info = self._get_cpu_info()
        
        # NumPy BLAS информация
        blas_info = {}
        try:
            import numpy as np
            if hasattr(np, '__config__') and hasattr(np.__config__, 'get_info'):
                blas_info = np.__config__.get_info('blas_info', {})
            if hasattr(np, 'show_config'):
                # За по-новите версии на NumPy
                import io
                from contextlib import redirect_stdout
                f = io.StringIO()
                with redirect_stdout(f):
                    np.show_config()
                blas_info['config_output'] = f.getvalue()
        except (ImportError, AttributeError, subprocess.CalledProcessError, OSError) as e:
            blas_info = {'error': str(e)}
            
        return SystemInfo(
            cpu_model=cpu_info,
            cpu_cores=psutil.cpu_count(logical=False) or 0,
            cpu_threads=psutil.cpu_count(logical=True) or 0,
            ram_total_gb=round(psutil.virtual_memory().total / (1024**3), 1),
            python_version=platform.python_version(),
            numpy_version=np.__version__,
            blas_info=blas_info,
            os_info=f"{platform.system()} {platform.release()}"
        )
    
    def _get_cpu_info(self) -> str:
        """Извлича CPU информация"""
        try:
            if platform.system() == "Linux":
                result = subprocess.run(
                    ["cat", "/proc/cpuinfo"], 
                    capture_output=True, text=True, check=False
                )
                for line in result.stdout.split('\n'):
                    if 'model name' in line:
                        return line.split(':')[1].strip()
            elif platform.system() == "Darwin":  # macOS
                result = subprocess.run(
                    ["sysctl", "-n", "machdep.cpu.brand_string"],
                    capture_output=True, text=True, check=False
                )
                return result.stdout.strip()
        except (ImportError, AttributeError, subprocess.CalledProcessError, OSError):
            pass
        return platform.processor() or "Unknown CPU"
    
    def _warmup(self, size: int = 1000, iterations: int = 3):
        """CPU warmup за стабилни измервания"""
        print("🔥 CPU warmup ({iterations} iterations, size {size}x{size})...")
        for _ in range(iterations):
            a = np.random.random((size, size)).astype(np.float32)
            b = np.random.random((size, size)).astype(np.float32)
            np.dot(a, b)
            
    def _measure_memory_usage(self):
        """Измерва memory usage"""
        process = psutil.Process(os.getpid())
        return process.memory_info().rss / (1024 * 1024)  # MB
    
    def benchmark_matmul(self, sizes: List[int], iterations: int = 5) -> List[BenchmarkResult]:
        """Benchmark matrix multiplication"""
        print("\n📊 Matrix Multiplication Benchmark")
        print("Sizes: {sizes}, Iterations per size: {iterations}")
        
        results = []
        
        for size in sizes:
            print("\n🔍 Testing {size}x{size} matrices...")
            
            # Подготовка на данни
            a = np.random.random((size, size)).astype(np.float32)
            b = np.random.random((size, size)).astype(np.float32)
            
            # NumPy/BLAS benchmark
            memory_before = self._measure_memory_usage()
            
            times = []
            for _ in range(iterations):
                start = time.perf_counter()
                _ = np.dot(a, b)
                end = time.perf_counter()
                times.append((end - start) * 1000)  # ms
                
            memory_after = self._measure_memory_usage()
            
            avg_time = sum(times) / len(times)
            # GFLOPS calculation: size^3 * 2 / (time_in_seconds * 1e9)
            gflops = (size ** 3 * 2) / (avg_time / 1000) / 1e9
            
            results.append(BenchmarkResult(
                operation="matmul",
                matrix_size=f"{size}x{size}",
                backend="NumPy/BLAS",
                time_ms=avg_time,
                gflops=gflops,
                memory_mb=memory_after - memory_before,
                iterations=iterations
            ))
            
            print("  📈 NumPy/BLAS: {avg_time:.2f}ms, {gflops:.2f} GFLOPS")
            
            # ЖАР FFI benchmark (ако е наличен)
            if ZHAR_FFI_AVAILABLE:
                try:
                    times_zhar = []
                    for _ in range(iterations):
                        start = time.perf_counter()
                        _ = ffi.matmul_f32(a, b)
                        end = time.perf_counter()
                        times_zhar.append((end - start) * 1000)
                        
                    avg_time_zhar = sum(times_zhar) / len(times_zhar)
                    gflops_zhar = (size ** 3 * 2) / (avg_time_zhar / 1000) / 1e9
                    
                    results.append(BenchmarkResult(
                        operation="matmul",
                        matrix_size=f"{size}x{size}",
                        backend="ЖАР FFI",
                        time_ms=avg_time_zhar,
                        gflops=gflops_zhar,
                        memory_mb=memory_after - memory_before,
                        iterations=iterations
                    ))
                    
                    print("  🔥 ЖАР FFI: {avg_time_zhar:.2f}ms, {gflops_zhar:.2f} GFLOPS")
                    
                    # Performance comparison
                    speedup = avg_time / avg_time_zhar
                    if speedup > 1:
                        print("  ⚡ ЖАР е {speedup:.2f}x по-бърз от NumPy")
                    else:
                        print("  📉 NumPy е {1/speedup:.2f}x по-бърз от ЖАР")
                        
                except (ImportError, AttributeError, subprocess.CalledProcessError, OSError) as e:
                    print(f"  ❌ ЖАР FFI грешка: {e}")
                    
        return results
    
    def benchmark_element_ops(self, sizes: List[int], iterations: int = 10) -> List[BenchmarkResult]:
        """Benchmark element-wise operations (ReLU, Softmax)"""
        print("\n📊 Element-wise Operations Benchmark")
        
        results = []
        
        for size in sizes:
            print("\n🔍 Testing {size}x{size} arrays...")
            
            data = np.random.random((size, size)).astype(np.float32)
            
            # ReLU benchmark
            print("  🧠 ReLU operation...")
            
            # NumPy ReLU
            times_numpy = []
            for _ in range(iterations):
                start = time.perf_counter()
                _ = np.maximum(data, 0)
                end = time.perf_counter()
                times_numpy.append((end - start) * 1000)
                
            avg_time_numpy = sum(times_numpy) / len(times_numpy)
            throughput_numpy = (size * size) / (avg_time_numpy / 1000) / 1e6  # Million elements/sec
            
            results.append(BenchmarkResult(
                operation="relu",
                matrix_size=f"{size}x{size}",
                backend="NumPy",
                time_ms=avg_time_numpy,
                gflops=throughput_numpy,  # Използваме gflops полето за throughput
                memory_mb=data.nbytes / (1024 * 1024),
                iterations=iterations
            ))
            
            print("    📈 NumPy: {avg_time_numpy:.2f}ms, {throughput_numpy:.1f}M elements/s")
            
            # ЖАР FFI ReLU
            if ZHAR_FFI_AVAILABLE:
                try:
                    times_zhar = []
                    for _ in range(iterations):
                        start = time.perf_counter()
                        ffi.relu_inplace_f32(data)  # In-place operation
                        end = time.perf_counter()
                        times_zhar.append((end - start) * 1000)
                        
                    avg_time_zhar = sum(times_zhar) / len(times_zhar)
                    throughput_zhar = (size * size) / (avg_time_zhar / 1000) / 1e6
                    
                    results.append(BenchmarkResult(
                        operation="relu",
                        matrix_size=f"{size}x{size}",
                        backend="ЖАР FFI",
                        time_ms=avg_time_zhar,
                        gflops=throughput_zhar,
                        memory_mb=data.nbytes / (1024 * 1024),
                        iterations=iterations
                    ))
                    
                    print("    🔥 ЖАР FFI: {avg_time_zhar:.2f}ms, {throughput_zhar:.1f}M elements/s")
                    
                except (ImportError, AttributeError, subprocess.CalledProcessError, OSError) as e:
                    print(f"    ❌ ЖАР FFI ReLU грешка: {e}")
                    
        return results
    
    def run_full_benchmark(self) -> BenchmarkReport:
        """Изпълнява пълен benchmark"""
        print("🚀 ЖАР Performance Benchmark Suite")
        print("=" * 50)
        
        self._print_system_info()
        self._warmup()
        
        # Matrix sizes за тестване
        small_sizes = [64, 128, 256]
        medium_sizes = [512, 1024]
        large_sizes = [2048] if self.system_info.ram_total_gb > 8 else []
        
        all_sizes = small_sizes + medium_sizes + large_sizes
        
        # Изпълняваме benchmarks
        matmul_results = self.benchmark_matmul(all_sizes, iterations=5)
        element_results = self.benchmark_element_ops(small_sizes + medium_sizes, iterations=10)
        
        all_results = matmul_results + element_results
        
        return BenchmarkReport(
            system_info=self.system_info,
            results=all_results,
            methodology=self.get_methodology(),
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )
    
    def _print_system_info(self):
        """Принтира системна информация"""
        print("\n💻 System Information:")
        print("  CPU: {self.system_info.cpu_model}")
        print("  Cores: {self.system_info.cpu_cores} physical, {self.system_info.cpu_threads} threads")
        print("  RAM: {self.system_info.ram_total_gb} GB")
        print("  OS: {self.system_info.os_info}")
        print("  Python: {self.system_info.python_version}")
        print("  NumPy: {self.system_info.numpy_version}")
        
        # BLAS информация
        if self.system_info.blas_info:
            if 'libraries' in self.system_info.blas_info:
                # BLAS libraries информация е налична
                print("  BLAS: Available")
            elif 'config_output' in self.system_info.blas_info:
                # Извличаме BLAS информация от config output
                config = self.system_info.blas_info['config_output']
                if 'openblas' in config.lower():
                    print("  BLAS: OpenBLAS")
                elif 'mkl' in config.lower():
                    print("  BLAS: Intel MKL")
                elif 'blis' in config.lower():
                    print("  BLAS: BLIS")
                else:
                    print("  BLAS: Detected (see detailed report)")
        
        print("  ЖАР FFI: {'✅ Available' if ZHAR_FFI_AVAILABLE else '❌ Not available'}")
        
    def get_methodology(self) -> str:
        """Връща описание на методологията"""
        return '''
ЖАР Benchmark Methodology v2.1.0

1. СИСТЕМА ПОДГОТОВКА:
   - CPU warmup с 3 iterations на 1000x1000 матрици
   - Memory usage monitoring преди/след операции
   - Process priority не се променя (default OS scheduling)

2. ИЗМЕРВАНЕ:
   - time.perf_counter() за високоточно време
   - Средна стойност от 5-10 iterations за статистическа валидност
   - GFLOPS: (операции * 2) / (време_в_секунди * 1e9)
   - Throughput: елементи / секунда

3. MATRIX MULTIPLICATION:
   - Single-precision float32 arrays
   - Стандартен np.dot() за NumPy/BLAS
   - ЖАР FFI matmul_f32() за native backend
   - Sizes: 64x64 до 2048x2048 (зависи от RAM)

4. ELEMENT-WISE OPERATIONS:
   - ReLU: np.maximum(x, 0) vs ЖАР relu_inplace_f32()
   - In-place операции където е възможно
   - Throughput в millions elements/second

5. MEMORY ANALYSIS:
   - Process RSS memory преди/след операции
   - Array sizes в MB за референция

6. COMPARISON FAIRNESS:
   - Същи data types (float32)
   - Същи array layouts (C-contiguous)
   - Еднакви conditions за всички backends

7. СТАТИСТИЧЕСКА ВАЛИДНОСТ:
   - Minimum 5 iterations за matmul
   - Minimum 10 iterations за element ops
   - Warmup за CPU frequency stability

ЗАБЕЛЕЖКА: NumPy може да използва оптимизирани BLAS библиотеки 
(OpenBLAS, Intel MKL, BLIS) които са високо оптимизирани за 
конкретни CPU архитектури. ЖАР FFI е general-purpose 
implementation и може да има performance разлика при големи матрици.
'''
    
    def save_report(self, report: BenchmarkReport, filepath: str):
        """Запазва отчета в JSON формат"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(asdict(report), f, indent=2, ensure_ascii=False)
        print("\n💾 Отчетът е запазен в {filepath}")
        
    def print_summary(self, report: BenchmarkReport):
        """Принтира кратко резюме"""
        print("\n📋 Benchmark Summary ({report.timestamp})")
        print("=" * 60)
        
        # Групираме резултатите по операция
        by_operation = {}
        for result in report.results:
            op = result.operation
            if op not in by_operation:
                by_operation[op] = []
            by_operation[op].append(result)
            
        for op, results in by_operation.items():
            print("\n🔍 {op.upper()} Results:")
            print("{'Size':<12} {'Backend':<12} {'Time (ms)':<12} {'GFLOPS/Throughput':<20}")
            print("-" * 60)
            
            for result in results:
                print("{result.matrix_size:<12} {result.backend:<12} {result.time_ms:<12.2f} {result.gflops:<20.2f}")
                
        # Performance summary
        print("\n🏆 Performance Insights:")
        
        # Търсим за сравнения между backends
        numpy_results = [r for r in report.results if 'NumPy' in r.backend]
        zhar_results = [r for r in report.results if 'ЖАР' in r.backend]
        
        if numpy_results and zhar_results:
            for numpy_r in numpy_results:
                for zhar_r in zhar_results:
                    if (numpy_r.operation == zhar_r.operation and 
                        numpy_r.matrix_size == zhar_r.matrix_size):
                        speedup = numpy_r.time_ms / zhar_r.time_ms
                        if speedup > 1.05:  # 5% threshold
                            print("  ⚡ ЖАР е {speedup:.2f}x по-бърз за {numpy_r.operation} {numpy_r.matrix_size}")
                        elif speedup < 0.95:
                            print("  📉 NumPy е {1/speedup:.2f}x по-бърз за {numpy_r.operation} {numpy_r.matrix_size}")
                        else:
                            print("  ⚖️  Подобна производителност за {numpy_r.operation} {numpy_r.matrix_size}")

def main():
    """Главна функция за стартиране на benchmark"""
    import argparse
    
    # Проверяваме дали имаме необходимите dependencies
    if np is None:
        print("❌ NumPy не е инсталиран. Инсталирайте с: pip install numpy")
        return 1
    
    if psutil is None:
        print("❌ psutil не е инсталиран. Инсталирайте с: pip install psutil")
        return 1
    
    parser = argparse.ArgumentParser(description="ЖАР Performance Benchmark Suite")
    parser.add_argument("--output", "-o", default="benchmark_report.json", help="Output file")
    parser.add_argument("--sizes", nargs="+", type=int, help="Custom matrix sizes")
    parser.add_argument("--quick", action="store_true", help="Quick benchmark (smaller sizes)")
    
    args = parser.parse_args()
    
    benchmark = ZharBenchmark()
    
    if args.quick:
        print("🏃 Quick benchmark mode")
        # Quick benchmark само с малки размери
        sizes = [64, 128, 256]
        results = benchmark.benchmark_matmul(sizes, iterations=3)
        report = BenchmarkReport(
            system_info=benchmark.system_info,
            results=results,
            methodology=benchmark.get_methodology(),
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )
    else:
        report = benchmark.run_full_benchmark()
    
    benchmark.print_summary(report)
    benchmark.save_report(report, args.output)
    
    print("\n🎯 За детайлен анализ на методологията:")
    print("   cat {args.output} | jq '.methodology'")
    
    return 0

if __name__ == "__main__":
    main()