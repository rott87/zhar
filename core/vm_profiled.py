"""
Профилиран VM за ЖАР 0.1 MVP
=============================

VM с интегрирано профилиране и автоматична оптимизация.
"""

from __future__ import annotations

from typing import Dict, Any, Optional
import time
from collections import defaultdict

from .vm import VM
from .bytecode import Code
from .jit_compiler import get_adaptive_optimizer, AdaptiveOptimizer


class ProfiledVM(VM):
    """VM с профилиране и автоматична оптимизация."""
    
    def __init__(self):
        """Инициализира профилиран VM."""
        super().__init__()
        self.adaptive_optimizer = get_adaptive_optimizer()
        self._profiling_enabled = True
        self.execution_times: Dict[str, float] = defaultdict(float)
        self.call_counts: Dict[str, int] = defaultdict(int)
    
    def run(self, code: Code, globals: Optional[Dict[str, Any]] = None) -> Any:
        """Изпълнява код с профилиране и оптимизация.
        
        Args:
            code: Код за изпълнение
            globals: Глобални променливи
            
        Returns:
            Резултат от изпълнението
        """
        code_hash = self._hash_code(code)
        
        # Проверяваме дали кодът трябва да се оптимизира
        if self._profiling_enabled:
            optimized_code = self.adaptive_optimizer.optimize_code(code, self)
        else:
            optimized_code = code
        
        # Изпълняваме с профилиране
        start_time = time.time()
        try:
            # VM.run() приема само code, globals се предават чрез run_module
            if globals:
                result = super().run_module(optimized_code, globals)
            else:
                result = super().run(optimized_code)
        finally:
            execution_time = time.time() - start_time
            self.execution_times[code_hash] += execution_time
            self.call_counts[code_hash] += 1
            
            # Записваме профилни данни
            if self._profiling_enabled:
                self.adaptive_optimizer.record_profile(code_hash, execution_time)
        
        return result
    
    def _hash_code(self, code: Code) -> str:
        """Хешира код за идентификация.
        
        Args:
            code: Код за хеширане
            
        Returns:
            Хеш на кода
        """
        import hashlib
        instr_str = "".join(f"{instr.op}:{instr.arg}" for instr in code.instrs)
        return hashlib.sha256(instr_str.encode('utf-8')).hexdigest()
    
    def get_profile_stats(self) -> Dict[str, Any]:
        """Връща статистики за профилиране.
        
        Returns:
            Статистики
        """
        total_time = sum(self.execution_times.values())
        total_calls = sum(self.call_counts.values())
        
        return {
            "total_execution_time": total_time,
            "total_calls": total_calls,
            "average_time_per_call": total_time / total_calls if total_calls > 0 else 0,
            "unique_codes": len(self.execution_times),
            "optimization_stats": self.adaptive_optimizer.get_optimization_stats()
        }
    
    def enable_profiling(self) -> None:
        """Включва профилиране."""
        self._profiling_enabled = True
        super().enable_profiling()  # Включваме и в базовия VM
    
    def disable_profiling(self) -> None:
        """Изключва профилиране."""
        self._profiling_enabled = False
        super().disable_profiling()  # Изключваме и в базовия VM
    
    def clear_profile(self) -> None:
        """Изчиства профилни данни."""
        self.execution_times.clear()
        self.call_counts.clear()

