"""
Performance Optimizations за ЖАР 0.1 MVP
========================================

Оптимизации за подобряване на производителността:
- Кеширане на парсиране
- Оптимизация на компилация
- VM оптимизации
- Memory pooling
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple, Any
from functools import lru_cache
import hashlib
import weakref

from .syntax.parser import Parser
from .syntax.ast import Program
from .compiler import compile_source_to_vm
from .bytecode import Code


class ParseCache:
    """Кеш за парсиране на код."""
    
    def __init__(self, max_size: int = 100):
        """Инициализира кеш за парсиране.
        
        Args:
            max_size: Максимален размер на кеша
        """
        self.max_size = max_size
        self._cache: Dict[str, Program] = {}
        self._access_order: list[str] = []
    
    def get(self, source: str) -> Optional[Program]:
        """Връща парсиран резултат от кеша.
        
        Args:
            source: Изходният код
            
        Returns:
            Парсиран Program или None
        """
        source_hash = self._hash_source(source)
        
        if source_hash in self._cache:
            # Преместваме на края (LRU)
            self._access_order.remove(source_hash)
            self._access_order.append(source_hash)
            return self._cache[source_hash]
        
        return None
    
    def put(self, source: str, program: Program) -> None:
        """Добавя парсиран резултат в кеша.
        
        Args:
            source: Изходният код
            program: Парсиран Program
        """
        source_hash = self._hash_source(source)
        
        # Ако кешът е пълен, премахваме най-стария
        if len(self._cache) >= self.max_size:
            oldest = self._access_order.pop(0)
            del self._cache[oldest]
        
        self._cache[source_hash] = program
        self._access_order.append(source_hash)
    
    def _hash_source(self, source: str) -> str:
        """Хешира изходния код.
        
        Args:
            source: Изходният код
            
        Returns:
            Хеш на кода
        """
        return hashlib.sha256(source.encode('utf-8')).hexdigest()
    
    def clear(self) -> None:
        """Изчиства кеша."""
        self._cache.clear()
        self._access_order.clear()


class CompileCache:
    """Кеш за компилация на код."""
    
    def __init__(self, max_size: int = 50):
        """Инициализира кеш за компилация.
        
        Args:
            max_size: Максимален размер на кеша
        """
        self.max_size = max_size
        self._cache: Dict[str, Code] = {}
        self._access_order: list[str] = []
    
    def get(self, source: str) -> Optional[Code]:
        """Връща компилиран код от кеша.
        
        Args:
            source: Изходният код
            
        Returns:
            Компилиран Code или None
        """
        source_hash = self._hash_source(source)
        
        if source_hash in self._cache:
            # Преместваме на края (LRU)
            self._access_order.remove(source_hash)
            self._access_order.append(source_hash)
            return self._cache[source_hash]
        
        return None
    
    def put(self, source: str, code: Code) -> None:
        """Добавя компилиран код в кеша.
        
        Args:
            source: Изходният код
            code: Компилиран Code
        """
        source_hash = self._hash_source(source)
        
        # Ако кешът е пълен, премахваме най-стария
        if len(self._cache) >= self.max_size:
            oldest = self._access_order.pop(0)
            del self._cache[oldest]
        
        self._cache[source_hash] = code
        self._access_order.append(source_hash)
    
    def _hash_source(self, source: str) -> str:
        """Хешира изходния код.
        
        Args:
            source: Изходният код
            
        Returns:
            Хеш на кода
        """
        return hashlib.sha256(source.encode('utf-8')).hexdigest()
    
    def clear(self) -> None:
        """Изчиства кеша."""
        self._cache.clear()
        self._access_order.clear()


class OptimizedCompiler:
    """Оптимизиран компилатор с кеширане."""
    
    def __init__(self):
        """Инициализира оптимизиран компилатор."""
        self.parse_cache = ParseCache(max_size=100)
        self.compile_cache = CompileCache(max_size=50)
    
    def compile(self, source: str, filename: Optional[str] = None, 
                use_cache: bool = True) -> Tuple[Code, Dict[str, Any]]:
        """Компилира код с кеширане.
        
        Args:
            source: Изходният код
            filename: Име на файла
            use_cache: Използвай кеш
            
        Returns:
            Tuple от (компилиран код, статистика)
        """
        stats = {
            "parse_cache_hit": False,
            "compile_cache_hit": False,
            "parse_time": 0,
            "compile_time": 0
        }
        
        import time
        
        # Проверяваме кеша за компилация
        if use_cache:
            cached_code = self.compile_cache.get(source)
            if cached_code:
                stats["compile_cache_hit"] = True
                return cached_code, stats
        
        # Парсиране
        start_time = time.time()
        
        # Проверяваме кеша за парсиране
        program = None
        if use_cache:
            program = self.parse_cache.get(source)
            if program:
                stats["parse_cache_hit"] = True
            else:
                parser = Parser(source, use_error_handler=True)
                program = parser.parse()
                self.parse_cache.put(source, program)
        else:
            parser = Parser(source, use_error_handler=True)
            program = parser.parse()
        
        parse_time = time.time() - start_time
        stats["parse_time"] = parse_time
        
        # Компилация
        start_time = time.time()
        code = compile_source_to_vm(
            source,
            filename=filename,
            strict_types=True,
            use_frontend_backend=True,
            optimize=True
        )
        compile_time = time.time() - start_time
        stats["compile_time"] = compile_time
        
        # Добавяме в кеша
        if use_cache:
            self.compile_cache.put(source, code)
        
        return code, stats
    
    def clear_caches(self) -> None:
        """Изчиства всички кешове."""
        self.parse_cache.clear()
        self.compile_cache.clear()


# Глобален инстанс за оптимизиран компилатор
_optimized_compiler: Optional[OptimizedCompiler] = None


def get_optimized_compiler() -> OptimizedCompiler:
    """Връща глобален инстанс на оптимизиран компилатор.
    
    Returns:
        OptimizedCompiler инстанс
    """
    global _optimized_compiler
    if _optimized_compiler is None:
        _optimized_compiler = OptimizedCompiler()
    return _optimized_compiler


def compile_with_cache(source: str, filename: Optional[str] = None,
                       use_cache: bool = True) -> Tuple[Code, Dict[str, Any]]:
    """Компилира код с кеширане (удобна функция).
    
    Args:
        source: Изходният код
        filename: Име на файла
        use_cache: Използвай кеш
        
    Returns:
        Tuple от (компилиран код, статистика)
    """
    compiler = get_optimized_compiler()
    return compiler.compile(source, filename, use_cache)

