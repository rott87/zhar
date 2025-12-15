"""
ЖАР Go Core v2 Python Bridge

Мост между ЖАР и Go core чрез ctypes.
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

# Try to load the Go core library
_GO_CORE_LIB: Optional[ctypes.CDLL] = None
_GO_CORE_LOADED = False


def _find_library() -> Optional[Path]:
    """Find libzhar_go_kernels.so/dylib/dll"""
    # Get project root: core/bridges/go_bridge.py -> core/bridges -> core -> project root
    current_file = Path(__file__).resolve()
    # Go up: go_bridge.py -> bridges -> core -> project root
    current = current_file.parent  # bridges
    while current.parent != current:  # Until we reach root
        # Check if this looks like project root (has core/, zpm/, etc.)
        if (current / "core" / "native" / "go").exists():
            base_dir = current / "core" / "native" / "go"
            break
        current = current.parent
    else:
        # Fallback: try relative to current file
        base_dir = current_file.parent.parent.parent / "native" / "go"

    # Common library names
    lib_names = [
        "libzhar_go_kernels.so",      # Linux
        "libzhar_go_kernels.dylib",   # macOS
        "zhar_go_kernels.dll",        # Windows
    ]

    # Check base directory
    for lib_name in lib_names:
        lib_path = base_dir / lib_name
        if lib_path.exists() and lib_path.is_file():
            # Verify it's a valid library by checking for ZharGetVersion symbol
            try:
                test_lib = ctypes.CDLL(str(lib_path))
                if hasattr(test_lib, 'ZharGetVersion'):
                    return lib_path
            except (OSError, AttributeError):
                continue

    # Also check system paths
    for lib_name in lib_names:
        try:
            # Try loading directly (will search system paths)
            test_lib = ctypes.CDLL(lib_name)
            if hasattr(test_lib, 'ZharGetVersion'):
                return Path(lib_name)
        except (OSError, AttributeError):
            continue

    return None


def _load_go_core() -> bool:
    """Load the Go core library"""
    global _GO_CORE_LIB, _GO_CORE_LOADED

    if _GO_CORE_LOADED:
        return _GO_CORE_LIB is not None

    lib_path = _find_library()
    if lib_path is None:
        logger.warning("libzhar_go_kernels not found - Go backend unavailable")
        _GO_CORE_LOADED = True
        return False

    try:
        if lib_path.is_absolute():
            _GO_CORE_LIB = ctypes.CDLL(str(lib_path))
        else:
            _GO_CORE_LIB = ctypes.CDLL(str(lib_path))

        # Setup function signatures
        _setup_function_signatures()

        # Verify it's our library by checking version
        try:
            major = ctypes.c_int()
            minor = ctypes.c_int()
            patch = ctypes.c_int()
            status = _GO_CORE_LIB.ZharGetVersion(
                ctypes.byref(major), ctypes.byref(minor), ctypes.byref(patch)
            )
            if status == 0:
                version_str = f"{major.value}.{minor.value}.{patch.value}"
                logger.info(f"Loaded Go core v{version_str}")
            else:
                logger.warning("Go core library loaded but version() failed")
                _GO_CORE_LIB = None
                _GO_CORE_LOADED = True
                return False
        except Exception as e:
            logger.warning(f"Go core library loaded but version() failed: {e}")
            _GO_CORE_LIB = None
            _GO_CORE_LOADED = True
            return False

        _GO_CORE_LOADED = True
        return True
    except OSError as e:
        logger.error(f"Failed to load Go core: {e}")
        _GO_CORE_LIB = None
        _GO_CORE_LOADED = True
        return False


def _setup_function_signatures():
    """Setup ctypes function signatures for C ABI"""
    if _GO_CORE_LIB is None:
        return

    # Version
    _GO_CORE_LIB.ZharGetVersion.argtypes = [
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
    ]
    _GO_CORE_LIB.ZharGetVersion.restype = ctypes.c_int

    # Matmul F32
    if hasattr(_GO_CORE_LIB, 'ZharMatmulF32'):
        _GO_CORE_LIB.ZharMatmulF32.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
        ]
        _GO_CORE_LIB.ZharMatmulF32.restype = ctypes.c_int

    # ReLU F32
    if hasattr(_GO_CORE_LIB, 'ZharReluInplaceF32'):
        _GO_CORE_LIB.ZharReluInplaceF32.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
        ]
        _GO_CORE_LIB.ZharReluInplaceF32.restype = ctypes.c_int

    # Softmax F32
    if hasattr(_GO_CORE_LIB, 'ZharSoftmaxF32'):
        _GO_CORE_LIB.ZharSoftmaxF32.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
            ctypes.c_int,
        ]
        _GO_CORE_LIB.ZharSoftmaxF32.restype = ctypes.c_int

    # LayerNorm F32
    if hasattr(_GO_CORE_LIB, 'ZharLayerNormF32'):
        _GO_CORE_LIB.ZharLayerNormF32.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_float,
        ]
        _GO_CORE_LIB.ZharLayerNormF32.restype = ctypes.c_int

    # BatchMatmul F32
    if hasattr(_GO_CORE_LIB, 'ZharBatchMatmulF32'):
        _GO_CORE_LIB.ZharBatchMatmulF32.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
        ]
        _GO_CORE_LIB.ZharBatchMatmulF32.restype = ctypes.c_int

    # SetNumThreads
    if hasattr(_GO_CORE_LIB, 'ZharSetNumThreads'):
        _GO_CORE_LIB.ZharSetNumThreads.argtypes = [ctypes.c_int]
        _GO_CORE_LIB.ZharSetNumThreads.restype = ctypes.c_int

    # GetStatusString
    if hasattr(_GO_CORE_LIB, 'ZharGetStatusString'):
        _GO_CORE_LIB.ZharGetStatusString.argtypes = [ctypes.c_int]
        _GO_CORE_LIB.ZharGetStatusString.restype = ctypes.c_char_p


# Auto-load on import
_load_go_core()


# Public API
def is_available() -> bool:
    """Check if Go core is available"""
    return _GO_CORE_LIB is not None


def _get_lib() -> ctypes.CDLL:
    """Get the Go core library, raises RuntimeError if not available"""
    if _GO_CORE_LIB is None:
        raise RuntimeError("Go core library is not available")
    return _GO_CORE_LIB


def version() -> Optional[str]:
    """Get Go core version"""
    if not is_available():
        return None
    try:
        lib = _get_lib()
        major = ctypes.c_int()
        minor = ctypes.c_int()
        patch = ctypes.c_int()
        status = lib.ZharGetVersion(
            ctypes.byref(major), ctypes.byref(minor), ctypes.byref(patch)
        )
        if status == 0:
            return f"{major.value}.{minor.value}.{patch.value}"
        return None
    except Exception as e:
        logger.error(f"Failed to get version: {e}")
        return None


def get_info() -> dict:
    """Get Go backend information"""
    info = {
        "available": is_available(),
        "version": version(),
        "backend": "go",
    }
    return info

