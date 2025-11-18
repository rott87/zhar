"""
Thread-safe поддръжка за VM - подготовка за паралелни нишки без GIL
====================================================================

Този модул предоставя thread-safe структури и операции за паралелно изпълнение.
"""

from __future__ import annotations

import threading
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from contextlib import contextmanager


class ThreadLocalStorage:
    """Thread-local storage за изолирани данни на нишка."""
    
    def __init__(self):
        self._local = threading.local()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Връща стойност от thread-local storage.
        
        Args:
            key: Ключ
            default: Стойност по подразбиране
            
        Returns:
            Стойност или default
        """
        if not hasattr(self._local, 'storage'):
            self._local.storage = {}
        return self._local.storage.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Задава стойност в thread-local storage.
        
        Args:
            key: Ключ
            value: Стойност
        """
        if not hasattr(self._local, 'storage'):
            self._local.storage = {}
        self._local.storage[key] = value
    
    def clear(self) -> None:
        """Изчиства thread-local storage."""
        if hasattr(self._local, 'storage'):
            self._local.storage.clear()


@dataclass
class ThreadSafeFrame:
    """Thread-safe frame за паралелно изпълнение."""
    frame_id: int
    thread_id: int
    code: Any  # Code object
    ip: int = 0
    stack: deque = field(default_factory=deque)
    locals: Dict[str, Any] = field(default_factory=dict)
    globals: Dict[str, Any] = field(default_factory=dict)
    _lock: threading.RLock = field(default_factory=threading.RLock)
    
    def push(self, value: Any) -> None:
        """Thread-safe push в стека."""
        with self._lock:
            self.stack.append(value)
    
    def pop(self) -> Optional[Any]:
        """Thread-safe pop от стека."""
        with self._lock:
            if self.stack:
                return self.stack.pop()
            return None
    
    def get_local(self, name: str) -> Optional[Any]:
        """Thread-safe достъп до локална променлива."""
        with self._lock:
            return self.locals.get(name)
    
    def set_local(self, name: str, value: Any) -> None:
        """Thread-safe задаване на локална променлива."""
        with self._lock:
            self.locals[name] = value


class ThreadSafeVM:
    """Thread-safe VM за паралелно изпълнение."""
    
    def __init__(self):
        """Инициализира thread-safe VM."""
        self._frames: Dict[int, ThreadSafeFrame] = {}
        self._frame_counter = 0
        self._lock = threading.RLock()
        self._thread_local = ThreadLocalStorage()
        # Статистика по нишки
        self._thread_stats: Dict[int, Dict[str, int]] = {}
    
    @contextmanager
    def create_frame(self, code: Any, globals_dict: Optional[Dict[str, Any]] = None):
        """Създава нов frame в thread-safe контекст.
        
        Args:
            code: Код за изпълнение
            globals_dict: Глобални променливи
            
        Yields:
            ThreadSafeFrame
        """
        thread_id = threading.get_ident()
        
        with self._lock:
            self._frame_counter += 1
            frame_id = self._frame_counter
            
            frame = ThreadSafeFrame(
                frame_id=frame_id,
                thread_id=thread_id,
                code=code,
                globals=globals_dict or {},
            )
            
            self._frames[frame_id] = frame
            
            # Инициализиране на статистика за нишката
            if thread_id not in self._thread_stats:
                self._thread_stats[thread_id] = {
                    "instructions_executed": 0,
                    "frames_created": 0,
                }
            self._thread_stats[thread_id]["frames_created"] += 1
        
        try:
            yield frame
        finally:
            # Почистване на frame
            with self._lock:
                if frame_id in self._frames:
                    del self._frames[frame_id]
    
    def get_thread_stats(self, thread_id: Optional[int] = None) -> Dict[str, int]:
        """Връща статистика за нишка.
        
        Args:
            thread_id: ID на нишката (ако None, текущата нишка)
            
        Returns:
            Статистика за нишката
        """
        if thread_id is None:
            thread_id = threading.get_ident()
        
        with self._lock:
            return self._thread_stats.get(thread_id, {}).copy()
    
    def execute_in_thread(self, code: Any, globals_dict: Optional[Dict[str, Any]] = None) -> Any:
        """Изпълнява код в thread-safe контекст.
        
        Args:
            code: Код за изпълнение
            globals_dict: Глобални променливи
            
        Returns:
            Резултат от изпълнението
        """
        with self.create_frame(code, globals_dict) as frame:
            # TODO: Имплементирай изпълнение на код
            # За сега връщаме None
            return None


class LockFreeStack:
    """Lock-free стек за високопроизводителни операции (бъдещо).
    
    Забележка: Това е placeholder за lock-free структури.
    В production би използвал atomic операции или lock-free алгоритми.
    """
    
    def __init__(self):
        self._stack: deque = deque()
        # За сега използваме deque, но в бъдеще може да се имплементира lock-free
        self._lock = threading.RLock()  # Временно използваме lock
    
    def push(self, value: Any) -> None:
        """Добавя стойност в стека."""
        with self._lock:
            self._stack.append(value)
    
    def pop(self) -> Optional[Any]:
        """Премахва и връща стойност от стека."""
        with self._lock:
            if self._stack:
                return self._stack.pop()
            return None
    
    def size(self) -> int:
        """Връща размера на стека."""
        with self._lock:
            return len(self._stack)


class ConcurrentExecutionManager:
    """Мениджър за паралелно изпълнение на задачи."""
    
    def __init__(self, max_workers: Optional[int] = None):
        """Инициализира мениджър за паралелно изпълнение.
        
        Args:
            max_workers: Максимален брой работни нишки (ако None, използва CPU count)
        """
        import os
        self.max_workers = max_workers or os.cpu_count() or 1
        self._thread_pool: List[threading.Thread] = []
        self._task_queue: deque = deque()
        self._result_queue: deque = deque()
        self._lock = threading.RLock()
        self._shutdown = False
    
    def submit(self, task: Any, *args, **kwargs) -> None:
        """Изпраща задача за изпълнение.
        
        Args:
            task: Задача за изпълнение
            *args: Позиционни аргументи
            **kwargs: Именувани аргументи
        """
        with self._lock:
            if not self._shutdown:
                self._task_queue.append((task, args, kwargs))
    
    def get_result(self) -> Optional[Any]:
        """Връща резултат от изпълнена задача.
        
        Returns:
            Резултат или None ако няма резултати
        """
        with self._lock:
            if self._result_queue:
                return self._result_queue.popleft()
        return None
    
    def shutdown(self) -> None:
        """Спира мениджъра."""
        with self._lock:
            self._shutdown = True
            # Изчакване на всички нишки да завършат
            for thread in self._thread_pool:
                thread.join()

