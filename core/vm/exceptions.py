"""VM Exceptions за ЖАР Virtual Machine."""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any


@dataclass
class ZharSourceLocation:
    """Местоположение в изходния код."""
    
    file: str | None = None
    line: int | None = None
    column: int | None = None
    
    def __str__(self) -> str:
        parts = []
        if self.file:
            parts.append(self.file)
        if self.line is not None:
            parts.append(f"line {self.line}")
        if self.column is not None:
            parts.append(f"col {self.column}")
        return ":".join(parts) if parts else "<unknown>"


class ZharVmError(Exception):
    """Базов клас за VM грешки."""

    def __init__(self, message: str, *, code: str | None = None, details: dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.code = code or "VM_ERROR"
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            return f"[{self.code}] {self.message} - {self.details}"
        return f"[{self.code}] {self.message}"


class ZharStackOverflowError(ZharVmError):
    """Препълване на стека."""

    def __init__(self, message: str = "Stack overflow"):
        super().__init__(message, code="STACK_OVERFLOW")


class ZharMemoryError(ZharVmError):
    """Грешка при управление на паметта."""

    def __init__(self, message: str = "Memory limit exceeded"):
        super().__init__(message, code="MEMORY_ERROR")


class ZharTypeError(ZharVmError):
    """Грешка при типове."""

    def __init__(self, message: str, *, expected: str | None = None, got: str | None = None):
        details = {}
        if expected:
            details["expected"] = expected
        if got:
            details["got"] = got
        super().__init__(message, code="TYPE_ERROR", details=details)


class ZharRuntimeError(ZharVmError):
    """Грешка по време на изпълнение."""

    def __init__(self, message: str):
        super().__init__(message, code="RUNTIME_ERROR")


class ZharDivisionByZeroError(ZharVmError):
    """Деление на нула."""

    def __init__(self, message: str = "Division by zero"):
        super().__init__(message, code="DIVISION_BY_ZERO")


class ZharIndexError(ZharVmError):
    """Грешка при индексиране."""

    def __init__(self, message: str = "Index out of bounds"):
        super().__init__(message, code="INDEX_ERROR")


class ZharKeyError(ZharVmError):
    """Грешка при ключ в речник."""

    def __init__(self, key: str):
        super().__init__(f"Key not found: {key}", code="KEY_ERROR", details={"key": key})


class ZharAttributeError(ZharVmError):
    """Грешка при достъп до атрибут."""

    def __init__(self, obj_type: str, attr: str):
        super().__init__(
            f"'{obj_type}' has no attribute '{attr}'",
            code="ATTRIBUTE_ERROR",
            details={"type": obj_type, "attribute": attr},
        )


class ZharImportError(ZharVmError):
    """Грешка при импортиране на модул."""

    def __init__(self, module: str, reason: str | None = None):
        msg = f"Cannot import module '{module}'"
        if reason:
            msg += f": {reason}"
        super().__init__(msg, code="IMPORT_ERROR", details={"module": module})


class ZharSecurityError(ZharVmError):
    """Грешка при нарушение на сигурността."""

    def __init__(self, message: str, *, operation: str | None = None):
        details = {}
        if operation:
            details["operation"] = operation
        super().__init__(message, code="SECURITY_ERROR", details=details)


class ZharTimeoutError(ZharVmError):
    """Грешка при превишаване на времето за изпълнение."""

    def __init__(self, message: str = "Execution timeout"):
        super().__init__(message, code="TIMEOUT_ERROR")


class ZharStepLimitError(ZharVmError):
    """Превишен лимит на стъпки."""

    def __init__(self, limit: int):
        super().__init__(
            f"Step limit exceeded: {limit}",
            code="STEP_LIMIT_ERROR",
            details={"limit": limit},
        )

