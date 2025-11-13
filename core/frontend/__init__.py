"""
Фронтенд за ЖАР - парсер + typechecker → типизиран IR

Фронтендът е отговорен за:
- Парсиране на ЖАР код → AST
- Статична типова проверка → типизиран AST
- Генериране на типизиран IR
"""

from .compiler import FrontendCompiler, compile_to_typed_ir
from .typed_ir import TypedIR, TypedIRProgram

__all__ = [
    "FrontendCompiler",
    "compile_to_typed_ir",
    "TypedIR",
    "TypedIRProgram",
]

