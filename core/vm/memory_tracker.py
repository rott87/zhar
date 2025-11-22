"""Memory Tracker за следене на използваната памет в VM."""

from typing import Any
from .exceptions import ZharVmError


class MemoryTracker:
    """Следене на използваната памет в VM."""
    
    def __init__(self, max_memory_bytes: int | None = None):
        self.max_memory_bytes = max_memory_bytes
        self._stack_elements = 0
        self._locals_elements = 0
        self._globals_elements = 0
        self._data_structure_elements = 0  # Елементи в списъци/речници
        
    def get_total_elements(self) -> int:
        """Връща общия брой логически елементи."""
        return (
            self._stack_elements +
            self._locals_elements +
            self._globals_elements +
            self._data_structure_elements
        )
    
    def estimate_memory_bytes(self) -> int:
        """Оценява използваната памет в байтове (приблизително)."""
        # Приблизителна оценка: всеки елемент е около 50-100 байта средно
        # Това е консервативна оценка за Python обекти
        avg_bytes_per_element = 80
        return self.get_total_elements() * avg_bytes_per_element
    
    def check_memory_limit(self, context: str = "") -> None:
        """Проверява дали е достигнат memory limit."""
        if self.max_memory_bytes is None:
            return
        
        estimated_bytes = self.estimate_memory_bytes()
        if estimated_bytes > self.max_memory_bytes:
            error = ZharVmError(
                f"Memory limit exceeded: оценената памет ({estimated_bytes} bytes) "
                f"надвишава лимита от {self.max_memory_bytes} bytes. "
                f"Логически елементи: {self.get_total_elements()}"
            )
            raise error
    
    def track_stack_push(self, count: int = 1) -> None:
        """Отбелязва добавяне на елементи към стека."""
        self._stack_elements += count
        self.check_memory_limit("stack push")
    
    def track_stack_pop(self, count: int = 1) -> None:
        """Отбелязва премахване на елементи от стека."""
        self._stack_elements = max(0, self._stack_elements - count)
    
    def track_local_set(self, name: str, value: Any) -> None:
        """Отбелязва задаване на локална променлива."""
        # Проверяваме дали променливата вече съществува
        # Ако да, не увеличаваме брояча
        # Това е опростена логика - в реалност може да се следи по-точно
        self._locals_elements += 1
        self.check_memory_limit("local set")
    
    def track_local_del(self, name: str) -> None:
        """Отбелязва изтриване на локална променлива."""
        self._locals_elements = max(0, self._locals_elements - 1)
    
    def track_global_set(self, name: str, value: Any) -> None:
        """Отбелязва задаване на глобална променлива."""
        self._globals_elements += 1
        self.check_memory_limit("global set")
    
    def track_global_del(self, name: str) -> None:
        """Отбелязва изтриване на глобална променлива."""
        self._globals_elements = max(0, self._globals_elements - 1)
    
    def track_data_structure(self, structure: Any) -> None:
        """Отбелязва създаване/модификация на структура данни."""
        if isinstance(structure, (list, dict)):
            # Броим елементите в структурата
            if isinstance(structure, list):
                count = len(structure)
            else:  # dict
                count = len(structure)
            
            self._data_structure_elements += count
            self.check_memory_limit("data structure")
    
    def track_data_structure_remove(self, count: int) -> None:
        """Отбелязва премахване на елементи от структура данни."""
        self._data_structure_elements = max(0, self._data_structure_elements - count)
    
    def reset(self) -> None:
        """Нулира всички броячи."""
        self._stack_elements = 0
        self._locals_elements = 0
        self._globals_elements = 0
        self._data_structure_elements = 0
    
    def get_stats(self) -> dict[str, Any]:
        """Връща статистики за използваната памет."""
        return {
            "stack_elements": self._stack_elements,
            "locals_elements": self._locals_elements,
            "globals_elements": self._globals_elements,
            "data_structure_elements": self._data_structure_elements,
            "total_elements": self.get_total_elements(),
            "estimated_bytes": self.estimate_memory_bytes(),
            "max_memory_bytes": self.max_memory_bytes,
        }

