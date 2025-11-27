"""
Backend Result Types - v2 API за BackendCompiler

Този модул дефинира типове за резултати от компилация,
които позволяват по-ясна обработка на грешки и диагностика.

Част от backend-full-update (non-breaking).
"""

from dataclasses import dataclass, field
from typing import Any, Optional
from enum import Enum


class BackendErrorCode(Enum):
    """Кодове за грешки от backend компилатор."""
    
    # Общи грешки
    UNKNOWN = "unknown"
    INTERNAL = "internal_error"
    
    # IR грешки
    INVALID_IR = "invalid_ir"
    IR_VERSION_MISMATCH = "ir_version_mismatch"
    IR_SERIALIZATION_FAILED = "ir_serialization_failed"
    
    # Backend грешки
    RUST_BACKEND_UNAVAILABLE = "rust_backend_unavailable"
    AOT_COMPILATION_FAILED = "aot_compilation_failed"
    BYTECODE_GENERATION_FAILED = "bytecode_generation_failed"
    
    # Target грешки
    UNSUPPORTED_TARGET = "unsupported_target"
    INVALID_OUTPUT_PATH = "invalid_output_path"


class BackendError(Exception):
    """
    Изключение за грешки от backend компилатор.
    
    Attributes:
        code: Код на грешката
        message: Човешко-четимо съобщение
        details: Допълнителни детайли (traceback, context)
    """
    
    def __init__(
        self,
        message: str,
        code: BackendErrorCode = BackendErrorCode.UNKNOWN,
        details: Optional[dict] = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}
    
    def __str__(self) -> str:
        return f"[{self.code.value}] {self.message}"
    
    def __repr__(self) -> str:
        return f"BackendError(code={self.code!r}, message={self.message!r})"
    
    def to_dict(self) -> dict:
        """Конвертира грешката в dict за JSON сериализация."""
        return {
            "code": self.code.value,
            "message": self.message,
            "details": self.details,
        }


@dataclass
class Diagnostic:
    """Диагностично съобщение от компилатора."""
    
    level: str  # "error", "warning", "info", "hint"
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    file: Optional[str] = None
    suggestion: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Конвертира диагностиката в dict."""
        result = {"level": self.level, "message": self.message}
        if self.line is not None:
            result["line"] = self.line
        if self.column is not None:
            result["column"] = self.column
        if self.file is not None:
            result["file"] = self.file
        if self.suggestion is not None:
            result["suggestion"] = self.suggestion
        return result


@dataclass
class BackendResult:
    """
    Резултат от backend компилация (v2 API).
    
    Този тип предоставя по-структуриран начин за връщане
    на резултати от компилация, включително диагностика.
    
    Attributes:
        bytecode: Генериран байткод (ако target е VM)
        native_code: Генериран native код (ако target е AOT)
        error: Грешка, ако компилацията е неуспешна
        diagnostics: Списък с диагностики (warnings, hints)
        ir_version: Версия на използвания IR формат
        target: Използвана целева платформа
        duration_ms: Време за компилация в милисекунди
    """
    
    # Резултати
    bytecode: Optional[Any] = None
    native_code: Optional[bytes] = None
    
    # Грешки
    error: Optional[str] = None
    error_code: Optional[BackendErrorCode] = None
    
    # Диагностика
    diagnostics: list[Diagnostic] = field(default_factory=list)
    
    # Метаданни
    ir_version: str = "1"
    target: Optional[str] = None
    duration_ms: Optional[float] = None
    
    @property
    def success(self) -> bool:
        """Дали компилацията е успешна."""
        return self.error is None and (self.bytecode is not None or self.native_code is not None)
    
    @property
    def has_bytecode(self) -> bool:
        """Дали има генериран байткод."""
        return self.bytecode is not None
    
    @property
    def has_native_code(self) -> bool:
        """Дали има генериран native код."""
        return self.native_code is not None and len(self.native_code) > 0
    
    @property
    def has_warnings(self) -> bool:
        """Дали има предупреждения."""
        return any(d.level == "warning" for d in self.diagnostics)
    
    @property
    def warnings(self) -> list[Diagnostic]:
        """Връща само предупрежденията."""
        return [d for d in self.diagnostics if d.level == "warning"]
    
    def add_diagnostic(
        self,
        level: str,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        file: Optional[str] = None,
        suggestion: Optional[str] = None,
    ) -> None:
        """Добавя диагностика."""
        self.diagnostics.append(Diagnostic(
            level=level,
            message=message,
            line=line,
            column=column,
            file=file,
            suggestion=suggestion,
        ))
    
    def add_warning(self, message: str, **kwargs) -> None:
        """Добавя предупреждение."""
        self.add_diagnostic("warning", message, **kwargs)
    
    def add_hint(self, message: str, **kwargs) -> None:
        """Добавя hint."""
        self.add_diagnostic("hint", message, **kwargs)
    
    def to_dict(self) -> dict:
        """Конвертира резултата в dict за JSON сериализация."""
        result = {
            "success": self.success,
            "ir_version": self.ir_version,
        }
        
        if self.error:
            result["error"] = self.error
            if self.error_code:
                result["error_code"] = self.error_code.value
        
        if self.bytecode is not None:
            result["has_bytecode"] = True
        
        if self.native_code is not None:
            result["has_native_code"] = True
            result["native_code_size"] = len(self.native_code)
        
        if self.diagnostics:
            result["diagnostics"] = [d.to_dict() for d in self.diagnostics]
        
        if self.target:
            result["target"] = self.target
        
        if self.duration_ms is not None:
            result["duration_ms"] = self.duration_ms
        
        return result
    
    @classmethod
    def success_bytecode(cls, bytecode: Any, **kwargs) -> "BackendResult":
        """Създава успешен резултат с байткод."""
        return cls(bytecode=bytecode, **kwargs)
    
    @classmethod
    def success_native(cls, native_code: bytes, **kwargs) -> "BackendResult":
        """Създава успешен резултат с native код."""
        return cls(native_code=native_code, **kwargs)
    
    @classmethod
    def failure(
        cls,
        error: str,
        code: BackendErrorCode = BackendErrorCode.UNKNOWN,
        **kwargs,
    ) -> "BackendResult":
        """Създава неуспешен резултат."""
        return cls(error=error, error_code=code, **kwargs)
    
    def to_legacy_tuple(self) -> tuple[Any, Optional[bytes], Optional[str]]:
        """
        Конвертира към стария tuple формат за обратна съвместимост.
        
        Returns:
            Tuple от (bytecode, native_code, error_message)
        """
        return (self.bytecode, self.native_code, self.error)


# Удобни функции за създаване на резултати
def ok_bytecode(bytecode: Any, **kwargs) -> BackendResult:
    """Създава успешен резултат с байткод."""
    return BackendResult.success_bytecode(bytecode, **kwargs)


def ok_native(native_code: bytes, **kwargs) -> BackendResult:
    """Създава успешен резултат с native код."""
    return BackendResult.success_native(native_code, **kwargs)


def err(
    message: str,
    code: BackendErrorCode = BackendErrorCode.UNKNOWN,
    **kwargs,
) -> BackendResult:
    """Създава неуспешен резултат."""
    return BackendResult.failure(message, code, **kwargs)

