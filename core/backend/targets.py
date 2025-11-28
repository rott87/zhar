"""
Целеви платформи за компилация.
"""

from enum import Enum
from typing import Optional


class TargetPlatform(Enum):
    """Целева платформа за компилация."""

    # VM targets
    VM_BYTECODE = "vm_bytecode"  # Байткод за ЖАР-VM

    # Native targets
    NATIVE_EXE = "native_exe"  # .exe файл (Windows)
    NATIVE_SO = "native_so"  # .so файл (Linux)
    NATIVE_DLL = "native_dll"  # .dll файл (Windows)
    NATIVE_DYLIB = "native_dylib"  # .dylib файл (macOS)

    # Generic native
    NATIVE = "native"  # Generic native код


class CompilationTarget:
    """Целева конфигурация за компилация."""

    def __init__(
        self,
        platform: TargetPlatform,
        optimize: bool = True,
        debug: bool = False,
        output_path: Optional[str] = None,
    ):
        """
        Инициализира целева конфигурация.

        Args:
            platform: Целева платформа
            optimize: Оптимизации включени
            debug: Debug информация включена
            output_path: Път за изходния файл
        """
        self.platform = platform
        self.optimize = optimize
        self.debug = debug
        self.output_path = output_path

    @classmethod
    def vm_bytecode(cls, optimize: bool = True) -> "CompilationTarget":
        """Създава цел за VM байткод."""
        return cls(TargetPlatform.VM_BYTECODE, optimize=optimize)

    @classmethod
    def native_exe(
        cls, output_path: Optional[str] = None, optimize: bool = True
    ) -> "CompilationTarget":
        """Създава цел за native .exe файл."""
        return cls(
            TargetPlatform.NATIVE_EXE, optimize=optimize, output_path=output_path
        )

    @classmethod
    def native_so(
        cls, output_path: Optional[str] = None, optimize: bool = True
    ) -> "CompilationTarget":
        """Създава цел за native .so файл."""
        return cls(TargetPlatform.NATIVE_SO, optimize=optimize, output_path=output_path)

    @classmethod
    def native_dll(
        cls, output_path: Optional[str] = None, optimize: bool = True
    ) -> "CompilationTarget":
        """Създава цел за native .dll файл."""
        return cls(
            TargetPlatform.NATIVE_DLL, optimize=optimize, output_path=output_path
        )
