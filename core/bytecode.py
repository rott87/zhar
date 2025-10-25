from dataclasses import dataclass
from typing import Any, List, Optional

# Инструкции за стекова VM
# Опкодове като стрингове за простота
#  - LOAD_CONST i
#  - LOAD_NAME i
#  - STORE_NAME i
#  - BINARY_ADD|SUB|MUL|DIV|MOD|POW
#  - COMPARE_OP op   (op in: ==,!=,<,<=,>,>=)
#  - UNARY_NOT
#  - JUMP target
#  - JUMP_IF_FALSE target
#  - CALL nargs
#  - RETURN
#  - PRINT
#  - MAKE_FUNCTION code_index, nargs

@dataclass
class Instruction:
    op: str
    arg: Optional[Any] = None

@dataclass
class Code:
    consts: List[Any]
    names: List[str]
    instrs: List[Instruction]
    argnames: Optional[List[str]] = None   # само за функции
    name: str = "<module>"
