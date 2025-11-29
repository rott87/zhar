"""
ЖАР C++ Core v3 - Python Bindings

Safe wrapper над C ABI чрез ctypes
"""

import ctypes
import os
from typing import Optional, Tuple
from pathlib import Path

# Find library
_lib_path = None
for path in [
    Path(__file__).parent.parent / "build-debug" / "libzhar_core_v3.so",
    Path(__file__).parent.parent.parent / "build-debug" / "libzhar_core_v3.so",
    Path("/usr/local/lib/libzhar_core_v3.so"),
]:
    if path.exists():
        _lib_path = str(path)
        break

if _lib_path is None:
    raise RuntimeError("libzhar_core_v3.so not found")

_lib = ctypes.CDLL(_lib_path)


# C types
class ZharV3Error(ctypes.Structure):
    _fields_ = [
        ("code", ctypes.c_uint32),
        ("start_line", ctypes.c_uint32),
        ("start_col", ctypes.c_uint32),
        ("end_line", ctypes.c_uint32),
        ("end_col", ctypes.c_uint32),
        ("message", ctypes.c_char_p),
        ("note_count", ctypes.c_size_t),
        ("note_messages", ctypes.POINTER(ctypes.c_char_p)),
    ]


class ZharV3Result(ctypes.Structure):
    _fields_ = [
        ("success", ctypes.c_int),
        ("zir_program", ctypes.c_void_p),
        ("error", ZharV3Error),
    ]


# Function signatures
_lib.zhar_v3_compiler_create.argtypes = []
_lib.zhar_v3_compiler_create.restype = ctypes.c_void_p

_lib.zhar_v3_compiler_destroy.argtypes = [ctypes.c_void_p]
_lib.zhar_v3_compiler_destroy.restype = None

_lib.zhar_v3_compile_to_zir.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
_lib.zhar_v3_compile_to_zir.restype = ctypes.c_void_p

_lib.zhar_v3_result_destroy.argtypes = [ctypes.c_void_p]
_lib.zhar_v3_result_destroy.restype = None

_lib.zhar_v3_result_get.argtypes = [ctypes.c_void_p]
_lib.zhar_v3_result_get.restype = ZharV3Result

_lib.zhar_v3_zir_program_destroy.argtypes = [ctypes.c_void_p]
_lib.zhar_v3_zir_program_destroy.restype = None

_lib.zhar_v3_zir_execute.argtypes = [ctypes.c_void_p]
_lib.zhar_v3_zir_execute.restype = ctypes.c_int

_lib.zhar_v3_version.argtypes = []
_lib.zhar_v3_version.restype = ctypes.c_char_p


class Span:
    def __init__(self, start_line: int, start_col: int, end_line: int, end_col: int):
        self.start_line = start_line
        self.start_col = start_col
        self.end_line = end_line
        self.end_col = end_col

    def __str__(self):
        return f"{self.start_line}:{self.start_col}"


class CompileError(Exception):
    def __init__(self, code: int, message: str, span: Optional[Span] = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.span = span

    def __str__(self):
        if self.span:
            return f"Error {self.code}: {self.message} at {self.span}"
        return f"Error {self.code}: {self.message}"


class Compiler:
    def __init__(self):
        self.handle = _lib.zhar_v3_compiler_create()
        if not self.handle:
            raise RuntimeError("Failed to create compiler")

    def compile(self, source: str) -> "ZirProgram":
        """Compile source code to ZIR"""
        c_source = source.encode("utf-8")
        result_handle = _lib.zhar_v3_compile_to_zir(self.handle, c_source)

        if not result_handle:
            raise RuntimeError("Compilation failed")

        try:
            result = _lib.zhar_v3_result_get(result_handle)
            if result.success != 0:
                return ZirProgram(result.zir_program)
            else:
                error = result.error
                message = (
                    error.message.decode("utf-8") if error.message else "Unknown error"
                )
                span = Span(
                    error.start_line,
                    error.start_col,
                    error.end_line,
                    error.end_col,
                )
                raise CompileError(error.code, message, span)
        finally:
            _lib.zhar_v3_result_destroy(result_handle)

    def __del__(self):
        if hasattr(self, "handle") and self.handle:
            _lib.zhar_v3_compiler_destroy(self.handle)


class ZirProgram:
    def __init__(self, handle):
        self.handle = handle

    def execute(self) -> None:
        """Execute the ZIR program"""
        result = _lib.zhar_v3_zir_execute(self.handle)
        if result != 0:
            raise RuntimeError("Execution failed")

    def __del__(self):
        if hasattr(self, "handle") and self.handle:
            _lib.zhar_v3_zir_program_destroy(self.handle)


def version() -> str:
    """Get the v3 core version"""
    result: bytes = _lib.zhar_v3_version()
    return result.decode("utf-8")


# Example usage
if __name__ == "__main__":
    print(f"Zhar v3 version: {version()}")

    compiler = Compiler()
    try:
        program = compiler.compile("1 + 2")
        program.execute()
        print("Execution successful!")
    except CompileError as e:
        print(f"Compilation error: {e}")
