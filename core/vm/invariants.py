"""VM Инварианти - Проверки и Assertions.

Този модул съдържа функции за проверка на VM инварианти според спецификацията
в VM_INVARIANTS.md. Използва се в debug режим за пълна проверка и в release
режим за критични проверки.
"""

import os
from typing import Any

# Константи за лимити
MAX_STACK_SIZE = 10_000
MAX_CALL_STACK_DEPTH = 10_000

# Type tags
TYPE_INT = "int"
TYPE_FLOAT = "float"
TYPE_STR = "str"
TYPE_BOOL = "bool"
TYPE_LIST = "list"
TYPE_DICT = "dict"
TYPE_FUNCTION = "function"
TYPE_NONE = "None"
TYPE_BUILTIN = "builtin"
TYPE_ITERATOR = "iterator"
TYPE_GENERATOR = "generator"

# Проверка дали сме в debug режим
DEBUG_MODE = os.environ.get("ZHAR_VM_DEBUG", "0").lower() in ("1", "true", "yes")


def get_type_tag(value: Any) -> str:
    """Връща type tag за дадена стойност."""
    if value is None:
        return TYPE_NONE
    elif isinstance(value, bool):
        return TYPE_BOOL
    elif isinstance(value, int):
        return TYPE_INT
    elif isinstance(value, float):
        return TYPE_FLOAT
    elif isinstance(value, str):
        return TYPE_STR
    elif isinstance(value, list):
        return TYPE_LIST
    elif isinstance(value, dict):
        return TYPE_DICT
    elif callable(value):
        if hasattr(value, "__code__") or hasattr(value, "code"):
            return TYPE_FUNCTION
        else:
            return TYPE_BUILTIN
    else:
        return type(value).__name__


# ============================================================================
# Stack Инварианти
# ============================================================================


def assert_stack_non_negative(stack: list[Any], context: str = "") -> None:
    """Проверява че дължината на стека не е отрицателна (винаги трябва да е вярно)."""
    assert len(stack) >= 0, f"Stack length is negative! {context}"


def assert_stack_size_limit(
    stack: list[Any], max_size: int = MAX_STACK_SIZE, context: str = ""
) -> None:
    """Проверява че стека не надвишава максималния размер."""
    if len(stack) > max_size:
        raise RuntimeError(
            f"Stack overflow: достигнат максимален размер от {max_size} елемента. "
            f"Текущ размер: {len(stack)}. {context}"
        )


def assert_stack_has_enough_elements(
    stack: list[Any], required_count: int, operation: str = "", context: str = ""
) -> None:
    """Проверява че стека има достатъчно елементи за операция."""
    if len(stack) < required_count:
        raise RuntimeError(
            f"Stack underflow: операция '{operation}' изисква {required_count} елемента, "
            f"но стека има само {len(stack)}. {context}"
        )


def assert_stack_can_pop(
    stack: list[Any], count: int = 1, operation: str = "", context: str = ""
) -> None:
    """Проверява че може да се извадят N елемента от стека."""
    assert_stack_has_enough_elements(stack, count, operation or "POP", context)


def assert_stack_can_peek(
    stack: list[Any], offset: int, operation: str = "", context: str = ""
) -> None:
    """Проверява че може да се прочете елемент на даден offset от стека."""
    if offset >= len(stack):
        raise IndexError(
            f"Stack peek out of range: опит за достъп до offset {offset}, "
            f"но стека има само {len(stack)} елемента. {context}"
        )


# ============================================================================
# Call Stack Инварианти
# ============================================================================


def assert_call_stack_depth_limit(
    frames: list[Any], max_depth: int = MAX_CALL_STACK_DEPTH, context: str = ""
) -> None:
    """Проверява че call stack не надвишава максималната дълбочина."""
    if len(frames) > max_depth:
        raise RuntimeError(
            f"Call stack overflow: достигната максимална дълбочина от {max_depth} кадъра. "
            f"Текуща дълбочина: {len(frames)}. {context}"
        )


# ============================================================================
# Locals/Registers Инварианти
# ============================================================================


def assert_local_index_valid(
    index: int,
    locals_dict: dict[str, Any] | None = None,
    code_varnames: list[str] | None = None,
    operation: str = "",
    context: str = "",
) -> None:
    """Проверява че индексът за локална променлива е валиден."""
    if code_varnames is not None:
        if not (0 <= index < len(code_varnames)):
            raise IndexError(
                f"Invalid local index {index} for operation '{operation}': "
                f"очаква се индекс в диапазона [0, {len(code_varnames)}). {context}"
            )
    elif locals_dict is not None:
        # Ако нямаме code_varnames, проверяваме дали индексът съществува в locals
        # Това е по-слаба проверка, но все пак полезна
        pass  # Не можем да проверим индекс директно в dict


def assert_local_exists(
    name: str, locals_dict: dict[str, Any], operation: str = "", context: str = ""
) -> None:
    """Проверява че локална променлива съществува."""
    if name not in locals_dict:
        from ..exceptions import ZharRuntimeError

        raise ZharRuntimeError(
            f"Неопределена локална променлива '{name}' при операция '{operation}'. {context}"
        )


# ============================================================================
# Type Инварианти
# ============================================================================


def assert_type_match(
    value: Any,
    expected_types: tuple[type, ...] | type,
    operation: str = "",
    context: str = "",
) -> None:
    """Проверява че стойността е от очаквания тип."""
    if isinstance(expected_types, tuple):
        if not isinstance(value, expected_types):
            expected_names = [t.__name__ for t in expected_types]
            got_name = get_type_tag(value)
            from ..exceptions import ZharTypeError

            raise ZharTypeError(
                f"Очакван тип {expected_names} при операция '{operation}', "
                f"получен '{got_name}'. {context}"
            )
    else:
        if not isinstance(value, expected_types):
            from ..exceptions import ZharTypeError

            raise ZharTypeError(
                f"Очакван тип '{expected_types.__name__}' при операция '{operation}', "
                f"получен '{get_type_tag(value)}'. {context}"
            )


def assert_types_match_binary(
    left: Any,
    right: Any,
    allowed_combinations: list[tuple[str, str]],
    operation: str = "",
    context: str = "",
) -> None:
    """Проверява че двата операнда имат валидна комбинация от типове."""
    left_tag = get_type_tag(left)
    right_tag = get_type_tag(right)

    # Проверяваме дали комбинацията е позволена
    for allowed_left, allowed_right in allowed_combinations:
        if (left_tag == allowed_left or allowed_left == "*") and (
            right_tag == allowed_right or allowed_right == "*"
        ):
            return

    # Ако не сме намерили валидна комбинация
    from ..exceptions import ZharTypeError

    allowed_str = ", ".join([f"({l}, {r})" for l, r in allowed_combinations])
    raise ZharTypeError(
        f"Невалидна комбинация от типове при операция '{operation}': "
        f"получено ({left_tag}, {right_tag}). Позволени комбинации: {allowed_str}. {context}"
    )


def assert_callable(value: Any, operation: str = "", context: str = "") -> None:
    """Проверява че стойността е callable (функция, метод, builtin)."""
    if not callable(value):
        from ..exceptions import ZharTypeError

        raise ZharTypeError(
            f"Очаквана callable стойност при операция '{operation}', "
            f"получен тип '{get_type_tag(value)}'. {context}"
        )


# ============================================================================
# Instruction Pointer Инварианти
# ============================================================================


def assert_ip_in_bounds(ip: int, code_length: int, context: str = "") -> None:
    """Проверява че instruction pointer е в границите на кода."""
    if not (0 <= ip < code_length):
        raise IndexError(
            f"Instruction pointer out of bounds: IP={ip}, "
            f"code length={code_length}. {context}"
        )


def assert_valid_opcode(
    opcode: int, valid_opcodes: set[int] | dict[int, str], context: str = ""
) -> None:
    """Проверява че opcode е валиден."""
    if isinstance(valid_opcodes, dict):
        valid_set = set(valid_opcodes.keys())
    else:
        valid_set = valid_opcodes

    if opcode not in valid_set:
        raise ValueError(
            f"Invalid opcode {opcode}. Валидни opcodes: {sorted(valid_set)}. {context}"
        )


# ============================================================================
# Conditional Assertions (Debug vs Release)
# ============================================================================


def debug_assert(condition: bool, message: str, context: str = "") -> None:
    """Assert само в debug режим."""
    if DEBUG_MODE:
        assert condition, f"{message}. {context}"


def critical_assert(condition: bool, message: str, context: str = "") -> None:
    """Assert винаги (критична проверка)."""
    if not condition:
        raise AssertionError(f"{message}. {context}")


# ============================================================================
# Helper функции за контекст
# ============================================================================


def format_context(
    frame: Any = None, ip: int | None = None, operation: str = ""
) -> str:
    """Форматира контекстна информация за грешки."""
    parts = []
    if operation:
        parts.append(f"операция: {operation}")
    if frame is not None:
        if hasattr(frame, "source_file"):
            parts.append(f"файл: {frame.source_file}")
        if hasattr(frame, "current_line"):
            parts.append(f"ред: {frame.current_line}")
        if hasattr(frame, "code") and hasattr(frame.code, "name"):
            parts.append(f"функция: {frame.code.name}")
    if ip is not None:
        parts.append(f"IP: {ip}")
    return " | ".join(parts) if parts else ""
