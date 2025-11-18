"""
Тестове за производителност на оптимизациите.
"""

import unittest
from core.optimized_runtime import run_optimized, get_optimized_runtime
from core.benchmark import Benchmark, benchmark_compilation
from core.performance_optimizations import compile_with_cache


class TestPerformance(unittest.TestCase):
    """Тестове за производителност."""
    
    def test_optimized_runtime(self):
        """Тест на оптимизирания runtime."""
        source = 'печат "Здравей"'
        result, stats = run_optimized(source)
        
        self.assertIsNotNone(result)
        self.assertIn("compile", stats)
    
    def test_cache_effectiveness(self):
        """Тест на ефективността на кеша."""
        source = 'нека x = 10; печат x'
        
        # Първо изпълнение (cache miss)
        code1, stats1 = compile_with_cache(source, use_cache=True)
        
        # Второ изпълнение (cache hit)
        code2, stats2 = compile_with_cache(source, use_cache=True)
        
        self.assertTrue(stats2.get("compile_cache_hit", False))
    
    def test_benchmark(self):
        """Тест на benchmark инструмента."""
        bench = Benchmark()
        
        def test_func():
            return sum(range(100))
        
        result = bench.run(test_func, "test", iterations=10)
        
        self.assertEqual(result.iterations, 10)
        self.assertGreater(result.operations_per_second, 0)
    
    def test_runtime_stats(self):
        """Тест на статистиките на runtime."""
        runtime = get_optimized_runtime()
        
        # Изпълняваме няколко пъти
        for _ in range(5):
            runtime.compile_and_run('печат "test"')
        
        stats = runtime.get_stats()
        
        self.assertGreater(stats["compilations"], 0)
        self.assertGreater(stats["executions"], 0)


if __name__ == "__main__":
    unittest.main()

