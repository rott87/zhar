"""
JIT (Just-In-Time) Compiler за ЖАР 0.1 MVP
==========================================

JIT компилация за често използван код за по-висока производителност.
"""

from __future__ import annotations

from typing import Dict, Optional, Callable, Any, Tuple
from collections import defaultdict
import time
import hashlib

from .bytecode import Code, Instruction
from .vm import VM


class JITCompiler:
    """JIT компилатор за често използван код."""
    
    def __init__(self, threshold: int = 10):
        """Инициализира JIT компилатор.
        
        Args:
            threshold: Брой изпълнения преди JIT компилация
        """
        self.threshold = threshold
        self.call_counts: Dict[str, int] = defaultdict(int)
        self.jit_cache: Dict[str, Any] = {}
        self.compiled_functions: Dict[str, Callable] = {}
        self.stats = {
            "jit_compilations": 0,
            "jit_cache_hits": 0,
            "jit_cache_misses": 0,
            "total_calls": 0
        }
    
    def should_compile(self, code: Code) -> bool:
        """Проверява дали кодът трябва да се JIT компилира.
        
        Args:
            code: Код за проверка
            
        Returns:
            True ако трябва да се компилира
        """
        code_hash = self._hash_code(code)
        self.call_counts[code_hash] += 1
        self.stats["total_calls"] += 1
        
        return self.call_counts[code_hash] >= self.threshold
    
    def compile(self, code: Code, vm: VM) -> Optional[Callable]:
        """JIT компилира код.
        
        Args:
            code: Код за компилация
            vm: VM инстанс
            
        Returns:
            Компилирана функция или None
        """
        code_hash = self._hash_code(code)
        
        # Проверяваме кеша
        if code_hash in self.compiled_functions:
            self.stats["jit_cache_hits"] += 1
            return self.compiled_functions[code_hash]
        
        self.stats["jit_cache_misses"] += 1
        
        # JIT компилация - създаваме оптимизирана функция
        try:
            compiled_func = self._create_optimized_function(code, vm)
            self.compiled_functions[code_hash] = compiled_func
            self.stats["jit_compilations"] += 1
            return compiled_func
        except Exception:
            # Ако JIT компилацията не успее, връщаме None
            return None
    
    def _create_optimized_function(self, code: Code, vm: VM) -> Callable:
        """Създава оптимизирана функция от код.
        
        Args:
            code: Код за компилация
            vm: VM инстанс
            
        Returns:
            Оптимизирана функция
        """
        # За сега създаваме wrapper функция
        # В бъдеще може да се генерира native код
        
        def optimized_func(*args, **kwargs):
            """Оптимизирана функция."""
            # Използваме оптимизиран VM за изпълнение
            from .vm_optimized import OptimizedVM
            opt_vm = OptimizedVM()
            return opt_vm.run(code, {})
        
        return optimized_func
    
    def _hash_code(self, code: Code) -> str:
        """Хешира код за идентификация.
        
        Args:
            code: Код за хеширане
            
        Returns:
            Хеш на кода
        """
        # Създаваме уникален хеш от инструкциите
        instr_str = "".join(f"{instr.op}:{instr.arg}" for instr in code.instrs)
        return hashlib.sha256(instr_str.encode('utf-8')).hexdigest()
    
    def get_stats(self) -> Dict[str, Any]:
        """Връща статистики за JIT компилация.
        
        Returns:
            Статистики
        """
        return self.stats.copy()
    
    def clear_cache(self) -> None:
        """Изчиства JIT кеша."""
        self.jit_cache.clear()
        self.compiled_functions.clear()
        self.call_counts.clear()


class HotSpotDetector:
    """Детектор за "hot spots" в кода."""
    
    def __init__(self, threshold: float = 0.1):
        """Инициализира hot spot детектор.
        
        Args:
            threshold: Праг за hot spot (процент от общото време)
        """
        self.threshold = threshold
        self.execution_times: Dict[str, float] = defaultdict(float)
        self.total_time = 0.0
    
    def record_execution(self, code_hash: str, execution_time: float) -> None:
        """Записва време за изпълнение.
        
        Args:
            code_hash: Хеш на кода
            execution_time: Време за изпълнение
        """
        self.execution_times[code_hash] += execution_time
        self.total_time += execution_time
    
    def get_hot_spots(self) -> list[Tuple[str, float]]:
        """Връща hot spots в кода.
        
        Returns:
            Списък от (code_hash, percentage) tuples
        """
        if self.total_time == 0:
            return []
        
        hot_spots = []
        for code_hash, time_spent in self.execution_times.items():
            percentage = time_spent / self.total_time
            if percentage >= self.threshold:
                hot_spots.append((code_hash, percentage))
        
        # Сортираме по процент (най-големите първо)
        hot_spots.sort(key=lambda x: x[1], reverse=True)
        return hot_spots
    
    def clear(self) -> None:
        """Изчиства статистиките."""
        self.execution_times.clear()
        self.total_time = 0.0


class AdaptiveOptimizer:
    """Адаптивен оптимизатор базиран на профилиране."""
    
    def __init__(self):
        """Инициализира адаптивен оптимизатор."""
        self.jit_compiler = JITCompiler(threshold=10)
        self.hot_spot_detector = HotSpotDetector(threshold=0.1)
        self.optimization_history: Dict[str, bool] = {}
    
    def optimize_code(self, code: Code, vm: VM) -> Code:
        """Оптимизира код базирано на профилиране.
        
        Args:
            code: Код за оптимизация
            vm: VM инстанс
            
        Returns:
            Оптимизиран код
        """
        code_hash = self.jit_compiler._hash_code(code)
        
        # Проверяваме дали кодът е hot spot
        hot_spots = self.hot_spot_detector.get_hot_spots()
        is_hot_spot = any(hash_val == code_hash for hash_val, _ in hot_spots)
        
        # Ако е hot spot и не е оптимизиран, прилагаме оптимизации
        if is_hot_spot and code_hash not in self.optimization_history:
            # Прилагаме агресивни оптимизации
            optimized_code = self._apply_aggressive_optimizations(code)
            self.optimization_history[code_hash] = True
            return optimized_code
        
        # Стандартни оптимизации
        from .optimizer import BytecodeOptimizer
        optimizer = BytecodeOptimizer()
        # Изключваме оптимизации ако методите не са налични
        if not hasattr(optimizer, '_inline_functions'):
            optimizer.optimizations_enabled["function_inlining"] = False
        if not hasattr(optimizer, '_remove_runtime_checks'):
            optimizer.optimizations_enabled["remove_runtime_checks"] = False
        if not hasattr(optimizer, '_combine_instructions'):
            optimizer.optimizations_enabled["instruction_combining"] = False
        return optimizer.optimize(code)
    
    def _apply_aggressive_optimizations(self, code: Code) -> Code:
        """Прилага агресивни оптимизации.
        
        Args:
            code: Код за оптимизация
            
        Returns:
            Агресивно оптимизиран код
        """
        # Прилагаме всички налични оптимизации
        from .optimizer import BytecodeOptimizer
        optimizer = BytecodeOptimizer()
        
        # Включваме всички оптимизации
        optimizer.optimizations_enabled = {
            "constant_folding": True,
            "dead_code_elimination": True,
            "instruction_combining": True,
            "jump_optimization": True,
            "peephole": True,
            "function_inlining": True,
            "generic_expansion": True,
            "remove_runtime_checks": True,
        }
        
        # Изключваме оптимизации ако методите не са налични
        if not hasattr(optimizer, '_inline_functions'):
            optimizer.optimizations_enabled["function_inlining"] = False
        if not hasattr(optimizer, '_remove_runtime_checks'):
            optimizer.optimizations_enabled["remove_runtime_checks"] = False
        if not hasattr(optimizer, '_combine_instructions'):
            optimizer.optimizations_enabled["instruction_combining"] = False
        
        # Оптимизираме
        return optimizer.optimize(code)
    
    def record_profile(self, code_hash: str, execution_time: float) -> None:
        """Записва профилни данни.
        
        Args:
            code_hash: Хеш на кода
            execution_time: Време за изпълнение
        """
        self.hot_spot_detector.record_execution(code_hash, execution_time)
    
    def get_optimization_stats(self) -> Dict[str, Any]:
        """Връща статистики за оптимизациите.
        
        Returns:
            Статистики
        """
        return {
            "jit_stats": self.jit_compiler.get_stats(),
            "hot_spots": len(self.hot_spot_detector.get_hot_spots()),
            "optimized_codes": len(self.optimization_history)
        }


# Глобален адаптивен оптимизатор
_adaptive_optimizer: Optional[AdaptiveOptimizer] = None


def get_adaptive_optimizer() -> AdaptiveOptimizer:
    """Връща глобален адаптивен оптимизатор.
    
    Returns:
        AdaptiveOptimizer инстанс
    """
    global _adaptive_optimizer
    if _adaptive_optimizer is None:
        _adaptive_optimizer = AdaptiveOptimizer()
    return _adaptive_optimizer

