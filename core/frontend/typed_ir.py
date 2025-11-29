"""
Типизиран IR (Intermediate Representation) за ЖАР.

Типизираният IR съдържа типова информация за всички изрази и statements,
което позволява на бекенда да генерира оптимизиран код.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union
from enum import Enum

if TYPE_CHECKING:
    from ..bytecode import Code


class IRType(Enum):
    """Тип на IR инструкция."""

    # Stack operations
    PUSH_NUMBER = "PUSH_NUMBER"
    PUSH_STRING = "PUSH_STRING"
    PUSH_BOOLEAN = "PUSH_BOOLEAN"
    PUSH_NULL = "PUSH_NULL"

    # Variable operations
    LOAD_VAR = "LOAD_VAR"
    STORE_VAR = "STORE_VAR"
    LOAD_CONST = "LOAD_CONST"

    # Arithmetic
    ADD = "ADD"
    SUB = "SUB"
    MUL = "MUL"
    DIV = "DIV"
    MOD = "MOD"

    # Comparison
    EQ = "EQ"
    NE = "NE"
    LT = "LT"
    LE = "LE"
    GT = "GT"
    GE = "GE"

    # Logical
    AND = "AND"
    OR = "OR"
    NOT = "NOT"

    # Control flow
    JUMP = "JUMP"
    JUMP_IF_FALSE = "JUMP_IF_FALSE"
    JUMP_IF_TRUE = "JUMP_IF_TRUE"
    CALL = "CALL"
    RETURN = "RETURN"

    # Builtins
    PRINT = "PRINT"

    # Special
    HALT = "HALT"

    # Stack operations (за IR)
    POP_TOP = "POP_TOP"
    DUP_TOP = "DUP_TOP"

    # Additional operations
    GET_ITER = "GET_ITER"
    FOR_ITER = "FOR_ITER"
    BUILD_LIST = "BUILD_LIST"
    BUILD_DICT = "BUILD_DICT"
    UNARY_MINUS = "UNARY_MINUS"


@dataclass
class TypeAnnotation:
    """Типова анотация за IR инструкция."""

    type_name: str  # "число", "низ", "булев", "списък<число>", и т.н.
    is_const: bool = False  # Дали е compile-time константа
    is_generic: bool = False  # Дали е generic тип
    generic_params: List[str] = field(default_factory=list)  # Параметри на generic типа


@dataclass
class TypedIRInstruction:
    """Типизирана IR инструкция."""

    op: IRType
    arg: Optional[Any] = None
    type_info: Optional[TypeAnnotation] = None  # Типова информация за резултата
    source_line: Optional[int] = None  # За debugging


@dataclass
class TypedIRFunction:
    """Типизирана IR функция."""

    name: str
    params: List[tuple[str, TypeAnnotation]]  # (name, type)
    return_type: TypeAnnotation
    instructions: List[TypedIRInstruction]
    locals: Dict[str, TypeAnnotation] = field(
        default_factory=dict
    )  # Локални променливи
    constants: List[Any] = field(
        default_factory=list
    )  # Constants използвани в функцията
    names: List[str] = field(default_factory=list)  # Names използвани в функцията


@dataclass
class TypedIRProgram:
    """Типизирана IR програма."""

    main_chunk: List[TypedIRInstruction]
    functions: Dict[str, TypedIRFunction] = field(default_factory=dict)
    constants: List[Any] = field(default_factory=list)
    names: List[str] = field(default_factory=list)

    # Типова информация
    global_types: Dict[str, TypeAnnotation] = field(default_factory=dict)

    def serialize(self) -> Dict[str, Any]:
        """Сериализира типизирания IR за предаване на бекенда."""
        return {
            "main_chunk": [
                {
                    "op": instr.op.value,
                    "arg": instr.arg,
                    "type": instr.type_info.type_name if instr.type_info else None,
                    "line": instr.source_line,
                }
                for instr in self.main_chunk
            ],
            "functions": {
                name: {
                    "params": [(p[0], p[1].type_name) for p in func.params],
                    "return_type": func.return_type.type_name,
                    "instructions": [
                        {
                            "op": instr.op.value,
                            "arg": instr.arg,
                            "type": (
                                instr.type_info.type_name if instr.type_info else None
                            ),
                            "line": instr.source_line,
                        }
                        for instr in func.instructions
                    ],
                }
                for name, func in self.functions.items()
            },
            "constants": self.constants,
            "names": self.names,
            "global_types": {
                name: typ.type_name for name, typ in self.global_types.items()
            },
        }


@dataclass
class TypedIR:
    """Типизиран IR - основен клас."""

    program: TypedIRProgram

    def to_bytecode(self) -> "Code":
        """Конвертира типизирания IR към байткод за VM."""
        from ..bytecode import Code, Instruction

        # Първо компилирай всички функции в Code обекти
        function_codes = {}
        for func_name, func in self.program.functions.items():
            # Конвертирай функцията в байткод
            func_instructions: list[tuple[str, Any]] = []
            func_constants: list[Any] = []
            func_names: list[str] = []

            # Мапване на индекси от глобалните constants/names към локалните
            const_map: dict[int, int] = {}  # глобален индекс -> локален индекс
            name_map: dict[int, int] = {}  # глобален индекс -> локален индекс

            for ir_instr in func.instructions:
                op_map = {
                    IRType.PUSH_NUMBER: "LOAD_CONST",
                    IRType.PUSH_STRING: "LOAD_CONST",
                    IRType.PUSH_BOOLEAN: "LOAD_CONST",
                    IRType.LOAD_CONST: "LOAD_CONST",
                    IRType.LOAD_VAR: "LOAD_NAME",
                    IRType.STORE_VAR: "STORE_NAME",
                    IRType.ADD: "BINARY_ADD",
                    IRType.SUB: "BINARY_SUB",
                    IRType.MUL: "BINARY_MUL",
                    IRType.DIV: "BINARY_DIV",
                    IRType.MOD: "BINARY_MOD",
                    IRType.PRINT: "PRINT",
                    IRType.CALL: "CALL",
                    IRType.RETURN: "RETURN",
                    IRType.JUMP: "JUMP",
                    IRType.JUMP_IF_FALSE: "JUMP_IF_FALSE",
                    IRType.JUMP_IF_TRUE: "JUMP_IF_TRUE",
                }
                bytecode_op = op_map.get(ir_instr.op)
                if bytecode_op:
                    arg = ir_instr.arg
                    if bytecode_op == "LOAD_CONST":
                        # Мапвай константа
                        # arg може да е индекс в глобалните constants или директна стойност
                        if isinstance(arg, int):
                            # Това е индекс в глобалните constants
                            if arg < len(self.program.constants):
                                const_value = self.program.constants[arg]
                                # Проверяваме дали вече е в локалните constants
                                if const_value not in func_constants:
                                    const_map[arg] = len(func_constants)
                                    func_constants.append(const_value)
                                else:
                                    const_map[arg] = func_constants.index(const_value)
                                arg = const_map[arg]
                            else:
                                # Невалиден индекс - пропускаме
                                continue
                        else:
                            # Директна стойност - добави я в локалните constants
                            if arg not in func_constants:
                                func_constants.append(arg)
                            arg = func_constants.index(arg)
                    elif bytecode_op in ("LOAD_NAME", "STORE_NAME"):
                        # Мапвай име
                        if arg not in name_map:
                            # Вземи името от глобалните names
                            if isinstance(arg, int) and arg < len(self.program.names):
                                name_value = self.program.names[arg]
                                name_map[arg] = len(func_names)
                                func_names.append(name_value)
                            else:
                                # Директно име
                                name_map[arg] = len(func_names)  # type: ignore[index]
                                func_names.append(arg)  # type: ignore[arg-type]
                        arg = name_map[arg]  # type: ignore[index]

                    func_instructions.append(Instruction(bytecode_op, arg))  # type: ignore[arg-type]

            # Създай Code обект за функцията
            param_names = [p[0] for p in func.params]
            # Добави параметрите в names, ако не са вече там
            for param_name in param_names:
                if param_name not in func_names:
                    func_names.append(param_name)

            func_code = Code(
                consts=func_constants,
                names=func_names,
                instrs=func_instructions,  # type: ignore[arg-type]
                argnames=param_names,
                name=func_name,
            )
            function_codes[func_name] = func_code

        # Конвертирай типизираните инструкции към байткод
        instructions = []
        constants = list(self.program.constants)
        names = list(self.program.names)

        i = 0
        while i < len(self.program.main_chunk):
            ir_instr = self.program.main_chunk[i]

            # Проверяваме дали е функция placeholder (LOAD_CONST __FUNCTION__name)
            if (
                ir_instr.op == IRType.LOAD_CONST
                and isinstance(ir_instr.arg, str)
                and ir_instr.arg.startswith("__FUNCTION__")
            ):
                # Това е функция - генерирай MAKE_FUNCTION
                func_name = ir_instr.arg.replace("__FUNCTION__", "")
                if func_name in function_codes:
                    func_code = function_codes[func_name]
                    # Добави функцията в constants
                    func_const_idx = len(constants)
                    constants.append(func_code)
                    # Генерирай MAKE_FUNCTION
                    instructions.append(Instruction("MAKE_FUNCTION", func_const_idx))

                    # Проверяваме дали следващата инструкция е STORE_VAR за същата функция
                    if (
                        i + 1 < len(self.program.main_chunk)
                        and self.program.main_chunk[i + 1].op == IRType.STORE_VAR
                    ):
                        # Следващата инструкция е STORE_VAR - използваме нейния аргумент
                        store_instr = self.program.main_chunk[i + 1]
                        name_idx = store_instr.arg
                        # Уверете се, че името е в names списъка
                        if name_idx is not None and name_idx < len(self.program.names):
                            name = self.program.names[name_idx]
                            if name not in names:
                                names.append(name)
                            name_idx = names.index(name)
                        instructions.append(Instruction("STORE_NAME", name_idx))
                        i += 2  # Пропусни и двете инструкции (LOAD_CONST и STORE_VAR)
                        continue
                i += 1
                continue

            # Мапване от IRType към bytecode опкодове
            op_map = {
                IRType.PUSH_NUMBER: "LOAD_CONST",
                IRType.PUSH_STRING: "LOAD_CONST",
                IRType.PUSH_BOOLEAN: "LOAD_CONST",
                IRType.LOAD_CONST: "LOAD_CONST",
                IRType.LOAD_VAR: "LOAD_NAME",
                IRType.STORE_VAR: "STORE_NAME",
                IRType.ADD: "BINARY_ADD",
                IRType.SUB: "BINARY_SUB",
                IRType.MUL: "BINARY_MUL",
                IRType.DIV: "BINARY_DIV",
                IRType.MOD: "BINARY_MOD",
                IRType.PRINT: "PRINT",
                IRType.CALL: "CALL",
                IRType.RETURN: "RETURN",
                IRType.JUMP: "JUMP",
                IRType.JUMP_IF_FALSE: "JUMP_IF_FALSE",
                IRType.JUMP_IF_TRUE: "JUMP_IF_TRUE",
            }

            bytecode_op = op_map.get(ir_instr.op)
            if bytecode_op:
                instructions.append(Instruction(bytecode_op, ir_instr.arg))

            i += 1  # ВАЖНО: Инкрементирай i винаги, за да избегнеш безкраен цикъл

        return Code(
            consts=constants,
            names=names,
            instrs=instructions,
            argnames=None,
            name="<module>",
        )

    def to_native_code(self, target: str = "native") -> bytes:
        """
        Конвертира типизирания IR към native код (AOT компилация).

        Args:
            target: Целева платформа ("native", "exe", "so", "dll")

        Returns:
            Native код като bytes (за сега placeholder)
        """
        # TODO: Имплементирай AOT компилация чрез Rust ядро
        # За сега връщаме placeholder
        return b""
