"""
Управление на паметта за VM
============================

Този модул предоставя ефективно управление на паметта за VM:
- Оптимизиран стек
- Кеширане на обекти
- Подготовка за garbage collection
- Thread-safe операции
"""

from __future__ import annotations

import threading
import weakref
from collections import deque
from dataclasses import dataclass
from typing import Any, Dict, Optional, Set
from enum import Enum


class MemoryPool:
    """Memory pool за преизползване на обекти."""
    
    def __init__(self, pool_size: int = 1000):
        """Инициализира memory pool.
        
        Args:
            pool_size: Размер на pool-а
        """
        self.pool_size = pool_size
        self._pools: Dict[type, deque] = {}
        self._lock = threading.RLock()
    
    def get(self, obj_type: type) -> Optional[Any]:
        """Връща обект от pool-а ако е наличен.
        
        Args:
            obj_type: Тип на обекта
            
        Returns:
            Обект от pool-а или None
        """
        with self._lock:
            if obj_type in self._pools and self._pools[obj_type]:
                return self._pools[obj_type].popleft()
        return None
    
    def put(self, obj: Any) -> None:
        """Връща обект в pool-а за преизползване.
        
        Args:
            obj: Обект за връщане
        """
        obj_type = type(obj)
        with self._lock:
            if obj_type not in self._pools:
                self._pools[obj_type] = deque(maxlen=self.pool_size)
            
            # Изчистване на обекта преди връщане
            if isinstance(obj, (list, dict)):
                obj.clear()
            
            if len(self._pools[obj_type]) < self.pool_size:
                self._pools[obj_type].append(obj)


@dataclass
class MemoryStats:
    """Статистика за използване на памет."""
    stack_size: int = 0
    locals_count: int = 0
    globals_count: int = 0
    objects_allocated: int = 0
    objects_freed: int = 0
    pool_hits: int = 0
    pool_misses: int = 0


class OptimizedStack:
    """Оптимизиран стек с memory pool поддръжка."""
    
    def __init__(self, use_pool: bool = True):
        """Инициализира оптимизиран стек.
        
        Args:
            use_pool: Използвай memory pool за преизползване
        """
        self._stack: deque = deque()
        self._lock = threading.RLock()
        self._pool = MemoryPool() if use_pool else None
        self._stats = MemoryStats()
    
    def push(self, value: Any) -> None:
        """Добавя стойност в стека."""
        with self._lock:
            self._stack.append(value)
            self._stats.stack_size = len(self._stack)
            self._stats.objects_allocated += 1
    
    def pop(self) -> Optional[Any]:
        """Премахва и връща стойност от стека."""
        with self._lock:
            if self._stack:
                value = self._stack.pop()
                self._stats.stack_size = len(self._stack)
                self._stats.objects_freed += 1
                
                # Връщане в pool ако е подходящо
                if self._pool and isinstance(value, (list, dict)):
                    self._pool.put(value)
                
                return value
            return None
    
    def peek(self, n: int = 0) -> Optional[Any]:
        """Връща стойност от стека без да я премахва."""
        with self._lock:
            if len(self._stack) > n:
                return self._stack[-(n + 1)]
            return None
    
    def size(self) -> int:
        """Връща размера на стека."""
        with self._lock:
            return len(self._stack)
    
    def clear(self) -> None:
        """Изчиства стека."""
        with self._lock:
            # Връщане на обекти в pool
            if self._pool:
                for value in self._stack:
                    if isinstance(value, (list, dict)):
                        self._pool.put(value)
            
            self._stack.clear()
            self._stats.stack_size = 0
    
    def get_stats(self) -> MemoryStats:
        """Връща статистика за използване на памет."""
        with self._lock:
            return MemoryStats(
                stack_size=self._stats.stack_size,
                objects_allocated=self._stats.objects_allocated,
                objects_freed=self._stats.objects_freed,
                pool_hits=self._stats.pool_hits,
                pool_misses=self._stats.pool_misses,
            )


class StringOperations:
    """Разширени операции за низове."""
    
    @staticmethod
    def fast_concat(a: str, b: str) -> str:
        """Бързо конкатениране на низове.
        
        Args:
            a: Първи низ
            b: Втори низ
            
        Returns:
            Конкатениран низ
        """
        # Използваме оптимизация на Python за малки низове
        if len(a) < 100 and len(b) < 100:
            return a + b
        
        # За големи низове, използваме join за по-добра производителност
        return "".join([a, b])
    
    @staticmethod
    def fast_repeat(s: str, n: int) -> str:
        """Бързо повторение на низ.
        
        Args:
            s: Низ за повторение
            n: Брой повторения
            
        Returns:
            Повторен низ
        """
        if n <= 0:
            return ""
        if n == 1:
            return s
        
        # Оптимизация за малки низове
        if len(s) < 10:
            return s * n
        
        # За големи низове, използваме по-ефективен алгоритъм
        result = []
        while n > 0:
            if n & 1:
                result.append(s)
            s = s + s
            n >>= 1
        return "".join(result)
    
    @staticmethod
    def fast_slice(s: str, start: Optional[int], end: Optional[int], step: Optional[int] = None) -> str:
        """Бързо изрязване на низ.
        
        Args:
            s: Низ
            start: Начален индекс
            end: Краен индекс
            step: Стъпка
            
        Returns:
            Изрязан низ
        """
        if step is None:
            return s[start:end]
        return s[start:end:step]


class NumericOperations:
    """Разширени операции за числа."""
    
    @staticmethod
    def fast_add_int(a: int, b: int) -> int:
        """Бързо събиране на цели числа."""
        return a + b
    
    @staticmethod
    def fast_add_float(a: float, b: float) -> float:
        """Бързо събиране на реални числа."""
        return a + b
    
    @staticmethod
    def fast_multiply_int(a: int, b: int) -> int:
        """Бързо умножение на цели числа."""
        return a * b
    
    @staticmethod
    def fast_multiply_float(a: float, b: float) -> float:
        """Бързо умножение на реални числа."""
        return a * b
    
    @staticmethod
    def fast_power(a: float, b: float) -> float:
        """Бързо степенуване.
        
        Args:
            a: Основа
            b: Степен
            
        Returns:
            Резултат от степенуването
        """
        # Специализация за малки степени
        if b == 0:
            return 1.0
        if b == 1:
            return a
        if b == 2:
            return a * a
        if b == 0.5:
            # Квадратен корен
            import math
            return math.sqrt(a)
        
        # Общ случай
        return a ** b


class LogicalOperations:
    """Разширени логически операции."""
    
    @staticmethod
    def fast_and(a: bool, b: bool) -> bool:
        """Бързо логическо И."""
        return a and b
    
    @staticmethod
    def fast_or(a: bool, b: bool) -> bool:
        """Бързо логическо ИЛИ."""
        return a or b
    
    @staticmethod
    def fast_not(a: bool) -> bool:
        """Бързо логическо НЕ."""
        return not a
    
    @staticmethod
    def is_truthy(value: Any) -> bool:
        """Проверява дали стойност е truthy.
        
        Args:
            value: Стойност за проверка
            
        Returns:
            True ако стойността е truthy
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return len(value) > 0
        if isinstance(value, (list, dict)):
            return len(value) > 0
        return True

