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

# VM Invariants модул
try:
    from . import invariants
except ImportError:
    invariants = None  # type: ignore[assignment]

# Импортирай VM от рефакторирания файл
try:
    from ..vm_refactored import VM, Function
except ImportError:
    # Fallback към оригиналния VM
    from ..vm import VM, Function

__all__ = [
    "Frame",
    "BuiltinsRegistry",
    "VMProfiler",
    "VMImports",
    "RustBackend",
    "VM",
    "Function",
    "invariants",
]
