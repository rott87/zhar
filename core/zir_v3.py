"""
Zhar Intermediate Representation v3 (ZIR v3)
============================================

Ново IR ядро за ЖАР компилатора, проектирано за:
- По-ясна структура и типизация
- Поддръжка на basic blocks и control flow
- Лесна интеграция със semantic анализа
- Подготовка за оптимизации и AOT компилация

Версия: 3.0.0-beta.1
Статус: Experimental (в разработка)

Автор: ЖАР Development Team
Дата: 2025-11-19
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ============================================================================
# 1.2. Типове за IR
# ============================================================================

class IRTypeKind(Enum):
    """Основни видове типове в IR."""
    
    ANY = "any"           # Неизвестен/Any тип (lenient режим)
    INT = "int"           # Цяло число
    FLOAT = "float"       # Реално число
    BOOL = "bool"         # Булева стойност
    STRING = "string"     # Низ
    VOID = "void"         # Липсваща стойност (за return без стойност)
    FUNCTION = "function" # Функция


@dataclass
class IRType:
    """Тип в IR системата."""
    
    kind: IRTypeKind
    # Бъдещи разширения:
    # - generic параметри
    # - структури/класове
    # - списъци/речници
    
    def __repr__(self) -> str:
        return f"IRType({self.kind.value})"
    
    def __str__(self) -> str:
        return self.kind.value


# ============================================================================
# 1.3. Опкодове и операнди
# ============================================================================

class IROpcode(Enum):
    """Опкодове за IR инструкции."""
    
    # Зареждане и запазване
    LOAD_CONST = "LOAD_CONST"           # Зарежда константа
    LOAD_GLOBAL = "LOAD_GLOBAL"         # Зарежда глобална променлива
    STORE_GLOBAL = "STORE_GLOBAL"       # Запазва глобална променлива
    LOAD_LOCAL = "LOAD_LOCAL"           # Зарежда локална променлива
    STORE_LOCAL = "STORE_LOCAL"         # Запазва локална променлива
    
    # Функции
    CALL = "CALL"                       # Извикване на функция
    RETURN = "RETURN"                   # Връщане от функция
    MAKE_FUNCTION = "MAKE_FUNCTION"     # Създаване на функция обект
    
    # Контролен поток
    JUMP = "JUMP"                       # Безусловен скок
    JUMP_IF_FALSE = "JUMP_IF_FALSE"    # Скок ако false
    JUMP_IF_TRUE = "JUMP_IF_TRUE"       # Скок ако true
    
    # Бинарни операции
    BINARY_ADD = "BINARY_ADD"           # Събиране
    BINARY_SUB = "BINARY_SUB"           # Изваждане
    BINARY_MUL = "BINARY_MUL"           # Умножение
    BINARY_DIV = "BINARY_DIV"           # Деление
    BINARY_MOD = "BINARY_MOD"           # Модуло
    
    # Сравнения
    COMPARE_EQ = "COMPARE_EQ"           # Равно (==)
    COMPARE_NE = "COMPARE_NE"           # Различно (!=)
    COMPARE_LT = "COMPARE_LT"           # По-малко (<)
    COMPARE_LE = "COMPARE_LE"           # По-малко или равно (<=)
    COMPARE_GT = "COMPARE_GT"           # По-голямо (>)
    COMPARE_GE = "COMPARE_GE"           # По-голямо или равно (>=)
    
    # Унарни операции
    UNARY_NOT = "UNARY_NOT"             # Логическо отрицание
    UNARY_NEG = "UNARY_NEG"             # Аритметично отрицание
    
    # Специални
    PRINT = "PRINT"                     # Печат (built-in)
    HALT = "HALT"                       # Край на изпълнение


@dataclass
class IROperand:
    """Операнд в IR инструкция."""
    
    kind: str  # "const", "local", "global", "func", "temp", "param"
    value: Any  # Стойността (константа, име, индекс, и т.н.)
    ir_type: IRType  # Типът на операнда
    
    def __repr__(self) -> str:
        return f"IROperand({self.kind}, {self.value!r}, {self.ir_type})"
    
    def __str__(self) -> str:
        if self.kind == "temp":
            return f"t{self.value}"
        elif self.kind == "local":
            return f"local[{self.value}]"
        elif self.kind == "global":
            return f"global[{self.value}]"
        else:
            return f"{self.kind}({self.value!r})"


# ============================================================================
# 1.4. Инструкции, блокове, функции, програма
# ============================================================================

@dataclass
class IRInstruction:
    """IR инструкция."""
    
    opcode: IROpcode
    args: List[IROperand] = field(default_factory=list)
    result: Optional[IROperand] = None
    debug_span: Optional[Tuple[int, int, int, int]] = None  # (start_line, start_col, end_line, end_col)
    
    def __repr__(self) -> str:
        args_str = ", ".join(str(arg) for arg in self.args)
        result_str = f" -> {self.result}" if self.result else ""
        return f"{self.opcode.value}({args_str}){result_str}"


@dataclass
class BasicBlockIR:
    """Basic block в IR (последователност от инструкции без скокове)."""
    
    name: str
    instructions: List[IRInstruction] = field(default_factory=list)
    
    def add(self, instr: IRInstruction) -> None:
        """Добавя инструкция към блока."""
        self.instructions.append(instr)
    
    def __repr__(self) -> str:
        return f"BasicBlockIR({self.name}, {len(self.instructions)} instrs)"


@dataclass
class ParamIR:
    """Параметър на функция."""
    
    name: str
    ir_type: IRType
    index: int  # Позиция в списъка с параметри (0-based)
    
    def __repr__(self) -> str:
        return f"ParamIR({self.name}: {self.ir_type}, idx={self.index})"


@dataclass
class LocalIR:
    """Локална променлива във функция."""
    
    name: str
    ir_type: IRType
    index: int  # Индекс в locals таблицата
    
    def __repr__(self) -> str:
        return f"LocalIR({self.name}: {self.ir_type}, idx={self.index})"


@dataclass
class FunctionIR:
    """Функция в IR."""
    
    name: str
    params: List[ParamIR] = field(default_factory=list)
    return_type: IRType = field(default_factory=lambda: IRType(IRTypeKind.VOID))
    locals: List[LocalIR] = field(default_factory=list)
    blocks: List[BasicBlockIR] = field(default_factory=list)
    entry_block: Optional[BasicBlockIR] = None
    is_exported: bool = False
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    def new_block(self, name: str) -> BasicBlockIR:
        """Създава нов basic block и го добавя към функцията."""
        block = BasicBlockIR(name)
        self.blocks.append(block)
        if self.entry_block is None:
            self.entry_block = block
        return block
    
    def __repr__(self) -> str:
        return f"FunctionIR({self.name}, {len(self.params)} params, {len(self.blocks)} blocks)"


@dataclass
class GlobalIR:
    """Глобална променлива в IR."""
    
    name: str
    initial_value: Any
    ir_type: IRType
    
    def __repr__(self) -> str:
        return f"GlobalIR({self.name}: {self.ir_type} = {self.initial_value!r})"


@dataclass
class ProgramIR:
    """Програма в IR формат."""
    
    functions: Dict[str, FunctionIR] = field(default_factory=dict)
    globals: Dict[str, GlobalIR] = field(default_factory=dict)
    entrypoint: Optional[str] = None  # Име на главната функция (обикновено "__main__")
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __repr__(self) -> str:
        return f"ProgramIR({len(self.functions)} functions, {len(self.globals)} globals)"
