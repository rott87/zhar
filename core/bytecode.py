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
#  - BINARY_SUBSCR  (stack: obj index -> obj[index])
#  - SLICE_SUBSCR   (stack: obj start end step -> obj[start:end:step])
#  - BUILD_LIST count (stack: item1 item2 ... itemN -> [item1, item2, ..., itemN])
#  - BUILD_DICT count (stack: key1 val1 key2 val2 ... -> {key1: val1, key2: val2, ...})
#  - GET_ITER (stack: iterable -> iterator)
#  - FOR_ITER jump_target (stack: iterator -> iterator, next_value OR jump if done)
#  - DUP_TOP (stack: x -> x, x)
#  - POP_TOP (stack: x -> )


@dataclass
class Instruction:
    op: str
    arg: Optional[Any] = None


@dataclass
class Code:
    consts: List[Any]
    names: List[str]
    instrs: List[Instruction]
    argnames: Optional[List[str]] = None  # само за функции
    name: str = "<module>"
