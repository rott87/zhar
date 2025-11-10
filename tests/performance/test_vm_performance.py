"""
Performance regression tests for VM execution.

Tests critical paths:
- VM step/s throughput
- Parser throughput
- FFI latency
"""
import pytest
import time
from core.vm import VM
from core.lexer import Lexer
from core.parser import Parser


@pytest.mark.performance
class TestVMPerformance:
    """VM performance regression tests."""
    
    def test_vm_step_throughput(self, benchmark):
        """Benchmark VM step/s throughput."""
        vm = VM()
        bytecode = [1, 2, 3, 4, 5] * 1000  # 5000 instructions
        
        def run_vm():
            vm.reset()
            for op in bytecode:
                vm.step(op)
        
        result = benchmark(run_vm)
        
        # Baseline: > 1000 steps/s
        assert result.stats.mean < 1.0, f"VM too slow: {result.stats.mean:.3f}s for {len(bytecode)} steps"
    
    def test_parser_throughput(self, benchmark):
        """Benchmark parser throughput."""
        code = """
        нека x = 10
        нека y = 20
        нека сума = x + y
        печат "Сумата е:", сума
        """ * 100
        
        def parse_code():
            lexer = Lexer(code)
            parser = Parser(lexer)
            return parser.parse()
        
        result = benchmark(parse_code)
        
        # Baseline: > 1000 tokens/s
        tokens = len(code.split())
        throughput = tokens / result.stats.mean
        assert throughput > 1000, f"Parser too slow: {throughput:.1f} tokens/s"
    
    def test_ffi_latency(self, benchmark):
        """Benchmark FFI call latency."""
        try:
            from core.bridges.python_bridge import PythonBridge
            bridge = PythonBridge()
            
            def call_ffi():
                bridge.call("math.sqrt", [16])
            
            result = benchmark(call_ffi)
            
            # Baseline: < 1ms per call
            assert result.stats.mean < 0.001, f"FFI too slow: {result.stats.mean*1000:.2f}ms"
        except ImportError:
            pytest.skip("FFI bridge not available")


@pytest.mark.performance
class TestCriticalPaths:
    """Critical paths performance tests."""
    
    def test_vm_hot_path(self, benchmark):
        """Benchmark VM hot path (most common operations)."""
        vm = VM()
        # Common operations: LOAD_CONST, BINARY_ADD, STORE_FAST
        bytecode = [1, 2, 3] * 1000  # Simulate hot path
        
        def run_hot_path():
            vm.reset()
            for op in bytecode:
                vm.step(op)
        
        result = benchmark(run_hot_path)
        
        # Critical path: < 0.5ms per operation
        avg_time = result.stats.mean / len(bytecode)
        assert avg_time < 0.0005, f"Hot path too slow: {avg_time*1000:.3f}ms per op"
    
    def test_parser_hot_path(self, benchmark):
        """Benchmark parser hot path (common constructs)."""
        code = "нека x = 10\n" * 1000
        
        def parse_hot_path():
            lexer = Lexer(code)
            parser = Parser(lexer)
            return parser.parse()
        
        result = benchmark(parse_hot_path)
        
        # Critical path: < 1ms per statement
        statements = code.count('\n')
        avg_time = result.stats.mean / statements
        assert avg_time < 0.001, f"Parser hot path too slow: {avg_time*1000:.2f}ms per statement"
    
    def test_ffi_hot_path(self, benchmark):
        """Benchmark FFI hot path (frequent calls)."""
        try:
            from core.bridges.python_bridge import PythonBridge
            bridge = PythonBridge()
            
            def call_ffi_hot_path():
                for _ in range(100):
                    bridge.call("math.sqrt", [16])
            
            result = benchmark(call_ffi_hot_path)
            
            # Critical path: < 0.01ms per call
            avg_time = result.stats.mean / 100
            assert avg_time < 0.00001, f"FFI hot path too slow: {avg_time*1000:.3f}ms per call"
        except ImportError:
            pytest.skip("FFI bridge not available")


@pytest.mark.performance
class TestPerformanceRegression:
    """Performance regression detection."""
    
    def test_vm_regression(self, benchmark):
        """Detect VM performance regressions."""
        vm = VM()
        bytecode = [1, 2, 3, 4, 5] * 1000
        
        def run_vm():
            vm.reset()
            for op in bytecode:
                vm.step(op)
        
        result = benchmark(run_vm)
        
        # Regression threshold: 20% slower than baseline
        baseline = 0.5  # seconds for 5000 steps
        regression_threshold = baseline * 1.2
        
        assert result.stats.mean < regression_threshold, \
            f"VM regression detected: {result.stats.mean:.3f}s > {regression_threshold:.3f}s"
    
    def test_parser_regression(self, benchmark):
        """Detect parser performance regressions."""
        code = "нека x = 10\n" * 1000
        
        def parse_code():
            lexer = Lexer(code)
            parser = Parser(lexer)
            return parser.parse()
        
        result = benchmark(parse_code)
        
        # Regression threshold: 20% slower than baseline
        baseline = 0.1  # seconds for 1000 statements
        regression_threshold = baseline * 1.2
        
        assert result.stats.mean < regression_threshold, \
            f"Parser regression detected: {result.stats.mean:.3f}s > {regression_threshold:.3f}s"
    
    def test_ffi_regression(self, benchmark):
        """Detect FFI performance regressions."""
        try:
            from core.bridges.python_bridge import PythonBridge
            bridge = PythonBridge()
            
            def call_ffi():
                bridge.call("math.sqrt", [16])
            
            result = benchmark(call_ffi)
            
            # Regression threshold: 20% slower than baseline
            baseline = 0.001  # seconds per call
            regression_threshold = baseline * 1.2
            
            assert result.stats.mean < regression_threshold, \
                f"FFI regression detected: {result.stats.mean*1000:.3f}ms > {regression_threshold*1000:.3f}ms"
        except ImportError:
            pytest.skip("FFI bridge not available")

