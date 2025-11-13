"""
Типизиран IR (Intermediate Representation) за ЖАР.

Типизираният IR съдържа типова информация за всички изрази и statements,
което позволява на бекенда да генерира оптимизиран код.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union
from enum import Enum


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
    locals: Dict[str, TypeAnnotation] = field(default_factory=dict)  # Локални променливи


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
                            "type": instr.type_info.type_name if instr.type_info else None,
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
    
    def to_bytecode(self) -> "Code":  # type: ignore
        """Конвертира типизирания IR към байткод за VM."""
        from ..bytecode import Code, Instruction  # type: ignore
        
        # Конвертирай типизираните инструкции към байткод
        instructions = []
        for ir_instr in self.program.main_chunk:
            # Мапване от IRType към bytecode опкодове
            op_map = {
                IRType.PUSH_NUMBER: "LOAD_CONST",
                IRType.PUSH_STRING: "LOAD_CONST",
                IRType.PUSH_BOOLEAN: "LOAD_CONST",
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
        
        return Code(
            consts=self.program.constants,
            names=self.program.names,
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

