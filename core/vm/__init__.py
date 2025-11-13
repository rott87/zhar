"""VM подсистеми за ЖАР.

Този пакет съдържа модулна структура на VM компонентите:
- frame: Frame управление
- builtins: Builtin функции
- profiler: Профилиране и трасиране
- imports: Импорт система
- rust_backend: Rust backend интеграция
"""

from .frame import Frame
from .builtins import BuiltinsRegistry
from .profiler import VMProfiler
from .imports import VMImports
from .rust_backend import RustBackend

__all__ = [
    "Frame",
    "BuiltinsRegistry",
    "VMProfiler",
    "VMImports",
    "RustBackend",
]

