"""
Бекенд за ЖАР - компилира типизиран IR → байткод или native код

Бекендът (Rust ядро) е отговорен за:
- Компилиране на типизиран IR → байткод за ЖАР-VM (бързо стартиране, REPL, скриптове)
- Компилиране на типизиран IR → native код (AOT) за .exe/.so/.dll (максимална скорост)
"""

from .compiler import BackendCompiler, compile_ir_to_bytecode, compile_ir_to_native
from .targets import CompilationTarget, TargetPlatform

__all__ = [
    "BackendCompiler",
    "compile_ir_to_bytecode",
    "compile_ir_to_native",
    "CompilationTarget",
    "TargetPlatform",
]

