"""
Бекенд за ЖАР - компилира типизиран IR → байткод или native код

Бекендът (Rust ядро) е отговорен за:
- Компилиране на типизиран IR → байткод за ЖАР-VM (бързо стартиране, REPL, скриптове)
- Компилиране на типизиран IR → native код (AOT) за .exe/.so/.dll (максимална скорост)

v2 API (backend-full-update):
- BackendResult - структуриран резултат от компилация
- BackendError - изключение за грешки
- compile_with_result() - нов метод с подробна информация
"""

from .compiler import BackendCompiler, compile_ir_to_bytecode, compile_ir_to_native
from .targets import CompilationTarget, TargetPlatform
from .result import (
    BackendResult,
    BackendError,
    BackendErrorCode,
    Diagnostic,
    ok_bytecode,
    ok_native,
    err,
)
from .utils import (
    serialize_ir,
    deserialize_ir,
    validate_ir_version,
    compute_ir_checksum,
    create_serialized_ir,
    get_target_extension,
    get_output_filename,
    is_rust_backend_available,
    get_backend_info,
    IR_VERSION,
    SerializedIR,
)

__all__ = [
    # Legacy API
    "BackendCompiler",
    "compile_ir_to_bytecode",
    "compile_ir_to_native",
    "CompilationTarget",
    "TargetPlatform",
    # v2 Result types
    "BackendResult",
    "BackendError",
    "BackendErrorCode",
    "Diagnostic",
    "ok_bytecode",
    "ok_native",
    "err",
    # v2 Utils
    "serialize_ir",
    "deserialize_ir",
    "validate_ir_version",
    "compute_ir_checksum",
    "create_serialized_ir",
    "get_target_extension",
    "get_output_filename",
    "is_rust_backend_available",
    "get_backend_info",
    "IR_VERSION",
    "SerializedIR",
]

