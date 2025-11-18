"""
Интеграция между стандартния и оптимизирания VM
=================================================

Този модул предоставя seamless интеграция между различните VM имплементации.
"""

from __future__ import annotations

from typing import Any, Optional
from .bytecode import Code
from .vm import VM as StandardVM
from .vm_optimized import OptimizedVM


class UnifiedVM:
    """Unified VM който автоматично избира най-добрата имплементация."""
    
    def __init__(self, prefer_optimized: bool = True):
        """Инициализира unified VM.
        
        Args:
            prefer_optimized: Предпочитай оптимизирания VM
        """
        self.standard_vm = StandardVM()
        self.optimized_vm: Optional[OptimizedVM] = None
        self.prefer_optimized = prefer_optimized
        
        # Опит за инициализация на оптимизирания VM
        if prefer_optimized:
            try:
                self.optimized_vm = OptimizedVM()
            except Exception:
                self.optimized_vm = None
    
    def run(self, code: Code) -> Any:
        """Изпълнява код с автоматичен избор на VM.
        
        Args:
            code: Код за изпълнение
            
        Returns:
            Резултат от изпълнението
        """
        # Опит за използване на оптимизирания VM
        if self.prefer_optimized and self.optimized_vm:
            try:
                return self.optimized_vm.execute(code)
            except (NotImplementedError, RuntimeError):
                # Fallback към стандартния VM
                pass
        
        # Използвай стандартния VM
        return self.standard_vm.run(code)
    
    def get_stats(self) -> dict[str, Any]:
        """Връща статистика за използване на VM.
        
        Returns:
            Статистика
        """
        stats = {
            "using_optimized": self.optimized_vm is not None and self.prefer_optimized,
        }
        
        if self.optimized_vm:
            stats["optimized_vm"] = self.optimized_vm.stats.copy()
        
        return stats

