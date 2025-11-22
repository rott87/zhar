"""Детерминистични операции за VM.

Осигурява възпроизводимост чрез контролиране на:
- Random операции (с seed)
- Системно време (за тестове)
- Locale (фиксиран)
"""

import random
import time
from typing import Any, Optional


class DeterministicRandom:
    """Детерминистичен random wrapper с seed за възпроизводимост."""
    
    def __init__(self, seed: Optional[int] = None):
        self._seed = seed
        self._rng = random.Random(seed)
        self._original_state = self._rng.getstate()
    
    def seed(self, seed: int) -> None:
        """Задава seed за random генератора."""
        self._seed = seed
        self._rng.seed(seed)
        self._original_state = self._rng.getstate()
    
    def random(self) -> float:
        """Генерира случайно число между 0 и 1."""
        return self._rng.random()
    
    def randint(self, a: int, b: int) -> int:
        """Генерира случайно цяло число в диапазона [a, b]."""
        return self._rng.randint(a, b)
    
    def uniform(self, a: float, b: float) -> float:
        """Генерира случайно число в диапазона [a, b]."""
        return self._rng.uniform(a, b)
    
    def choice(self, seq: list[Any]) -> Any:
        """Избира случаен елемент от последователност."""
        return self._rng.choice(seq)
    
    def shuffle(self, seq: list[Any]) -> None:
        """Разбърква последователност на място."""
        self._rng.shuffle(seq)
    
    def getstate(self) -> tuple:
        """Връща текущото състояние на генератора."""
        return self._rng.getstate()
    
    def setstate(self, state: tuple) -> None:
        """Задава състоянието на генератора."""
        self._rng.setstate(state)
    
    def reset(self) -> None:
        """Връща генератора към началното състояние."""
        if self._original_state:
            self._rng.setstate(self._original_state)


class DeterministicTime:
    """Детерминистично време за тестове."""
    
    def __init__(self, fixed_time: Optional[float] = None):
        self._fixed_time = fixed_time
        self._offset = 0.0  # Offset за симулиране на време
    
    def time(self) -> float:
        """Връща текущото време (или фиксирано за тестове)."""
        if self._fixed_time is not None:
            return self._fixed_time + self._offset
        return time.time()
    
    def set_fixed_time(self, fixed_time: float) -> None:
        """Задава фиксирано време за тестове."""
        self._fixed_time = fixed_time
        self._offset = 0.0
    
    def advance(self, seconds: float) -> None:
        """Премества времето напред (за тестове)."""
        if self._fixed_time is not None:
            self._offset += seconds
    
    def reset(self) -> None:
        """Връща времето към началното състояние."""
        self._offset = 0.0


class DeterministicConfig:
    """Конфигурация за детерминистично изпълнение."""
    
    def __init__(
        self,
        random_seed: Optional[int] = None,
        fixed_time: Optional[float] = None,
        locale: Optional[str] = None,
    ):
        self.random_seed = random_seed
        self.fixed_time = fixed_time
        self.locale = locale or "C"  # По подразбиране C locale (детерминистичен)
        
        # Инициализиране на детерминистични компоненти
        self.random = DeterministicRandom(random_seed)
        self.time = DeterministicTime(fixed_time)
        
        # Задаване на locale ако е необходимо
        if locale:
            try:
                import locale as locale_module
                locale_module.setlocale(locale_module.LC_ALL, locale)
            except Exception:
                # Ако locale не може да се зададе, продължаваме с default
                pass
    
    def reset(self) -> None:
        """Връща всички компоненти към началното състояние."""
        if self.random_seed is not None:
            self.random.seed(self.random_seed)
        self.time.reset()

