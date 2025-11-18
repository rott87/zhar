"""
Memory Optimizer за ЖАР 0.1 MVP
=================================

Оптимизации за по-ефективно използване на памет.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional
from collections import deque
import weakref
import gc


class MemoryPool:
    """Memory pool за по-ефективно управление на памет."""
    
    def __init__(self, item_factory: callable, initial_size: int = 100, max_size: int = 1000):
        """Инициализира memory pool.
        
        Args:
            item_factory: Функция за създаване на нови обекти
            initial_size: Начален размер на pool-а
            max_size: Максимален размер на pool-а
        """
        self.item_factory = item_factory
        self.max_size = max_size
        self.pool = deque([item_factory() for _ in range(initial_size)])
        self.in_use = 0
        self.total_allocated = initial_size
        self.total_reused = 0
    
    def acquire(self) -> Any:
        """Взема обект от pool-а.
        
        Returns:
            Обект от pool-а
        """
        if self.pool:
            self.in_use += 1
            self.total_reused += 1
            return self.pool.popleft()
        
        # Pool-ът е празен - създаваме нов обект
        if self.total_allocated < self.max_size:
            self.total_allocated += 1
            self.in_use += 1
            return self.item_factory()
        
        # Достигнали сме максимума - създаваме временен обект
        return self.item_factory()
    
    def release(self, item: Any) -> None:
        """Освобождава обект обратно в pool-а.
        
        Args:
            item: Обект за освобождаване
        """
        if len(self.pool) < self.max_size:
            # Ресетваме обекта (ако е необходимо)
            if hasattr(item, '__dict__'):
                item.__dict__.clear()
            self.pool.append(item)
            self.in_use -= 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Връща статистики за pool-а.
        
        Returns:
            Статистики
        """
        return {
            "pool_size": len(self.pool),
            "in_use": self.in_use,
            "total_allocated": self.total_allocated,
            "total_reused": self.total_reused,
            "reuse_rate": self.total_reused / (self.total_allocated + self.total_reused) if (self.total_allocated + self.total_reused) > 0 else 0
        }


class ObjectCache:
    """Кеш за обекти с weak references."""
    
    def __init__(self, max_size: int = 1000):
        """Инициализира object cache.
        
        Args:
            max_size: Максимален размер на кеша
        """
        self.max_size = max_size
        self.cache: Dict[str, weakref.ref] = {}
        self.access_order: List[str] = []
    
    def get(self, key: str) -> Optional[Any]:
        """Връща обект от кеша.
        
        Args:
            key: Ключ за обекта
            
        Returns:
            Обект или None
        """
        if key in self.cache:
            obj = self.cache[key]()
            if obj is not None:
                # Преместваме на края (LRU)
                if key in self.access_order:
                    self.access_order.remove(key)
                self.access_order.append(key)
                return obj
            else:
                # Обектът е бил изтрит - премахваме от кеша
                del self.cache[key]
                if key in self.access_order:
                    self.access_order.remove(key)
        
        return None
    
    def put(self, key: str, obj: Any) -> None:
        """Добавя обект в кеша.
        
        Args:
            key: Ключ за обекта
            obj: Обект за кеширане
        """
        # Ако кешът е пълен, премахваме най-стария
        if len(self.cache) >= self.max_size:
            oldest = self.access_order.pop(0)
            if oldest in self.cache:
                del self.cache[oldest]
        
        # Добавяме с weak reference
        self.cache[key] = weakref.ref(obj)
        self.access_order.append(key)
    
    def clear(self) -> None:
        """Изчиства кеша."""
        self.cache.clear()
        self.access_order.clear()


class MemoryOptimizer:
    """Оптимизатор за памет."""
    
    def __init__(self):
        """Инициализира memory optimizer."""
        self.pools: Dict[str, MemoryPool] = {}
        self.object_cache = ObjectCache(max_size=1000)
        self.gc_threshold = (700, 10, 10)  # Стандартни GC прагове
        self.gc_enabled = True
    
    def create_pool(self, name: str, item_factory: callable, initial_size: int = 100, max_size: int = 1000) -> MemoryPool:
        """Създава memory pool.
        
        Args:
            name: Име на pool-а
            item_factory: Функция за създаване на обекти
            initial_size: Начален размер
            max_size: Максимален размер
            
        Returns:
            MemoryPool инстанс
        """
        pool = MemoryPool(item_factory, initial_size, max_size)
        self.pools[name] = pool
        return pool
    
    def get_pool(self, name: str) -> Optional[MemoryPool]:
        """Връща memory pool.
        
        Args:
            name: Име на pool-а
            
        Returns:
            MemoryPool или None
        """
        return self.pools.get(name)
    
    def optimize_memory(self) -> Dict[str, Any]:
        """Оптимизира паметта.
        
        Returns:
            Статистики за оптимизацията
        """
        stats = {
            "pools": {},
            "cache_size": len(self.object_cache.cache),
            "gc_collections": 0
        }
        
        # Събираме статистики от pools
        for name, pool in self.pools.items():
            stats["pools"][name] = pool.get_stats()
        
        # Изпълняваме GC ако е необходимо
        if self.gc_enabled:
            collections = gc.collect()
            stats["gc_collections"] = collections
        
        return stats
    
    def enable_gc(self) -> None:
        """Включва garbage collection."""
        self.gc_enabled = True
        gc.enable()
    
    def disable_gc(self) -> None:
        """Изключва garbage collection (не се препоръчва)."""
        self.gc_enabled = False
        gc.disable()
    
    def get_stats(self) -> Dict[str, Any]:
        """Връща статистики за memory optimizer.
        
        Returns:
            Статистики
        """
        return {
            "pools": {name: pool.get_stats() for name, pool in self.pools.items()},
            "cache_size": len(self.object_cache.cache),
            "gc_enabled": self.gc_enabled
        }


# Глобален memory optimizer
_memory_optimizer: Optional[MemoryOptimizer] = None


def get_memory_optimizer() -> MemoryOptimizer:
    """Връща глобален memory optimizer.
    
    Returns:
        MemoryOptimizer инстанс
    """
    global _memory_optimizer
    if _memory_optimizer is None:
        _memory_optimizer = MemoryOptimizer()
    return _memory_optimizer

