"""
Оптимизиран VM за ЖАР - Runtime & VM ядро
==========================================

Този модул предоставя:
- Оптимизация на VM инструкции
- Поддръжка на типове, променливи, стек и памет
- Подготовка за паралелни нишки без GIL
- Разширени базови операции за числа, низове и логика
"""

from __future__ import annotations

import threading
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum

from .bytecode import Code, Instruction
from .vm_memory import (
    OptimizedStack,
    StringOperations,
    NumericOperations,
    LogicalOperations,
)
from .memory_optimizer import get_memory_optimizer


class ValueType(Enum):
    """Типове на стойности в VM."""

    NUMBER = "number"
    INTEGER = "integer"
    FLOAT = "float"
    STRING = "string"
    BOOLEAN = "boolean"
    LIST = "list"
    DICT = "dict"
    FUNCTION = "function"
    NONE = "none"
    UNKNOWN = "unknown"


@dataclass
class TypedValue:
    """Типизирана стойност с метаданни за оптимизация."""

    value: Any
    type: ValueType
    is_const: bool = False  # Дали е константа (compile-time известна)
    is_inlineable: bool = False  # Може ли да се inline-ва

    def __repr__(self) -> str:
        return f"TypedValue({self.value}, type={self.type.value})"


@dataclass
class OptimizedFrame:
    """Оптимизиран frame с type information."""

    code: Code
    ip: int = 0
    stack: OptimizedStack = field(default_factory=lambda: OptimizedStack(use_pool=True))
    locals: Dict[str, TypedValue] = field(default_factory=dict)
    globals: Dict[str, Any] = field(default_factory=dict)
    # Type cache за по-бърз достъп
    type_cache: Dict[int, ValueType] = field(default_factory=dict)
    # Thread-local данни
    thread_id: Optional[int] = None
    # Операции
    string_ops: StringOperations = field(default_factory=StringOperations)
    numeric_ops: NumericOperations = field(default_factory=NumericOperations)
    logical_ops: LogicalOperations = field(default_factory=LogicalOperations)


class InstructionOptimizer:
    """Оптимизатор на инструкции с type-aware оптимизации."""

    def __init__(self):
        self.optimization_stats = {
            "constant_folds": 0,
            "peephole_optimizations": 0,
            "type_specializations": 0,
        }

    def optimize_instruction_sequence(
        self, instructions: List[Instruction], consts: List[Any]
    ) -> List[Instruction]:
        """Оптимизира последователност от инструкции.

        Args:
            instructions: Списък от инструкции
            consts: Константи

        Returns:
            Оптимизиран списък от инструкции
        """
        optimized = []
        i = 0

        while i < len(instructions):
            # Peephole оптимизации - проверка на 2-3 инструкции напред
            optimized_instr = self._peephole_optimize(instructions, i, consts)

            if optimized_instr is not None:
                # Добавяме оптимизираната инструкция
                optimized.append(optimized_instr[0])
                i += optimized_instr[1]  # Пропускаме N инструкции
                self.optimization_stats["peephole_optimizations"] += 1
            else:
                # Няма оптимизация - добавяме оригиналната
                optimized.append(instructions[i])
                i += 1

        return optimized

    def _peephole_optimize(
        self, instructions: List[Instruction], start: int, consts: List[Any]
    ) -> Optional[Tuple[Instruction, int]]:
        """Peephole оптимизация на малък прозорец от инструкции.

        Args:
            instructions: Списък от инструкции
            start: Начален индекс
            consts: Константи

        Returns:
            Tuple от (оптимизирана инструкция, брой пропуснати инструкции) или None
        """
        if start >= len(instructions):
            return None

        # Pattern 1: LOAD_CONST 0, BINARY_ADD -> NOP (добавяне на 0)
        if (
            start + 2 < len(instructions)
            and instructions[start].op == "LOAD_CONST"
            and instructions[start].arg is not None
            and consts[instructions[start].arg] == 0
            and instructions[start + 1].op.startswith("LOAD_")
            and instructions[start + 2].op == "BINARY_ADD"
        ):
            # Запазваме само втората стойност
            return (instructions[start + 1], 3)

        # Pattern 2: LOAD_CONST 1, BINARY_MUL -> NOP (умножение по 1)
        if (
            start + 2 < len(instructions)
            and instructions[start].op == "LOAD_CONST"
            and instructions[start].arg is not None
            and consts[instructions[start].arg] == 1
            and instructions[start + 1].op.startswith("LOAD_")
            and instructions[start + 2].op == "BINARY_MUL"
        ):
            return (instructions[start + 1], 3)

        # Pattern 3: LOAD_CONST, LOAD_CONST, BINARY_OP -> LOAD_CONST (constant folding)
        if (
            start + 2 < len(instructions)
            and instructions[start].op == "LOAD_CONST"
            and instructions[start + 1].op == "LOAD_CONST"
            and instructions[start].arg is not None
            and instructions[start + 1].arg is not None
        ):

            const1 = consts[instructions[start].arg]
            const2 = consts[instructions[start + 1].arg]
            op = instructions[start + 2].op

            result = self._evaluate_constant_op(const1, const2, op)
            if result is not None:
                # Намираме или създаваме константа
                if result not in consts:
                    consts.append(result)
                const_idx = consts.index(result)
                self.optimization_stats["constant_folds"] += 1
                return (Instruction("LOAD_CONST", const_idx), 3)

        # Pattern 4: STORE_NAME, LOAD_NAME (същото име) -> DUP_TOP, STORE_NAME
        if (
            start + 1 < len(instructions)
            and instructions[start].op == "STORE_NAME"
            and instructions[start + 1].op == "LOAD_NAME"
            and instructions[start].arg == instructions[start + 1].arg
        ):
            # Можем да оптимизираме, но за сега пропускаме
            pass

        return None

    def _evaluate_constant_op(self, a: Any, b: Any, op: str) -> Optional[Any]:
        """Изчислява константна операция.

        Args:
            a: Първи операнд
            b: Втори операнд
            op: Операция

        Returns:
            Резултат или None ако не може да се изчисли
        """
        try:
            if op == "BINARY_ADD":
                return a + b
            elif op == "BINARY_SUB":
                return a - b
            elif op == "BINARY_MUL":
                return a * b
            elif op == "BINARY_DIV":
                if b != 0:
                    return a / b
            elif op == "BINARY_MOD":
                if b != 0:
                    return a % b
            elif op == "BINARY_POW":
                if (
                    isinstance(a, (int, float))
                    and isinstance(b, (int, float))
                    and abs(b) <= 100
                ):
                    return a**b
        except Exception:
            pass
        return None


class TypeAwareOperations:
    """Type-aware операции за по-бързо изпълнение."""

    @staticmethod
    def fast_add(a: TypedValue, b: TypedValue) -> TypedValue:
        """Бързо събиране с type specialization."""
        # Специализация по типове
        if a.type == ValueType.INTEGER and b.type == ValueType.INTEGER:
            return TypedValue(
                a.value + b.value, ValueType.INTEGER, is_const=a.is_const and b.is_const
            )
        elif a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
            ValueType.INTEGER,
            ValueType.FLOAT,
        ):
            result = float(a.value) + float(b.value)
            return TypedValue(
                result, ValueType.FLOAT, is_const=a.is_const and b.is_const
            )
        elif a.type == ValueType.STRING and b.type == ValueType.STRING:
            return TypedValue(
                a.value + b.value, ValueType.STRING, is_const=a.is_const and b.is_const
            )
        else:
            # Fallback към обща операция
            return TypedValue(a.value + b.value, ValueType.UNKNOWN)

    @staticmethod
    def fast_multiply(a: TypedValue, b: TypedValue) -> TypedValue:
        """Бързо умножение с type specialization."""
        if a.type == ValueType.INTEGER and b.type == ValueType.INTEGER:
            return TypedValue(
                a.value * b.value, ValueType.INTEGER, is_const=a.is_const and b.is_const
            )
        elif a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
            ValueType.INTEGER,
            ValueType.FLOAT,
        ):
            result = float(a.value) * float(b.value)
            return TypedValue(
                result, ValueType.FLOAT, is_const=a.is_const and b.is_const
            )
        elif a.type == ValueType.STRING and isinstance(b.value, int):
            # Низ * число = повторение
            return TypedValue(
                a.value * b.value, ValueType.STRING, is_const=a.is_const and b.is_const
            )
        elif isinstance(a.value, int) and b.type == ValueType.STRING:
            # Число * низ = повторение
            return TypedValue(
                a.value * b.value, ValueType.STRING, is_const=a.is_const and b.is_const
            )
        else:
            return TypedValue(a.value * b.value, ValueType.UNKNOWN)

    @staticmethod
    def fast_compare(a: TypedValue, b: TypedValue, op: str) -> TypedValue:
        """Бързо сравнение с type specialization."""
        # Специализация за числени типове
        if a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
            ValueType.INTEGER,
            ValueType.FLOAT,
        ):
            a_val = float(a.value)
            b_val = float(b.value)
            if op == "==":
                result = a_val == b_val
            elif op == "!=":
                result = a_val != b_val
            elif op == "<":
                result = a_val < b_val
            elif op == "<=":
                result = a_val <= b_val
            elif op == ">":
                result = a_val > b_val
            elif op == ">=":
                result = a_val >= b_val
            else:
                result = False
            return TypedValue(result, ValueType.BOOLEAN)

        # Общо сравнение
        if op == "==":
            result = a.value == b.value
        elif op == "!=":
            result = a.value != b.value
        else:
            # За други операции, конвертираме към числа ако е възможно
            try:
                a_val = float(a.value) if a.type != ValueType.STRING else None
                b_val = float(b.value) if b.type != ValueType.STRING else None
                if a_val is not None and b_val is not None:
                    if op == "<":
                        result = a_val < b_val
                    elif op == "<=":
                        result = a_val <= b_val
                    elif op == ">":
                        result = a_val > b_val
                    elif op == ">=":
                        result = a_val >= b_val
                    else:
                        result = False
                else:
                    result = False
            except (ValueError, TypeError):
                result = False

        return TypedValue(result, ValueType.BOOLEAN)


class ThreadSafeStack:
    """Thread-safe стек за паралелни нишки."""

    def __init__(self):
        self._stack: deque[TypedValue] = deque()
        self._lock = threading.RLock()  # Reentrant lock за nested calls

    def push(self, value: TypedValue) -> None:
        """Добавя стойност в стека."""
        with self._lock:
            self._stack.append(value)

    def pop(self) -> Optional[TypedValue]:
        """Премахва и връща стойност от стека."""
        with self._lock:
            if self._stack:
                return self._stack.pop()
            return None

    def peek(self, n: int = 0) -> Optional[TypedValue]:
        """Връща стойност от стека без да я премахва."""
        with self._lock:
            if len(self._stack) > n:
                return self._stack[-(n + 1)]
            return None

    def size(self) -> int:
        """Връща размера на стека."""
        with self._lock:
            return len(self._stack)

    def clear(self) -> None:
        """Изчиства стека."""
        with self._lock:
            self._stack.clear()


class OptimizedVM:
    """Оптимизиран VM с type-aware операции и thread-safe поддръжка."""

    def __init__(self):
        """Инициализира оптимизиран VM."""
        self.frames: List[OptimizedFrame] = []
        self.optimizer = InstructionOptimizer()
        self.type_ops = TypeAwareOperations()
        # Thread-local storage за паралелни нишки
        self._thread_local = threading.local()
        # Статистика
        self.stats = {
            "instructions_executed": 0,
            "optimizations_applied": 0,
            "type_specializations": 0,
        }

    def execute(self, code: Code) -> Any:
        """Изпълнява код с оптимизации.

        Args:
            code: Код за изпълнение

        Returns:
            Резултат от изпълнението
        """
        # Оптимизирай инструкциите
        optimized_instrs = self.optimizer.optimize_instruction_sequence(
            code.instrs, code.consts
        )
        self.stats["optimizations_applied"] += len(code.instrs) - len(optimized_instrs)

        # Създай оптимизиран код
        optimized_code = Code(
            consts=code.consts,
            names=code.names,
            instrs=optimized_instrs,
            argnames=code.argnames,
            name=code.name,
        )

        # Създай frame
        frame = OptimizedFrame(
            code=optimized_code,
            thread_id=threading.get_ident(),
        )
        frame.globals = {}

        self.frames.append(frame)

        try:
            result = self._execute_frame(frame)
            # Връщане на резултата (ако е TypedValue, извличаме стойността)
            if isinstance(result, TypedValue):
                return result.value
            return result
        finally:
            self.frames.pop()

    def _execute_frame(self, frame: OptimizedFrame) -> Any:
        """Изпълнява frame с оптимизирани операции."""
        instrs = frame.code.instrs
        consts = frame.code.consts
        names = frame.code.names

        while frame.ip < len(instrs):
            ins = instrs[frame.ip]
            frame.ip += 1
            op, arg = ins.op, ins.arg

            self.stats["instructions_executed"] += 1

            # RETURN операция
            if op == "RETURN":
                if frame.stack.size() > 0:
                    result = frame.stack.pop()
                    return result
                return None

            # Type-aware операции
            if op == "BINARY_ADD":
                b = frame.stack.pop()
                a = frame.stack.pop()
                # Специализация по типове
                if a.type == ValueType.STRING and b.type == ValueType.STRING:
                    result_value = frame.string_ops.fast_concat(a.value, b.value)
                    result = TypedValue(result_value, ValueType.STRING)
                elif a.type == ValueType.INTEGER and b.type == ValueType.INTEGER:
                    result_value = frame.numeric_ops.fast_add_int(a.value, b.value)
                    result = TypedValue(result_value, ValueType.INTEGER)
                elif a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
                    ValueType.INTEGER,
                    ValueType.FLOAT,
                ):
                    result_value = frame.numeric_ops.fast_add_float(
                        float(a.value), float(b.value)
                    )
                    result = TypedValue(result_value, ValueType.FLOAT)
                else:
                    result = self.type_ops.fast_add(a, b)
                frame.stack.push(result)
                self.stats["type_specializations"] += 1
                continue

            if op == "BINARY_MUL":
                b = frame.stack.pop()
                a = frame.stack.pop()
                # Специализация по типове
                if a.type == ValueType.INTEGER and b.type == ValueType.INTEGER:
                    result_value = frame.numeric_ops.fast_multiply_int(a.value, b.value)
                    result = TypedValue(result_value, ValueType.INTEGER)
                elif a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
                    ValueType.INTEGER,
                    ValueType.FLOAT,
                ):
                    result_value = frame.numeric_ops.fast_multiply_float(
                        float(a.value), float(b.value)
                    )
                    result = TypedValue(result_value, ValueType.FLOAT)
                elif a.type == ValueType.STRING and b.type == ValueType.INTEGER:
                    result_value = frame.string_ops.fast_repeat(a.value, b.value)
                    result = TypedValue(result_value, ValueType.STRING)
                elif a.type == ValueType.INTEGER and b.type == ValueType.STRING:
                    result_value = frame.string_ops.fast_repeat(b.value, a.value)
                    result = TypedValue(result_value, ValueType.STRING)
                else:
                    result = self.type_ops.fast_multiply(a, b)
                frame.stack.push(result)
                self.stats["type_specializations"] += 1
                continue

            if op == "COMPARE_OP":
                b = frame.stack.pop()
                a = frame.stack.pop()
                result = self.type_ops.fast_compare(a, b, arg or "==")
                frame.stack.push(result)
                self.stats["type_specializations"] += 1
                continue

            if op == "UNARY_NOT":
                a = frame.stack.pop()
                result_value = frame.logical_ops.fast_not(
                    frame.logical_ops.is_truthy(a.value)
                )
                result = TypedValue(result_value, ValueType.BOOLEAN)
                frame.stack.push(result)
                continue

            # Стандартни операции (fallback)
            if op == "LOAD_CONST":
                if arg is not None:
                    const_value = consts[arg]
                    # Определяне на тип
                    value_type = self._infer_type(const_value)
                    typed_value = TypedValue(const_value, value_type, is_const=True)
                    frame.stack.push(typed_value)
                continue

            if op == "LOAD_NAME":
                if arg is not None:
                    name = names[arg]
                    if name in frame.locals:
                        frame.stack.push(frame.locals[name])
                    elif name in frame.globals:
                        # Конвертираме към TypedValue
                        value = frame.globals[name]
                        value_type = self._infer_type(value)
                        frame.stack.push(TypedValue(value, value_type))
                    else:
                        raise NameError(f"Недефинирана променлива: {name}")
                continue

            if op == "STORE_NAME":
                if arg is not None:
                    name = names[arg]
                    value = frame.stack.pop()
                    frame.locals[name] = value
                continue

            if op == "BINARY_SUB":
                b = frame.stack.pop()
                a = frame.stack.pop()
                if a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
                    ValueType.INTEGER,
                    ValueType.FLOAT,
                ):
                    if a.type == ValueType.INTEGER and b.type == ValueType.INTEGER:
                        result_value = a.value - b.value
                        result = TypedValue(result_value, ValueType.INTEGER)
                    else:
                        result_value = float(a.value) - float(b.value)
                        result = TypedValue(result_value, ValueType.FLOAT)
                    frame.stack.push(result)
                    self.stats["type_specializations"] += 1
                else:
                    result = TypedValue(a.value - b.value, ValueType.UNKNOWN)
                    frame.stack.push(result)
                continue

            if op == "BINARY_DIV":
                b = frame.stack.pop()
                a = frame.stack.pop()
                if b.type in (ValueType.INTEGER, ValueType.FLOAT) and b.value == 0:
                    raise ZeroDivisionError("Деление на нула")
                if a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
                    ValueType.INTEGER,
                    ValueType.FLOAT,
                ):
                    result_value = float(a.value) / float(b.value)
                    result = TypedValue(result_value, ValueType.FLOAT)
                    frame.stack.push(result)
                    self.stats["type_specializations"] += 1
                else:
                    result = TypedValue(a.value / b.value, ValueType.UNKNOWN)
                    frame.stack.push(result)
                continue

            if op == "BINARY_MOD":
                b = frame.stack.pop()
                a = frame.stack.pop()
                if b.type in (ValueType.INTEGER, ValueType.FLOAT) and b.value == 0:
                    raise ZeroDivisionError("Модуло на нула")
                if a.type == ValueType.INTEGER and b.type == ValueType.INTEGER:
                    result_value = a.value % b.value
                    result = TypedValue(result_value, ValueType.INTEGER)
                elif a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
                    ValueType.INTEGER,
                    ValueType.FLOAT,
                ):
                    result_value = float(a.value) % float(b.value)
                    result = TypedValue(result_value, ValueType.FLOAT)
                else:
                    result = TypedValue(a.value % b.value, ValueType.UNKNOWN)
                frame.stack.push(result)
                self.stats["type_specializations"] += 1
                continue

            if op == "BINARY_POW":
                b = frame.stack.pop()
                a = frame.stack.pop()
                if a.type in (ValueType.INTEGER, ValueType.FLOAT) and b.type in (
                    ValueType.INTEGER,
                    ValueType.FLOAT,
                ):
                    result_value = frame.numeric_ops.fast_power(
                        float(a.value), float(b.value)
                    )
                    result = TypedValue(result_value, ValueType.FLOAT)
                    frame.stack.push(result)
                    self.stats["type_specializations"] += 1
                else:
                    result = TypedValue(a.value**b.value, ValueType.UNKNOWN)
                    frame.stack.push(result)
                continue

            if op == "JUMP":
                if arg is not None:
                    frame.ip = int(arg)
                continue

            if op == "JUMP_IF_FALSE":
                a = frame.stack.pop()
                if not frame.logical_ops.is_truthy(a.value):
                    if arg is not None:
                        frame.ip = int(arg)
                continue

            if op == "JUMP_IF_TRUE":
                a = frame.stack.pop()
                if frame.logical_ops.is_truthy(a.value):
                    if arg is not None:
                        frame.ip = int(arg)
                continue

            if op == "PRINT":
                value = frame.stack.pop()
                print(value.value)
                continue

            # Неподдържана операция - fallback към стандартния VM
            raise NotImplementedError(f"Неподдържана операция в оптимизиран VM: {op}")

    def _infer_type(self, value: Any) -> ValueType:
        """Инференцира тип на стойност.

        Args:
            value: Стойност за инференс

        Returns:
            Тип на стойността
        """
        if value is None:
            return ValueType.NONE
        elif isinstance(value, bool):
            return ValueType.BOOLEAN
        elif isinstance(value, int):
            return ValueType.INTEGER
        elif isinstance(value, float):
            return ValueType.FLOAT
        elif isinstance(value, str):
            return ValueType.STRING
        elif isinstance(value, list):
            return ValueType.LIST
        elif isinstance(value, dict):
            return ValueType.DICT
        elif callable(value):
            return ValueType.FUNCTION
        else:
            return ValueType.UNKNOWN
