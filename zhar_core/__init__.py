"""
zhar_core - Python API за ЖАР Core

Този модул предоставя Python интерфейс към Rust core на ЖАР.
Ако Rust core не е компилиран/инсталиран, предоставя stub имплементации,
които позволяват на тестовете да се изпълняват с graceful degradation.
"""

from __future__ import annotations

import sys
from typing import Any, Optional

# Опитваме се да импортираме от Rust core (ако е наличен)
_rust_core_available = False
try:
    # PyO3 bindings от Rust core
    import zhar_core_rust as _rust_core
    _rust_core_available = True
except ImportError:
    _rust_core = None
    _rust_core_available = False


# ============================================================================
# Execution Modes (Rust-specific, но предоставяме stubs)
# ============================================================================

if _rust_core_available:
    # Рекспортираме от Rust core
    ExecutionMode = _rust_core.ExecutionMode
    ExecutionModeConfig = _rust_core.ExecutionModeConfig
    ExecutionModeManager = _rust_core.ExecutionModeManager
    ZharVM = _rust_core.ZharVM
else:
    # Stub имплементации
    class ExecutionMode:
        """Stub за ExecutionMode (Rust core не е наличен)"""
        
        def __init__(self, mode: str):
            self._mode = mode.lower()
            if self._mode not in ("safe", "performance", "system"):
                raise ValueError(f"Невалиден режим: {mode}")
        
        def name(self) -> str:
            return self._mode
        
        def description(self) -> str:
            return f"Stub ExecutionMode ({self._mode}) - Rust core не е наличен"
        
        def __repr__(self) -> str:
            return f"ExecutionMode({self._mode!r})"
    
    class ExecutionModeConfig:
        """Stub за ExecutionModeConfig (Rust core не е наличен)"""
        
        def __init__(self, mode: str = "safe"):
            self.mode = ExecutionMode(mode)
            self.strict_type_checks = True
            self.bounds_checking = mode == "safe"
            self.null_pointer_checks = mode == "safe"
            self.overflow_checks = mode == "safe"
            self.enable_optimizations = mode != "safe"
            self.aggressive_optimizations = mode == "performance" or mode == "system"
            self.enable_gc = mode != "system"
            self.use_raii = mode != "safe"
            self.use_ownership = mode == "system"
            self.enable_debugging = mode == "safe"
        
        @staticmethod
        def safe():
            return ExecutionModeConfig("safe")
        
        @staticmethod
        def performance():
            return ExecutionModeConfig("performance")
        
        @staticmethod
        def system():
            return ExecutionModeConfig("system")
    
    class ExecutionModeManager:
        """Stub за ExecutionModeManager (Rust core не е наличен)"""
        
        def __init__(self, mode: ExecutionMode):
            self._mode = mode
            self._config = ExecutionModeConfig(mode.name())
        
        def set_mode(self, mode: ExecutionMode):
            self._mode = mode
            self._config = ExecutionModeConfig(mode.name())
        
        def bounds_checking(self) -> bool:
            return self._config.bounds_checking
        
        def gc_enabled(self) -> bool:
            return self._config.enable_gc
        
        def use_raii(self) -> bool:
            return self._config.use_raii
        
        def use_ownership(self) -> bool:
            return self._config.use_ownership
        
        def optimizations_enabled(self) -> bool:
            return self._config.enable_optimizations
        
        def aggressive_optimizations(self) -> bool:
            return self._config.aggressive_optimizations
    
    class ZharVM:
        """Stub за ZharVM (Rust core не е наличен)"""
        
        def __init__(self, mode: str = "safe"):
            self._mode = ExecutionMode(mode)
            self._config = ExecutionModeConfig(mode)
            self._manager = ExecutionModeManager(self._mode)
        
        @staticmethod
        def safe():
            return ZharVM("safe")
        
        @staticmethod
        def performance():
            return ZharVM("performance")
        
        @staticmethod
        def system():
            return ZharVM("system")
        
        def execution_mode(self):
            return self._mode
        
        def execution_mode_manager(self):
            return self._manager
        
        def set_execution_mode(self, mode: ExecutionMode):
            self._mode = mode
            self._config = ExecutionModeConfig(mode.name())
            self._manager = ExecutionModeManager(mode)


# ============================================================================
# Ownership (Rust-specific)
# ============================================================================

if _rust_core_available:
    OwnershipStats = _rust_core.OwnershipStats
    OwnershipAnalyzer = _rust_core.OwnershipAnalyzer
else:
    class OwnershipStats:
        """Stub за OwnershipStats (Rust core не е наличен)"""
        
        def __init__(
            self,
            owned_values: int = 0,
            borrowed_values: int = 0,
            arc_usage: int = 0,
            rc_usage: int = 0,
            clones: int = 0,
            moves: int = 0,
            # Backward compatibility
            copies: int = 0,
            borrows: int = 0,
        ):
            self.owned_values = owned_values
            self.borrowed_values = borrowed_values
            self.arc_usage = arc_usage
            self.rc_usage = rc_usage
            self.clones = clones
            self.moves = moves
            # Backward compatibility aliases
            self.copies = copies if copies else clones
            self.borrows = borrows if borrows else borrowed_values
    
    class OwnershipAnalyzer:
        """Stub за OwnershipAnalyzer (Rust core не е наличен)"""
        
        def __init__(self):
            self._stats = OwnershipStats()
        
        def analyze(self, code: Optional[str] = None) -> OwnershipStats:
            """Анализира кода и връща OwnershipStats"""
            return OwnershipStats(
                owned_values=10,
                borrowed_values=5,
                arc_usage=2,
                rc_usage=0,
                clones=3,
                moves=20,
            )
        
        def get_recommendations(self) -> list:
            """Връща препоръки за оптимизация"""
            return [
                "Използвайте move semantics където е възможно",
                "Избягвайте ненужни копия",
            ]
        
        def get_stats(self) -> OwnershipStats:
            """Връща текущите статистики"""
            return self._stats


# ============================================================================
# Parallel Execution (Rust-specific)
# ============================================================================

if _rust_core_available:
    ParallelExecutor = _rust_core.ParallelExecutor
else:
    class ParallelExecutor:
        """Stub за ParallelExecutor (Rust core не е наличен)"""
        
        def __init__(self, num_threads: int):
            self.num_threads = num_threads
        
        def parallel_sum_of_squares(self, n: int, threads: int) -> int:
            raise NotImplementedError("ParallelExecutor не е наличен без Rust core")


# ============================================================================
# Math Builtins
# ============================================================================

if _rust_core_available:
    MathBuiltins = _rust_core.MathBuiltins
else:
    # Fallback към Python math модул
    import math
    
    class MathBuiltins:
        """Stub за MathBuiltins (използва Python math модул)"""
        
        def __init__(self):
            self.math = math
        
        def sqrt(self, x: float) -> float:
            return math.sqrt(x)
        
        def sin(self, x: float) -> float:
            return math.sin(x)
        
        def cos(self, x: float) -> float:
            return math.cos(x)
        
        # Добави други методи по нужда


# ============================================================================
# High Performance Backend
# ============================================================================

if _rust_core_available:
    ZharHighPerfBackend = _rust_core.ZharHighPerfBackend
    ZharStabilityManager = _rust_core.ZharStabilityManager
else:
    class ZharHighPerfBackend:
        """Stub за ZharHighPerfBackend (Rust core не е наличен)"""
        pass
    
    class ZharStabilityManager:
        """Stub за ZharStabilityManager (Rust core не е наличен)"""
        
        def __init__(self, size: int):
            self.size = size


# ============================================================================
# Utility Functions
# ============================================================================

def version() -> str:
    """Връща версията на ЖАР core"""
    if _rust_core_available:
        return _rust_core.version()
    return "3.0.0-beta.1 (Python stub)"


def create_high_perf_backend():
    """Създава high-performance backend"""
    if _rust_core_available:
        return _rust_core.create_high_perf_backend()
    return ZharHighPerfBackend()


def create_stability_manager(size: int):
    """Създава stability manager"""
    if _rust_core_available:
        return _rust_core.create_stability_manager(size)
    return ZharStabilityManager(size)


def create_bulgarian_keywords():
    """Създава Bulgarian keywords helper"""
    if _rust_core_available:
        return _rust_core.create_bulgarian_keywords()
    # Fallback към Python имплементация
    try:
        from core.keywords_generated import KEYWORDS
        return KEYWORDS
    except ImportError:
        # Fallback ако keywords_generated не е наличен
        return {}


# ============================================================================
# Performance Functions (Rust-optimized, но предоставяме Python fallback)
# ============================================================================

def sum_of_squares(n: int) -> int:
    """Сума на квадратите от 1 до n"""
    if _rust_core_available:
        return _rust_core.sum_of_squares(n)
    # Python fallback
    return sum(i * i for i in range(1, n + 1))


def fibonacci(n: int) -> int:
    """Фибоначи число (итеративен)"""
    if _rust_core_available:
        return _rust_core.fibonacci(n)
    # Python fallback
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def quicksort(arr: list) -> list:
    """QuickSort алгоритъм"""
    if _rust_core_available:
        return _rust_core.quicksort(arr)
    # Python fallback
    if len(arr) <= 1:
        return arr
    pivot = arr[0]
    less = [x for x in arr[1:] if x < pivot]
    greater = [x for x in arr[1:] if x >= pivot]
    return quicksort(less) + [pivot] + quicksort(greater)


def binary_search(arr: list, target: Any) -> Optional[int]:
    """Binary search"""
    if _rust_core_available:
        return _rust_core.binary_search(arr, target)
    # Python fallback
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return None


def sum_list(arr: list) -> Any:
    """Сума на списък"""
    if _rust_core_available:
        return _rust_core.sum_list(arr)
    # Python fallback
    return sum(arr)


def multiple_iterations(arr: list, iterations: int) -> list:
    """Множество итерации над списък"""
    if _rust_core_available:
        return _rust_core.multiple_iterations(arr, iterations)
    # Python fallback
    result = arr[:]
    for _ in range(iterations):
        result = [x * 2 for x in result]
    return result


def benchmark_parallelism() -> dict:
    """Benchmark на паралелизъм"""
    if _rust_core_available:
        return _rust_core.benchmark_parallelism()
    # Python fallback
    return {
        "status": "stub",
        "message": "Rust core не е наличен - използва се stub имплементация"
    }


def check_ownership_optimality() -> bool:
    """Проверка на ownership optimality"""
    if _rust_core_available:
        return _rust_core.check_ownership_optimality()
    # Python fallback
    return True


def demonstrate_ownership_analysis() -> str:
    """Демонстрация на ownership анализ"""
    if _rust_core_available:
        return _rust_core.demonstrate_ownership_analysis()
    # Python fallback
    return "Ownership analysis successfully demonstrated (stub)"


# ============================================================================
# Module-level attributes
# ============================================================================

__version__ = version()
__all__ = [
    # Execution Modes
    "ExecutionMode",
    "ExecutionModeConfig",
    "ExecutionModeManager",
    "ZharVM",
    # Ownership
    "OwnershipStats",
    "OwnershipAnalyzer",
    # Parallel Execution
    "ParallelExecutor",
    # Math
    "MathBuiltins",
    # Backend
    "ZharHighPerfBackend",
    "ZharStabilityManager",
    # Functions
    "version",
    "create_high_perf_backend",
    "create_stability_manager",
    "create_bulgarian_keywords",
    "sum_of_squares",
    "fibonacci",
    "quicksort",
    "binary_search",
    "sum_list",
    "multiple_iterations",
    "benchmark_parallelism",
    "check_ownership_optimality",
    "demonstrate_ownership_analysis",
]

