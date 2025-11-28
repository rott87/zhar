"""
Python bridge - Интеграция с Python библиотеки

Позволява импорт и използване на Python библиотеки като NumPy, pandas.
"""

import sys
from typing import Any, Optional, Dict, List
import importlib


class PythonBridge:
    """Bridge за интеграция с Python библиотеки"""

    def __init__(self):
        self.modules: Dict[str, Any] = {}
        self.initialized = False

    def инициализирай(self) -> bool:
        """Инициализира Python bridge"""
        if self.initialized:
            return True

        try:
            # Проверка дали Python е наличен
            self.initialized = True
            return True
        except Exception as e:
            print(f"Грешка при инициализация на Python bridge: {e}")
            return False

    def импортирай(self, module_name: str) -> Optional[Any]:
        """Импортира Python модул"""
        if not self.initialized:
            if not self.инициализирай():
                return None

        if module_name in self.modules:
            return self.modules[module_name]

        try:
            module = importlib.import_module(module_name)
            self.modules[module_name] = module
            return module
        except ImportError as e:
            print(f"Грешка при импорт на {module_name}: {e}")
            return None
        except Exception as e:
            print(f"Неочаквана грешка при импорт на {module_name}: {e}")
            return None

    def взимай_атрибут(self, module: Any, attr_name: str) -> Optional[Any]:
        """Взима атрибут от Python модул"""
        try:
            return getattr(module, attr_name)
        except AttributeError:
            return None

    def извикай(
        self, function: Any, args: Optional[List[Any]] = None, kwargs: Optional[Dict[str, Any]] = None
    ) -> Optional[Any]:
        """Извиква Python функция"""
        if args is None:
            args = []
        if kwargs is None:
            kwargs = {}

        try:
            if callable(function):
                return function(*args, **kwargs)
            else:
                return function
        except Exception as e:
            print(f"Грешка при извикване на функция: {e}")
            return None

    def към_низ(self, obj: Any) -> str:
        """Конвертира Python обект към низ"""
        return str(obj)

    def към_число(self, obj: Any) -> Optional[float]:
        """Конвертира Python обект към число"""
        try:
            return float(obj)
        except (ValueError, TypeError):
            return None

    def финализирай(self):
        """Финализира Python bridge"""
        self.modules.clear()
        self.initialized = False


# Глобален Python bridge
_global_bridge: Optional[PythonBridge] = None


def инициализирай() -> bool:
    """Инициализира глобален Python bridge"""
    global _global_bridge
    if _global_bridge is None:
        _global_bridge = PythonBridge()
    return _global_bridge.инициализирай()


def импортирай(module_name: str) -> Optional[Any]:
    """Импортира Python модул"""
    global _global_bridge
    if _global_bridge is None:
        инициализирай()
    assert _global_bridge is not None
    return _global_bridge.импортирай(module_name)


def взимай_атрибут(module: Any, attr_name: str) -> Optional[Any]:
    """Взима атрибут от Python модул"""
    global _global_bridge
    if _global_bridge is None:
        инициализирай()
    assert _global_bridge is not None
    return _global_bridge.взимай_атрибут(module, attr_name)


def извикай(
    function: Any, args: Optional[List[Any]] = None, kwargs: Optional[Dict[str, Any]] = None
) -> Optional[Any]:
    """Извиква Python функция"""
    global _global_bridge
    if _global_bridge is None:
        инициализирай()
    assert _global_bridge is not None
    return _global_bridge.извикай(function, args or [], kwargs or {})


# Примери за използване
def пример_numpy():
    """Пример за използване на NumPy"""
    numpy = импортирай("numpy")
    if numpy:
        array = взимай_атрибут(numpy, "array")
        if array:
            result = извикай(array, [[1, 2, 3], [4, 5, 6]])
            print(f"NumPy array: {result}")
            return result
    return None


def пример_pandas():
    """Пример за използване на pandas"""
    pandas = импортирай("pandas")
    if pandas:
        DataFrame = взимай_атрибут(pandas, "DataFrame")
        if DataFrame:
            data = {"име": ["Иван", "Мария"], "възраст": [25, 30]}
            df = извикай(DataFrame, [data])
            print(f"DataFrame: {df}")
            return df
    return None
