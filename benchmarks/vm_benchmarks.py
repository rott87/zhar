"""
ASV benchmarks for VM performance.

Critical paths:
- VM step/s throughput
- Parser throughput
- FFI latency
"""
import time
from core.vm import VM
from core.lexer import Lexer
from core.parser import Parser


class VMBenchmarks:
    """VM performance benchmarks."""
    
    def setup(self):
        """Setup benchmark environment."""
        self.vm = VM()
        self.bytecode = [1, 2, 3, 4, 5] * 1000  # 5000 instructions
    
    def time_vm_step_throughput(self):
        """Benchmark VM step/s throughput."""
        self.vm.reset()
        for op in self.bytecode:
            self.vm.step(op)
    
    def peakmem_vm_step_throughput(self):
        """Measure peak memory during VM execution."""
        self.vm.reset()
        for op in self.bytecode:
            self.vm.step(op)


class ParserBenchmarks:
    """Parser performance benchmarks."""
    
    def setup(self):
        """Setup benchmark environment."""
        self.code = """
        нека x = 10
        нека y = 20
        нека сума = x + y
        печат "Сумата е:", сума
        """ * 100
    
    def time_parser_throughput(self):
        """Benchmark parser throughput."""
        lexer = Lexer(self.code)
        parser = Parser(lexer)
        parser.parse()
    
    def peakmem_parser_throughput(self):
        """Measure peak memory during parsing."""
        lexer = Lexer(self.code)
        parser = Parser(lexer)
        parser.parse()


class FFIBenchmarks:
    """FFI performance benchmarks."""
    
    def setup(self):
        """Setup benchmark environment."""
        try:
            from core.bridges.python_bridge import PythonBridge
            self.bridge = PythonBridge()
            self.available = True
        except ImportError:
            self.available = False
    
    def time_ffi_latency(self):
        """Benchmark FFI call latency."""
        if not self.available:
            return
        self.bridge.call("math.sqrt", [16])
    
    def time_ffi_throughput(self):
        """Benchmark FFI call throughput."""
        if not self.available:
            return
        for _ in range(100):
            self.bridge.call("math.sqrt", [16])


class CriticalPathsBenchmarks:
    """Critical paths performance benchmarks."""
    
    def setup(self):
        """Setup benchmark environment."""
        self.vm = VM()
        self.hot_path_bytecode = [1, 2, 3] * 1000
        self.hot_path_code = "нека x = 10\n" * 1000
    
    def time_vm_hot_path(self):
        """Benchmark VM hot path."""
        self.vm.reset()
        for op in self.hot_path_bytecode:
            self.vm.step(op)
    
    def time_parser_hot_path(self):
        """Benchmark parser hot path."""
        lexer = Lexer(self.hot_path_code)
        parser = Parser(lexer)
        parser.parse()

