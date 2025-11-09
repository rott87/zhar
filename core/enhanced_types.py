"""Enhanced Type Annotations for ЖАР Core Components.

This module provides enhanced type definitions and type safety improvements
for the ЖАР programming language implementation.
"""

from __future__ import annotations
from typing import Any, Protocol, TypeVar, Generic, runtime_checkable
from typing_extensions import TypeAlias
from abc import ABC, abstractmethod

# Generic type variables
T = TypeVar('T')
V = TypeVar('V')

# Core ЖАР value types
ZharValue: TypeAlias = int | float | str | bool | list[Any] | dict[str, Any] | None
ZharCallable: TypeAlias = "Function | BuiltinFunction"

# Protocol for ЖАР objects
@runtime_checkable  
class ZharObject(Protocol):
    """Protocol for objects in the ЖАР runtime."""
    
    def __str__(self) -> str: ...
    def __repr__(self) -> str: ...


@runtime_checkable
class ZharIterable(Protocol):
    """Protocol for iterable objects in ЖАР."""
    
    def __iter__(self) -> ZharIterator: ...


@runtime_checkable  
class ZharIterator(Protocol):
    """Protocol for iterator objects in ЖАР."""
    
    def __next__(self) -> ZharValue: ...
    def __iter__(self) -> ZharIterator: ...


# Enhanced Frame type with better type safety
class TypedFrame:
    """Type-safe frame implementation with enhanced annotations."""
    
    def __init__(
        self,
        code: Code,
        vm_globals: dict[str, ZharValue],
        vm_locals: dict[str, ZharValue] | None = None
    ) -> None:
        self.code = code
        self.globals = vm_globals
        self.locals = vm_locals or {}
        self.stack: list[ZharValue] = []
        self.ip: int = 0
    
    def push(self, value: ZharValue) -> None:
        """Push value onto stack with type safety."""
        self.stack.append(value)
    
    def pop(self) -> ZharValue:
        """Pop value from stack with bounds checking."""
        if not self.stack:
            raise RuntimeError("Cannot pop from empty stack")
        return self.stack.pop()
    
    def peek(self, offset: int = 0) -> ZharValue:
        """Peek at stack value with bounds checking."""
        if len(self.stack) <= offset:
            raise RuntimeError("Stack index out of bounds")
        return self.stack[-(offset + 1)]


# Enhanced instruction type with validation
class TypedInstruction:
    """Type-safe instruction with validation."""
    
    def __init__(self, op: str, arg: ZharValue = None) -> None:
        if not isinstance(op, str) or not op.strip():
            raise ValueError("Instruction opcode must be a non-empty string")
        self.op = op.strip()
        self.arg = arg
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TypedInstruction):
            return False
        return self.op == other.op and self.arg == other.arg
    
    def __repr__(self) -> str:
        if self.arg is None:
            return f"Instruction({self.op!r})"
        return f"Instruction({self.op!r}, {self.arg!r})"


# Type-safe VM interface
class TypeSafeVM(ABC):
    """Abstract base for type-safe VM implementations."""
    
    @abstractmethod
    def run(self, code: Code, globals_dict: dict[str, ZharValue] | None = None) -> ZharValue:
        """Execute code with type safety guarantees."""
        ...
    
    @abstractmethod
    def push_frame(self, frame: TypedFrame) -> None:
        """Push frame onto call stack."""
        ...
    
    @abstractmethod
    def pop_frame(self) -> TypedFrame:
        """Pop frame from call stack."""
        ...


# Error handling with enhanced type information
class TypedZharError(Exception):
    """Enhanced ЖАР error with type information."""
    
    def __init__(
        self,
        message: str,
        *,
        error_type: str = "runtime",
        expected_type: str | None = None,
        actual_type: str | None = None,
        context: dict[str, Any] | None = None
    ) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.expected_type = expected_type
        self.actual_type = actual_type
        self.context = context or {}
    
    def add_context(self, key: str, value: Any) -> None:
        """Add contextual information to error."""
        self.context[key] = value


# Import necessary types from core modules
from core.bytecode import Code, Instruction
from core.vm import Function

# Type aliases for backward compatibility
BuiltinFunction = Any  # Would be properly typed with actual builtin function protocol