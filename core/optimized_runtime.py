"""
Оптимизиран Runtime за ЖАР 0.1 MVP
===================================

Унифициран интерфейс за използване на всички оптимизации автоматично.
"""

from __future__ import annotations

from typing import Dict, Any, Optional, Tuple, Sequence
import time

from .syntax.parser import Parser
from .syntax.ast import Program
from .bytecode import Code
from .compiler import compile_source_to_vm
from .performance_optimizations import compile_with_cache, get_optimized_compiler
from .vm_profiled import ProfiledVM
from .vm_optimized import OptimizedVM
from .semantic_analyzer_optimized import OptimizedSemanticAnalyzer
from .jit_compiler import get_adaptive_optimizer
from .memory_optimizer import get_memory_optimizer


class OptimizedRuntime:
    """Оптимизиран runtime с всички оптимизации."""
    
    def __init__(self, 
                 use_cache: bool = True,
                 use_profiling: bool = True,
                 use_jit: bool = True,
                 use_memory_optimization: bool = True):
        """Инициализира оптимизиран runtime.
        
        Args:
            use_cache: Използвай кеширане
            use_profiling: Използвай профилиране
            use_jit: Използвай JIT компилация
            use_memory_optimization: Използвай memory оптимизации
        """
        self.use_cache = use_cache
        self.use_profiling = use_profiling
        self.use_jit = use_jit
        self.use_memory_optimization = use_memory_optimization
        
        # Инициализиране на компоненти
        if use_profiling:
            self.vm = ProfiledVM()
            self.vm.enable_profiling()
        else:
            from .vm import VM
            self.vm = VM()
        
        if use_memory_optimization:
            self.memory_optimizer = get_memory_optimizer()
        
        if use_jit:
            self.adaptive_optimizer = get_adaptive_optimizer()
        
        self.stats = {
            "compilations": 0,
            "executions": 0,
            "total_compile_time": 0.0,
            "total_execution_time": 0.0,
            "cache_hits": 0,
            "cache_misses": 0
        }
    
    def compile(self, source: str, filename: Optional[str] = None) -> Tuple[Code, Dict[str, Any]]:
        """Компилира код с всички оптимизации.
        
        Args:
            source: Изходният код
            filename: Име на файла
            
        Returns:
            Tuple от (компилиран код, статистики)
        """
        compile_stats = {}
        
        if self.use_cache:
            # Използваме кеширане
            code, cache_stats = compile_with_cache(source, filename, use_cache=True)
            compile_stats.update(cache_stats)
            
            if cache_stats.get("compile_cache_hit"):
                self.stats["cache_hits"] += 1
            else:
                self.stats["cache_misses"] += 1
        else:
            # Стандартна компилация
            start_time = time.time()
            code = compile_source_to_vm(
                source,
                filename=filename,
                strict_types=True,
                use_frontend_backend=True,
                optimize=True
            )
            compile_time = time.time() - start_time
            compile_stats["compile_time"] = compile_time
        
        self.stats["compilations"] += 1
        self.stats["total_compile_time"] += compile_stats.get("compile_time", 0)
        
        return code, compile_stats
    
    def run(self, code: Code, globals: Optional[Dict[str, Any]] = None) -> Any:
        """Изпълнява код с всички оптимизации.
        
        Args:
            code: Компилиран код
            globals: Глобални променливи
            
        Returns:
            Резултат от изпълнението
        """
        start_time = time.time()
        
        try:
            result = self.vm.run(code, globals)
        finally:
            execution_time = time.time() - start_time
            self.stats["executions"] += 1
            self.stats["total_execution_time"] += execution_time
        
        return result
    
    def compile_and_run(self, source: str, filename: Optional[str] = None,
                       globals: Optional[Dict[str, Any]] = None) -> Tuple[Any, Dict[str, Any]]:
        """Компилира и изпълнява код с всички оптимизации.
        
        Args:
            source: Изходният код
            filename: Име на файла
            globals: Глобални променливи
            
        Returns:
            Tuple от (резултат, статистики)
        """
        # Компилация
        code, compile_stats = self.compile(source, filename)
        
        # Изпълнение
        result = self.run(code, globals)
        
        # Събираме статистики
        stats = {
            "compile": compile_stats,
            "execution_time": self.stats["total_execution_time"] / max(self.stats["executions"], 1),
            "compile_time": self.stats["total_compile_time"] / max(self.stats["compilations"], 1)
        }
        
        # Добавяме профилни статистики ако са налични
        if self.use_profiling and hasattr(self.vm, 'get_profile_stats'):
            stats["profile"] = self.vm.get_profile_stats()
        
        # Добавяме JIT статистики ако са налични
        if self.use_jit:
            stats["jit"] = self.adaptive_optimizer.get_optimization_stats()
        
        # Добавяме memory статистики ако са налични
        if self.use_memory_optimization:
            stats["memory"] = self.memory_optimizer.get_stats()
        
        return result, stats
    
    def get_stats(self) -> Dict[str, Any]:
        """Връща статистики за runtime.
        
        Returns:
            Статистики
        """
        stats = {
            "compilations": self.stats["compilations"],
            "executions": self.stats["executions"],
            "total_compile_time": self.stats["total_compile_time"],
            "total_execution_time": self.stats["total_execution_time"],
            "average_compile_time": self.stats["total_compile_time"] / max(self.stats["compilations"], 1),
            "average_execution_time": self.stats["total_execution_time"] / max(self.stats["executions"], 1),
            "cache_hits": self.stats["cache_hits"],
            "cache_misses": self.stats["cache_misses"],
            "cache_hit_rate": self.stats["cache_hits"] / max(self.stats["cache_hits"] + self.stats["cache_misses"], 1)
        }
        
        # Добавяме допълнителни статистики
        if self.use_profiling and hasattr(self.vm, 'get_profile_stats'):
            stats["profile"] = self.vm.get_profile_stats()
        
        if self.use_jit:
            stats["jit"] = self.adaptive_optimizer.get_optimization_stats()
        
        if self.use_memory_optimization:
            stats["memory"] = self.memory_optimizer.get_stats()
        
        return stats
    
    def clear_stats(self) -> None:
        """Изчиства статистиките."""
        self.stats = {
            "compilations": 0,
            "executions": 0,
            "total_compile_time": 0.0,
            "total_execution_time": 0.0,
            "cache_hits": 0,
            "cache_misses": 0
        }
        
        if self.use_profiling and hasattr(self.vm, 'clear_profile'):
            self.vm.clear_profile()


# Глобален оптимизиран runtime
_optimized_runtime: Optional[OptimizedRuntime] = None


def get_optimized_runtime(use_cache: bool = True,
                         use_profiling: bool = True,
                         use_jit: bool = True,
                         use_memory_optimization: bool = True) -> OptimizedRuntime:
    """Връща глобален оптимизиран runtime.
    
    Args:
        use_cache: Използвай кеширане
        use_profiling: Използвай профилиране
        use_jit: Използвай JIT компилация
        use_memory_optimization: Използвай memory оптимизации
        
    Returns:
        OptimizedRuntime инстанс
    """
    global _optimized_runtime
    if _optimized_runtime is None:
        _optimized_runtime = OptimizedRuntime(
            use_cache=use_cache,
            use_profiling=use_profiling,
            use_jit=use_jit,
            use_memory_optimization=use_memory_optimization
        )
    return _optimized_runtime


def run_optimized(source: str, filename: Optional[str] = None,
                 globals: Optional[Dict[str, Any]] = None) -> Tuple[Any, Dict[str, Any]]:
    """Компилира и изпълнява код с всички оптимизации (удобна функция).
    
    Args:
        source: Изходният код
        filename: Име на файла
        globals: Глобални променливи
        
    Returns:
        Tuple от (резултат, статистики)
    """
    runtime = get_optimized_runtime()
    return runtime.compile_and_run(source, filename, globals)


def compile_and_run(
    source: str,
    *,
    module_name: str = "main",
    execution_mode: str = "performance",
    features: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Компилира и изпълнява код с оптимизации (съвместим API с reference_runtime).
    
    Args:
        source: Изходният код
        module_name: Име на модула
        execution_mode: Режим на изпълнение ("safe", "performance", "hot-path")
        features: Списък от features (не се използва за сега)
        
    Returns:
        Dict с резултат и статистики (съвместим формат с reference_runtime)
    """
    runtime = get_optimized_runtime(
        use_cache=True,
        use_profiling=(execution_mode == "performance"),
        use_jit=(execution_mode != "safe"),
        use_memory_optimization=(execution_mode != "safe")
    )
    
    result, stats = runtime.compile_and_run(source, filename=module_name)
    
    # Конвертирай в съвместим формат с reference_runtime
    return {
        "success": True,
        "diagnostics": [],
        "result": result,
        "version": "optimized-runtime/3.0.0",
        "core_api": 3,
        "engine": "optimized-runtime",
        "stats": stats
    }


def get_core_capabilities() -> Dict[str, Any]:
    """Връща capabilities на optimized runtime (съвместим API с reference_runtime).
    
    Returns:
        Dict с engine информация
    """
    return {
        "engine_name": "optimized-runtime",
        "engine_version": "3.0.0",
        "core_api_version": 3,
        "supports_features": ["safe", "performance", "hot-path"],
        "optimizations": {
            "cache": True,
            "profiling": True,
            "jit": True,
            "memory_optimization": True
        }
    }

