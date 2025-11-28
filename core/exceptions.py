"""
ЖАР 1.8 - Професионална система за обработка на грешки
Модул за дефиниране и управление на всички типове грешки в Zhar
"""

import datetime
import sys
import traceback
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union


@dataclass
class ZharSourceLocation:
    """Позиция в изходния код"""

    file: str = "<unknown>"
    line: int = 0
    column: int = 0
    function: str = "<module>"

    def __str__(self) -> str:
        return f"{self.file}:{self.line}:{self.column} in {self.function}"


@dataclass
class ZharStackFrame:
    """Кадър в стека на извикванията"""

    location: ZharSourceLocation
    locals: Dict[str, Any] = field(default_factory=dict)
    code_snippet: str = ""

    def __str__(self) -> str:
        return f'  File "{self.location.file}", line {self.location.line}, in {self.location.function}\n    {self.code_snippet}'


class ZharException(Exception):
    """Базов клас за всички Zhar грешки"""

    def __init__(
        self,
        message: str = "",
        error_code: str = "E0001",
        location: Optional[ZharSourceLocation] = None,
        cause: Optional[Exception] = None,
        hints: Optional[List[str]] = None,
        context: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.location = location or ZharSourceLocation()
        self.cause = cause
        self.hints = hints or []
        self.context = context or {}
        self.stack_trace: List[ZharStackFrame] = []
        self.timestamp = datetime.datetime.now()

    def add_frame(self, frame: ZharStackFrame):
        """Добавя кадър към stack trace-а"""
        self.stack_trace.append(frame)

    def add_hint(self, hint: str):
        """Добавя съвет за решаване на проблема"""
        self.hints.append(hint)

    def get_error_report(self) -> str:
        """Генерира подробен доклад за грешката"""
        lines = [
            f"ЖАР Грешка [{self.error_code}]: {self.message}",
            f"Време: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Позиция: {self.location}",
            "",
        ]

        # Stack trace
        if self.stack_trace:
            lines.append("Stack trace (последно извикване на дъното):")
            for frame in reversed(self.stack_trace):
                lines.append(str(frame))
            lines.append("")

        # Причина
        if self.cause:
            lines.extend(
                [f"Причинена от: {type(self.cause).__name__}: {self.cause}", ""]
            )

        # Контекст
        if self.context:
            lines.append("Контекст:")
            for key, value in self.context.items():
                lines.append(f"  {key}: {repr(value)}")
            lines.append("")

        # Съвети
        if self.hints:
            lines.append("Възможни решения:")
            for hint in self.hints:
                lines.append(f"  • {hint}")
            lines.append("")

        return "\n".join(lines)

    def __str__(self) -> str:
        return self.get_error_report()


# Специализирани типове грешки


class ZharSyntaxError(ZharException):
    """Грешка в синтаксиса"""

    def __init__(self, message: str = "", **kwargs):
        super().__init__(message, error_code="E1001", **kwargs)


class ZharNameError(ZharException):
    """Неизвестно име/променлива"""

    def __init__(self, name: str = "", **kwargs):
        message = f"Неизвестно име: '{name}'" if name else "Неизвестно име"
        context = kwargs.get("context", {})
        context["variable_name"] = name
        kwargs["context"] = context
        super().__init__(message, error_code="E1002", **kwargs)


class ZharTypeError(ZharException):
    """Грешка в типа"""

    def __init__(
        self, message: str = "", expected_type: str = "", got_type: str = "", **kwargs
    ):
        if expected_type and got_type:
            message = f"Очакван тип '{expected_type}', получен '{got_type}'"
        context = kwargs.get("context", {})
        context.update({"expected_type": expected_type, "got_type": got_type})
        kwargs["context"] = context
        super().__init__(message, error_code="E1003", **kwargs)


class ZharValueError(ZharException):
    """Невалидна стойност"""

    def __init__(self, message: str = "", value: Any = None, **kwargs):
        context = kwargs.get("context", {})
        context["invalid_value"] = value
        kwargs["context"] = context
        super().__init__(message, error_code="E1004", **kwargs)


class ZharIndexError(ZharException):
    """Индекс извън границите"""

    def __init__(
        self, message: str = "", index: Any = None, bounds: Any = None, **kwargs
    ):
        if index is not None and bounds is not None:
            message = f"Индексът {index} извън границите [0, {bounds})"
        context = kwargs.get("context", {})
        context.update({"index": index, "bounds": bounds})
        kwargs["context"] = context
        super().__init__(message, error_code="E1005", **kwargs)


class ZharKeyError(ZharException):
    """Липсващ ключ в речник"""

    def __init__(self, message: str = "", key: Any = None, **kwargs):
        if key is not None:
            message = f"Ключът '{key}' не е намерен"
        context = kwargs.get("context", {})
        context["missing_key"] = key
        kwargs["context"] = context
        super().__init__(message, error_code="E1006", **kwargs)


class ZharFileError(ZharException):
    """Грешка при работа с файлове"""

    def __init__(
        self, message: str = "", path: str = "", operation: str = "", **kwargs
    ):
        if path and operation:
            message = f"Грешка при {operation} на файл '{path}': {message}"
        context = kwargs.get("context", {})
        context.update({"file_path": path, "operation": operation})
        kwargs["context"] = context
        super().__init__(message, error_code="E1007", **kwargs)


class ZharRuntimeError(ZharException):
    """Обща runtime грешка"""

    def __init__(self, message: str = "", **kwargs):
        super().__init__(message, error_code="E1008", **kwargs)


class ZharBridgeError(ZharException):
    """Грешка в bridge системата"""

    def __init__(self, message: str = "", bridge_type: str = "", **kwargs):
        context = kwargs.get("context", {})
        context["bridge_type"] = bridge_type
        kwargs["context"] = context
        super().__init__(message, error_code="E2001", **kwargs)


class ZharTimeoutError(ZharException):
    """Timeout при изпълнение"""

    def __init__(self, message: str = "", timeout: float = 0.0, **kwargs):
        context = kwargs.get("context", {})
        context["timeout"] = timeout
        kwargs["context"] = context
        super().__init__(message, error_code="E2002", **kwargs)


class ZharMemoryError(ZharException):
    """Недостиг на памет"""

    def __init__(self, message: str = "", **kwargs):
        super().__init__(message, error_code="E2003", **kwargs)


class ZharSecurityError(ZharException):
    """Нарушение на сигурността"""

    def __init__(self, message: str = "", **kwargs):
        super().__init__(message, error_code="S0001", **kwargs)


class ZharVmError(ZharException):
    """Грешка в VM (Virtual Machine) - stack overflow/underflow, frame errors, etc."""

    def __init__(
        self,
        message: str = "",
        error_type: str = "VMError",
        ip: Optional[int] = None,
        opcode: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(message, error_code="E0013", **kwargs)
        self.error_type = error_type  # StackOverflow, TypeMismatch, InvalidOpcode, etc.
        self.ip = ip  # Instruction pointer
        self.opcode = opcode  # Opcode на инструкцията
        if ip is not None:
            self.context["ip"] = ip
        if opcode is not None:
            self.context["opcode"] = opcode


# Подтипове на ZharVmError за различни VM грешки
class ZharStackOverflowError(ZharVmError):
    """Stack overflow грешка"""

    def __init__(self, message: str = "Stack overflow", **kwargs):
        super().__init__(message, error_type="StackOverflow", **kwargs)


class ZharStackUnderflowError(ZharVmError):
    """Stack underflow грешка"""

    def __init__(self, message: str = "Stack underflow", **kwargs):
        super().__init__(message, error_type="StackUnderflow", **kwargs)


class ZharTypeMismatchError(ZharVmError):
    """Type mismatch грешка"""

    def __init__(
        self,
        message: str = "Type mismatch",
        expected: Optional[str] = None,
        got: Optional[str] = None,
        **kwargs,
    ):
        if expected and got:
            message = f"{message}: очаквано {expected}, получено {got}"
        super().__init__(message, error_type="TypeMismatch", **kwargs)
        self.expected_type = expected
        self.got_type = got


class ZharInvalidOpcodeError(ZharVmError):
    """Invalid opcode грешка"""

    def __init__(
        self, message: str = "Invalid opcode", opcode: Optional[str] = None, **kwargs
    ):
        if opcode:
            message = f"{message}: {opcode}"
        super().__init__(message, error_type="InvalidOpcode", opcode=opcode, **kwargs)


class ZharStepLimitExceededError(ZharVmError):
    """Step limit exceeded грешка"""

    def __init__(
        self,
        message: str = "Step limit exceeded",
        steps: Optional[int] = None,
        limit: Optional[int] = None,
        **kwargs,
    ):
        if steps is not None and limit is not None:
            message = f"{message}: изпълнени {steps} стъпки, лимит {limit}"
        super().__init__(message, error_type="StepLimitExceeded", **kwargs)
        self.steps = steps
        self.limit = limit


class ZharCallStackOverflowError(ZharVmError):
    """Call stack overflow грешка"""

    def __init__(
        self,
        message: str = "Call stack overflow",
        depth: Optional[int] = None,
        limit: Optional[int] = None,
        **kwargs,
    ):
        if depth is not None and limit is not None:
            message = f"{message}: дълбочина {depth}, лимит {limit}"
        super().__init__(message, error_type="CallStackOverflow", **kwargs)
        self.depth = depth
        self.limit = limit


class ZharMemoryLimitExceededError(ZharVmError):
    """Memory limit exceeded грешка"""

    def __init__(
        self,
        message: str = "Memory limit exceeded",
        used: Optional[int] = None,
        limit: Optional[int] = None,
        **kwargs,
    ):
        if used is not None and limit is not None:
            message = f"{message}: използвано {used} байта, лимит {limit}"
        super().__init__(message, error_type="MemoryLimitExceeded", **kwargs)
        self.used_bytes = used
        self.limit_bytes = limit


class ZharDivisionByZeroError(ZharVmError):
    """Division by zero грешка"""

    def __init__(self, message: str = "Division by zero", **kwargs):
        super().__init__(message, error_type="DivisionByZero", **kwargs)


class ZharInvalidIPError(ZharVmError):
    """Invalid instruction pointer грешка"""

    def __init__(
        self,
        message: str = "Invalid instruction pointer",
        ip: Optional[int] = None,
        code_length: Optional[int] = None,
        **kwargs,
    ):
        if ip is not None and code_length is not None:
            message = f"{message}: IP={ip}, дължина на кода={code_length}"
        super().__init__(message, error_type="InvalidIP", ip=ip, **kwargs)
        self.code_length = code_length


# Factory функции за лесно създаване на грешки
def create_syntax_error(
    message: str, line: int = 0, column: int = 0, file: str = "<unknown>"
) -> ZharSyntaxError:
    """Създава синтактична грешка с позиция"""
    location = ZharSourceLocation(file=file, line=line, column=column)
    error = ZharSyntaxError(message, location=location)
    error.add_hint("Проверете синтаксиса на българските ключови думи")
    error.add_hint("Уверете се, че имате правилни отстъпи и правилно форматиране")
    return error


def create_name_error(
    name: str, available_names: List[str] | None = None
) -> ZharNameError:
    """Създава грешка за неизвестно име с предложения"""
    error = ZharNameError(name)
    if available_names:
        # Намери най-близки имена (прост Levenshtein distance)
        suggestions = []
        for avail in available_names[:5]:  # Само първите 5
            if abs(len(name) - len(avail)) <= 2:  # Приблизително равни дължини
                suggestions.append(avail)

        if suggestions:
            error.add_hint(f"Може би имахте предвид: {', '.join(suggestions)}")

    error.add_hint("Проверете правописа на променливата")
    error.add_hint("Уверете се, че променливата е дефинирана преди използване")
    return error


def create_type_error(expected: str, got: str, value: Any = None) -> ZharTypeError:
    """Създава грешка за неправилен тип"""
    error = ZharTypeError(expected_type=expected, got_type=got)
    if value is not None:
        error.context["actual_value"] = value

    error.add_hint(f"Конвертирайте стойността към {expected}")
    error.add_hint("Проверете типа на променливите преди операцията")
    return error


# Регистър на всички типове грешки
ERROR_TYPES = {
    "syntax": ZharSyntaxError,
    "name": ZharNameError,
    "type": ZharTypeError,
    "value": ZharValueError,
    "index": ZharIndexError,
    "key": ZharKeyError,
    "file": ZharFileError,
    "runtime": ZharRuntimeError,
    "bridge": ZharBridgeError,
    "timeout": ZharTimeoutError,
    "memory": ZharMemoryError,
    "security": ZharSecurityError,
}


def get_error_type(error_name: str) -> type:
    """Връща класа на грешката по име"""
    return ERROR_TYPES.get(error_name.lower(), ZharException)


class ErrorHandler:
    """Централен обработчик на грешки"""

    def __init__(self):
        self.error_history: List[ZharException] = []
        self.max_history = 100
        self.debug_mode = False

    def handle_error(self, error: ZharException, fatal: bool = True):
        """Обработва грешка"""
        # Запази в историята
        self.error_history.append(error)
        if len(self.error_history) > self.max_history:
            self.error_history.pop(0)

        # Покажи грешката
        if self.debug_mode:
            print(error.get_error_report(), file=sys.stderr)
        else:
            # Кратко съобщение
            print(f"Грешка: {error.message}", file=sys.stderr)
            if error.hints:
                print(f"Съвет: {error.hints[0]}", file=sys.stderr)

        if fatal:
            sys.exit(1)

    def enable_debug(self):
        """Включва debug режим"""
        self.debug_mode = True

    def get_last_errors(self, count: int = 5) -> List[ZharException]:
        """Връща последните N грешки"""
        return self.error_history[-count:]


# Глобален error handler
error_handler = ErrorHandler()
