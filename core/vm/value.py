"""VM Value система с типови тагове за типова безопасност."""

from enum import Enum
from typing import Any, NamedTuple


class ValueKind(Enum):
    """Типови тагове за VM стойности."""
    INT = "int"
    FLOAT = "float"
    STRING = "string"
    BOOL = "bool"
    LIST = "list"
    MAP = "map"
    FUNCTION = "function"
    NIL = "nil"
    ITERATOR = "iterator"
    GENERATOR = "generator"
    BUILTIN = "builtin"


class Value(NamedTuple):
    """VM стойност с тип таг за типова безопасност."""
    kind: ValueKind
    data: Any
    
    def __repr__(self) -> str:
        return f"Value({self.kind.value}, {repr(self.data)})"
    
    def __str__(self) -> str:
        return str(self.data)
    
    @classmethod
    def from_python(cls, value: Any) -> "Value":
        """Конвертира Python стойност към Value."""
        if value is None:
            return cls(ValueKind.NIL, None)
        elif isinstance(value, bool):
            return cls(ValueKind.BOOL, value)
        elif isinstance(value, int):
            return cls(ValueKind.INT, value)
        elif isinstance(value, float):
            return cls(ValueKind.FLOAT, value)
        elif isinstance(value, str):
            return cls(ValueKind.STRING, value)
        elif isinstance(value, list):
            return cls(ValueKind.LIST, value)
        elif isinstance(value, dict):
            return cls(ValueKind.MAP, value)
        elif callable(value):
            # Проверка дали е функция или builtin
            if hasattr(value, "__code__") or hasattr(value, "code"):
                return cls(ValueKind.FUNCTION, value)
            else:
                return cls(ValueKind.BUILTIN, value)
        else:
            # За неизвестни типове, опитваме се да ги третираме като данни
            return cls(ValueKind.NIL, value)
    
    def to_python(self) -> Any:
        """Конвертира Value към Python стойност."""
        return self.data
    
    def is_numeric(self) -> bool:
        """Проверява дали стойността е числова (INT или FLOAT)."""
        return self.kind in (ValueKind.INT, ValueKind.FLOAT)
    
    def is_truthy(self) -> bool:
        """Проверява дали стойността е truthy."""
        if self.kind == ValueKind.NIL:
            return False
        elif self.kind == ValueKind.BOOL:
            return self.data
        elif self.kind == ValueKind.INT:
            return self.data != 0
        elif self.kind == ValueKind.FLOAT:
            return self.data != 0.0
        elif self.kind == ValueKind.STRING:
            return len(self.data) > 0
        elif self.kind == ValueKind.LIST:
            return len(self.data) > 0
        elif self.kind == ValueKind.MAP:
            return len(self.data) > 0
        else:
            return True  # Функции, builtins, etc. са truthy

