"""
ЖАР C++ Core v2 Python Bridge

Мост между ЖАР и C++ core чрез ctypes.
Без промяна на ЖАР кода - използва се като native backend.
"""

from __future__ import annotations

import ctypes
import os
import sys
from pathlib import Path
from typing import Optional, Union
import logging

logger = logging.getLogger(__name__)

# Try to load the C++ core library
_CPP_CORE_LIB: Optional[ctypes.CDLL] = None
_CPP_CORE_LOADED = False


def _find_library() -> Optional[Path]:
    """Find libzhar_cpp_core.so/dylib/dll"""
    # Get project root: core/bridges/cpp_bridge.py -> core/bridges -> core -> project root
    current_file = Path(__file__).resolve()
    # Go up: cpp_bridge.py -> bridges -> core -> project root
    # But we need to find where 'zhar' directory is
    current = current_file.parent  # bridges
    while current.parent != current:  # Until we reach root
        # Check if this looks like project root (has core/, zpm/, etc.)
        if (current / "core" / "native" / "cpp").exists():
            base_dir = current / "core" / "native" / "cpp"
            break
        current = current.parent
    else:
        # Fallback: try relative to current file
        base_dir = current_file.parent.parent.parent / "native" / "cpp"

    # Common library names (including versioned)
    lib_names = [
        "libzhar_cpp_core.so.2.2.24",  # Latest versioned
        "libzhar_cpp_core.so.2.2.2",   # Older versioned
        "libzhar_cpp_core.so.2",       # Major version
        "libzhar_cpp_core.so",         # Unversioned
        "libzhar_cpp_core.dylib",      # macOS
        "zhar_cpp_core.dll",           # Windows
    ]

    # Check build directories
    search_paths = [
        base_dir / "build",
        base_dir / "build" / "Release",
        base_dir / "build" / "Debug",
        base_dir / "build-debug",
        base_dir / "build-Release",
        base_dir / "build-Debug",
        base_dir,
    ]

    for search_path in search_paths:
        for lib_name in lib_names:
            lib_path = search_path / lib_name
            if lib_path.exists() and lib_path.is_file():
                # Verify it's a valid library by checking for zhar_version symbol
                try:
                    test_lib = ctypes.CDLL(str(lib_path))
                    if hasattr(test_lib, 'zhar_version'):
                        return lib_path
                except (OSError, AttributeError):
                    continue

    # Also check system paths
    for lib_name in lib_names:
        try:
            # Try loading directly (will search system paths)
            test_lib = ctypes.CDLL(lib_name)
            if hasattr(test_lib, 'zhar_version'):
                return Path(lib_name)
        except (OSError, AttributeError):
            continue

    return None


def _load_cpp_core() -> bool:
    """Load the C++ core library"""
    global _CPP_CORE_LIB, _CPP_CORE_LOADED

    if _CPP_CORE_LOADED:
        return _CPP_CORE_LIB is not None

    lib_path = _find_library()
    if lib_path is None:
        logger.warning("libzhar_cpp_core not found - C++ backend unavailable")
        _CPP_CORE_LOADED = True
        return False

    try:
        if lib_path.is_absolute():
            _CPP_CORE_LIB = ctypes.CDLL(str(lib_path))
        else:
            _CPP_CORE_LIB = ctypes.CDLL(str(lib_path))

        # Setup function signatures
        _setup_function_signatures()

        # Verify it's our library
        try:
            version_func = _CPP_CORE_LIB.zhar_version
            version_func.restype = ctypes.c_char_p
            version = version_func()
            if version:
                version_str = (
                    version.decode('utf-8')
                    if isinstance(version, bytes)
                    else str(version)
                )
                logger.info(f"Loaded C++ core v2: {version_str}")
            else:
                logger.warning("C++ core library loaded but version() returned None")
                _CPP_CORE_LIB = None
                _CPP_CORE_LOADED = True
                return False
        except Exception as e:
            logger.warning(f"C++ core library loaded but version() failed: {e}")
            _CPP_CORE_LIB = None
            _CPP_CORE_LOADED = True
            return False

        _CPP_CORE_LOADED = True
        return True
    except OSError as e:
        logger.error(f"Failed to load C++ core: {e}")
        _CPP_CORE_LIB = None
        _CPP_CORE_LOADED = True
        return False


def _setup_function_signatures():
    """Setup ctypes function signatures for C ABI"""
    if _CPP_CORE_LIB is None:
        return

    # Version
    _CPP_CORE_LIB.zhar_version.argtypes = []
    _CPP_CORE_LIB.zhar_version.restype = ctypes.c_char_p

    # Vector sum i64
    _CPP_CORE_LIB.zhar_vector_sum_i64.argtypes = [
        ctypes.POINTER(ctypes.c_int64),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_sum_i64.restype = ctypes.c_int64

    # Vector sum f64
    _CPP_CORE_LIB.zhar_vector_sum_f64.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_sum_f64.restype = ctypes.c_double

    # Vector dot i64
    _CPP_CORE_LIB.zhar_vector_dot_i64.argtypes = [
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_dot_i64.restype = ctypes.c_int64

    # Vector dot f64
    _CPP_CORE_LIB.zhar_vector_dot_f64.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_dot_f64.restype = ctypes.c_double

    # Vector add i64 (in-place)
    _CPP_CORE_LIB.zhar_vector_add_i64.argtypes = [
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_add_i64.restype = ctypes.c_int

    # Vector add f64 (in-place)
    _CPP_CORE_LIB.zhar_vector_add_f64.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_add_f64.restype = ctypes.c_int

    # Vector add i64 (out-of-place)
    _CPP_CORE_LIB.zhar_vector_add_i64_out.argtypes = [
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.POINTER(ctypes.c_int64),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_add_i64_out.restype = ctypes.c_int

    # Vector add f64 (out-of-place)
    _CPP_CORE_LIB.zhar_vector_add_f64_out.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_size_t,
    ]
    _CPP_CORE_LIB.zhar_vector_add_f64_out.restype = ctypes.c_int


# Auto-load on import
_load_cpp_core()


# Public API
def is_available() -> bool:
    """Check if C++ core is available"""
    return _CPP_CORE_LIB is not None


def _get_lib() -> ctypes.CDLL:
    """Get the C++ core library, raises RuntimeError if not available"""
    if _CPP_CORE_LIB is None:
        raise RuntimeError("C++ core library is not available")
    return _CPP_CORE_LIB


def version() -> Optional[str]:
    """Get C++ core version"""
    if not is_available():
        return None
    try:
        lib = _get_lib()
        v = lib.zhar_version()
        if isinstance(v, bytes):
            return v.decode('utf-8')
        return str(v) if v is not None else None
    except Exception as e:
        logger.error(f"Failed to get version: {e}")
        return None


def vector_sum_i64(data: list[int]) -> Optional[int]:
    """Sum of int64 vector"""
    if not is_available():
        return None

    if not data:
        return 0

    lib = _get_lib()
    arr = (ctypes.c_int64 * len(data))(*data)
    result = lib.zhar_vector_sum_i64(arr, len(data))
    return int(result) if result is not None else None


def vector_sum_f64(data: list[float]) -> Optional[float]:
    """Sum of double vector"""
    if not is_available():
        return None

    if not data:
        return 0.0

    lib = _get_lib()
    arr = (ctypes.c_double * len(data))(*data)
    result = lib.zhar_vector_sum_f64(arr, len(data))
    return float(result) if result is not None else None


def vector_dot_i64(a: list[int], b: list[int]) -> Optional[int]:
    """Dot product of int64 vectors"""
    if not is_available():
        return None

    if len(a) != len(b):
        raise ValueError("Vectors must have same length")

    if not a:
        return 0

    lib = _get_lib()
    arr_a = (ctypes.c_int64 * len(a))(*a)
    arr_b = (ctypes.c_int64 * len(b))(*b)
    result = lib.zhar_vector_dot_i64(arr_a, arr_b, len(a))
    return int(result) if result is not None else None


def vector_dot_f64(a: list[float], b: list[float]) -> Optional[float]:
    """Dot product of double vectors"""
    if not is_available():
        return None

    if len(a) != len(b):
        raise ValueError("Vectors must have same length")

    if not a:
        return 0.0

    lib = _get_lib()
    arr_a = (ctypes.c_double * len(a))(*a)
    arr_b = (ctypes.c_double * len(b))(*b)
    result = lib.zhar_vector_dot_f64(arr_a, arr_b, len(a))
    return float(result) if result is not None else None


def vector_add_i64(
    a: list[int], b: list[int], in_place: bool = False
) -> Optional[list[int]]:
    """Add int64 vectors"""
    if not is_available():
        return None

    if len(a) != len(b):
        raise ValueError("Vectors must have same length")

    if not a:
        return []

    lib = _get_lib()
    if in_place:
        arr_a = (ctypes.c_int64 * len(a))(*a)
        arr_b = (ctypes.c_int64 * len(b))(*b)
        result = lib.zhar_vector_add_i64(arr_a, arr_b, len(a))
        if result != 0:
            raise RuntimeError("vector_add_i64 failed")
        return list(arr_a)
    else:
        arr_a = (ctypes.c_int64 * len(a))(*a)
        arr_b = (ctypes.c_int64 * len(b))(*b)
        arr_out = (ctypes.c_int64 * len(a))()
        result = lib.zhar_vector_add_i64_out(arr_a, arr_b, arr_out, len(a))
        if result != 0:
            raise RuntimeError("vector_add_i64_out failed")
        return list(arr_out)


def vector_add_f64(
    a: list[float], b: list[float], in_place: bool = False
) -> Optional[list[float]]:
    """Add double vectors"""
    if not is_available():
        return None

    if len(a) != len(b):
        raise ValueError("Vectors must have same length")

    if not a:
        return []

    lib = _get_lib()
    if in_place:
        arr_a = (ctypes.c_double * len(a))(*a)
        arr_b = (ctypes.c_double * len(b))(*b)
        result = lib.zhar_vector_add_f64(arr_a, arr_b, len(a))
        if result != 0:
            raise RuntimeError("vector_add_f64 failed")
        return list(arr_a)
    else:
        arr_a = (ctypes.c_double * len(a))(*a)
        arr_b = (ctypes.c_double * len(b))(*b)
        arr_out = (ctypes.c_double * len(a))()
        result = lib.zhar_vector_add_f64_out(arr_a, arr_b, arr_out, len(a))
        if result != 0:
            raise RuntimeError("vector_add_f64_out failed")
        return list(arr_out)


# NumPy integration (optional)
try:
    import numpy as np

    def vector_sum_i64_np(data: np.ndarray) -> Optional[int]:
        """Sum of int64 NumPy array"""
        if not is_available() or data.dtype != np.int64:
            return None
        lib = _get_lib()
        arr = data.ctypes.data_as(ctypes.POINTER(ctypes.c_int64))
        result = lib.zhar_vector_sum_i64(arr, data.size)
        return int(result) if result is not None else None

    def vector_sum_f64_np(data: np.ndarray) -> Optional[float]:
        """Sum of double NumPy array"""
        if not is_available() or data.dtype != np.float64:
            return None
        lib = _get_lib()
        arr = data.ctypes.data_as(ctypes.POINTER(ctypes.c_double))
        result = lib.zhar_vector_sum_f64(arr, data.size)
        return float(result) if result is not None else None

    def vector_dot_i64_np(a: np.ndarray, b: np.ndarray) -> Optional[int]:
        """Dot product of int64 NumPy arrays"""
        if not is_available() or a.dtype != np.int64 or b.dtype != np.int64:
            return None
        if a.shape != b.shape:
            raise ValueError("Arrays must have same shape")
        lib = _get_lib()
        arr_a = a.ctypes.data_as(ctypes.POINTER(ctypes.c_int64))
        arr_b = b.ctypes.data_as(ctypes.POINTER(ctypes.c_int64))
        result = lib.zhar_vector_dot_i64(arr_a, arr_b, a.size)
        return int(result) if result is not None else None

    def vector_dot_f64_np(a: np.ndarray, b: np.ndarray) -> Optional[float]:
        """Dot product of double NumPy arrays"""
        if not is_available() or a.dtype != np.float64 or b.dtype != np.float64:
            return None
        if a.shape != b.shape:
            raise ValueError("Arrays must have same shape")
        lib = _get_lib()
        arr_a = a.ctypes.data_as(ctypes.POINTER(ctypes.c_double))
        arr_b = b.ctypes.data_as(ctypes.POINTER(ctypes.c_double))
        result = lib.zhar_vector_dot_f64(arr_a, arr_b, a.size)
        return float(result) if result is not None else None

    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
