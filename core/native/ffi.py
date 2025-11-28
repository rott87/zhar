"""ЖАР Native FFI - Стабилизирано API v2.1.0.
==========================================

Унифицирано API за C++ и Go backends с:
- Единни ZharStatus return codes
- Ясни error handling patterns
- Consistent interface across all functions
- Type safety и validation
"""

import ctypes
import logging
import os
from ctypes import POINTER, c_char_p, c_float, c_int
from enum import IntEnum
from typing import TYPE_CHECKING

# Условен import за NumPy
HAS_NUMPY = False
if TYPE_CHECKING:
    import numpy as np
    HAS_NUMPY = True
else:
    try:
        import numpy as np

        HAS_NUMPY = True
    except ImportError:
        HAS_NUMPY = False
        np = None  # type: ignore[assignment]

logger = logging.getLogger("zhar.ffi")


class ZharStatus(IntEnum):
    """Унифицирани status кодове за ЖАР native operations."""

    SUCCESS = 0
    ERROR_INVALID_ARGS = -1
    ERROR_NULL_POINTER = -2
    ERROR_DIMENSION_MISMATCH = -3
    ERROR_MEMORY_ALLOCATION = -4
    ERROR_BACKEND_NOT_AVAILABLE = -5
    ERROR_UNSUPPORTED_OPERATION = -6
    ERROR_RUNTIME_ERROR = -7


class ZharFFIException(Exception):
    """Изключение за FFI грешки."""

    def __init__(self, status: ZharStatus, message: str):
        self.status = status
        self.message = message
        super().__init__(f"ZharFFI Error {status.name}: {message}")


BASE_CPP = os.path.join(os.path.dirname(__file__), "cpp", "libzhar_cpp_kernels.so")
BASE_GO = os.path.join(os.path.dirname(__file__), "go", "libzhar_go_kernels.so")


def _load_backend() -> tuple[str | None, ctypes.CDLL | None]:
    """Зарежда най-подходящия backend с error handling."""
    pref = os.getenv("ZHAR_NATIVE", "auto")  # auto|cpp|go|off
    order = []

    if pref == "cpp":
        order = [BASE_CPP]
    elif pref == "go":
        order = [BASE_GO]
    elif pref == "off":
        logger.info("Native backend изключен със ZHAR_NATIVE=off")
        return None, None
    else:
        order = [BASE_CPP, BASE_GO]

    for p in order:
        try:
            lib = ctypes.CDLL(p)
            name = "cpp" if p.endswith("_cpp_kernels.so") else "go"
            logger.info("Заредени %s native backend от %s", name, p)
            return name, lib
        except OSError as e:
            logger.debug("Не може да зареди %s: %s", p, e)
            continue

    logger.warning("Няма налични native backends - използва се Python fallback")
    return None, None


def _check_status(status: int, operation: str) -> None:
    """Проверява ZharStatus и хвърля изключение при грешка."""
    if status != ZharStatus.SUCCESS:
        try:
            status_enum = ZharStatus(status)
            error_msg = f"{operation} failed with status {status_enum.name}"
        except ValueError:
            error_msg = f"{operation} failed with unknown status code {status}"

        # Опит да получим детайли за грешката от backend
        if LIB and hasattr(LIB, 'ZharGetStatusString'):
            try:
                error_details = LIB.ZharGetStatusString(status)
                if error_details:
                    error_msg += f": {error_details.decode('utf-8')}"
            except (AttributeError, OSError, UnicodeDecodeError):
                pass

        raise ZharFFIException(ZharStatus(status), error_msg)


BACKEND, LIB = _load_backend()

if LIB:
    try:
        # =============================================================================
        # Основни математически kernels
        # =============================================================================
        LIB.ZharMatmulF32.argtypes = [
            POINTER(c_float),
            POINTER(c_float),
            POINTER(c_float),
            c_int,
            c_int,
            c_int,
        ]
        LIB.ZharMatmulF32.restype = c_int  # ZharStatus

        LIB.ZharReluInplaceF32.argtypes = [POINTER(c_float), c_int]
        LIB.ZharReluInplaceF32.restype = c_int  # ZharStatus

        # =============================================================================
        # ML функции (нови в 2.1.0)
        # =============================================================================
        LIB.ZharSoftmaxF32.argtypes = [POINTER(c_float), POINTER(c_float), c_int, c_int]
        LIB.ZharSoftmaxF32.restype = c_int

        LIB.ZharLayerNormF32.argtypes = [
            POINTER(c_float),
            POINTER(c_float),
            POINTER(c_float),
            POINTER(c_float),
            c_int,
            c_int,
            c_float,
        ]
        LIB.ZharLayerNormF32.restype = c_int

        LIB.ZharBatchMatmulF32.argtypes = [
            POINTER(c_float),
            POINTER(c_float),
            POINTER(c_float),
            c_int,
            c_int,
            c_int,
            c_int,
        ]
        LIB.ZharBatchMatmulF32.restype = c_int

        # =============================================================================
        # Утилити и конфигурация
        # =============================================================================
        LIB.ZharGetVersion.argtypes = [POINTER(c_int), POINTER(c_int), POINTER(c_int)]
        LIB.ZharGetVersion.restype = c_int

        LIB.ZharSetNumThreads.argtypes = [c_int]
        LIB.ZharSetNumThreads.restype = c_int

        LIB.ZharGetStatusString.argtypes = [c_int]
        LIB.ZharGetStatusString.restype = c_char_p

        logger.info("ЖАР Native FFI API успешно инициализиран (%s backend)", BACKEND)

    except (AttributeError, OSError, ImportError) as e:
        logger.warning("Някои advanced функции не са налични: %s", e)
else:
    logger.info("ЖАР Native FFI работи в Python-only режим")


# =============================================================================
# Унифицирани Wrapper Functions със стандартизиран error handling
# =============================================================================


def matmul_f32(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Матрично умножение A @ B с error handling.

    Args:
        A: Input matrix 1 (M x K)
        B: Input matrix 2 (K x N)

    Returns:
        Result matrix (M x N)

    Raises:
        ZharFFIException: При native backend грешки
        ValueError: При невалидни размери
    """
    if not HAS_NUMPY or np is None:
        raise ZharFFIException(
            ZharStatus.ERROR_BACKEND_NOT_AVAILABLE,
            "NumPy не е наличен. Инсталирайте с: pip install numpy",
        )

    if not LIB:
        raise ZharFFIException(
            ZharStatus.ERROR_BACKEND_NOT_AVAILABLE, "Native backend не е наличен"
        )

    # Validation
    A = np.asarray(A, dtype=np.float32)
    B = np.asarray(B, dtype=np.float32)

    if A.ndim != 2 or B.ndim != 2:
        raise ValueError("Матриците трябва да са 2D")
    if A.shape[1] != B.shape[0]:
        raise ValueError(f"Несъвместими размери: {A.shape} @ {B.shape}")

    M, K = A.shape
    _, N = B.shape

    # Подготовка на резултата
    C = np.zeros((M, N), dtype=np.float32)

    # Native call със status проверка
    status = LIB.ZharMatmulF32(
        A.ctypes.data_as(POINTER(c_float)),
        B.ctypes.data_as(POINTER(c_float)),
        C.ctypes.data_as(POINTER(c_float)),
        M,
        K,
        N,
    )

    _check_status(status, f"matmul_f32({M}x{K} @ {K}x{N})")
    return C


def relu_inplace_f32(X: np.ndarray) -> np.ndarray:
    """ReLU активация in-place с error handling.

    Args:
        X: Input array

    Returns:
        Modified array (same instance)

    Raises:
        ZharFFIException: При native backend грешки
    """
    if not HAS_NUMPY or np is None:
        raise ZharFFIException(
            ZharStatus.ERROR_BACKEND_NOT_AVAILABLE,
            "NumPy не е наличен. Инсталирайте с: pip install numpy",
        )
    if not LIB:
        # Python fallback
        X = np.asarray(X, dtype=np.float32)
        X[X < 0] = 0
        return X

    X = np.asarray(X, dtype=np.float32)

    status = LIB.ZharReluInplaceF32(X.ctypes.data_as(POINTER(c_float)), X.size)

    _check_status(status, f"relu_inplace_f32(size={X.size})")
    return X


def softmax_f32(X: np.ndarray) -> np.ndarray:
    """Softmax функция със stability optimization.

    Args:
        X: Input array (batch_size, features) or (features,)

    Returns:
        Softmax probabilities
    """
    if not HAS_NUMPY or np is None:
        raise ZharFFIException(
            ZharStatus.ERROR_BACKEND_NOT_AVAILABLE,
            "NumPy не е наличен. Инсталирайте с: pip install numpy",
        )

    if not LIB or not hasattr(LIB, 'ZharSoftmaxF32'):
        # Python fallback
        X = np.asarray(X, dtype=np.float32)
        if X.ndim == 1:
            X_max = np.max(X)
            exp_x = np.exp(X - X_max)
            return exp_x / np.sum(exp_x)
        else:
            X_max = np.max(X, axis=-1, keepdims=True)
            exp_x = np.exp(X - X_max)
            return exp_x / np.sum(exp_x, axis=-1, keepdims=True)

    X = np.asarray(X, dtype=np.float32)
    if X.ndim == 1:
        X = X.reshape(1, -1)

    batch_size, features = X.shape
    Y = np.zeros_like(X)

    status = LIB.ZharSoftmaxF32(
        X.ctypes.data_as(POINTER(c_float)),
        Y.ctypes.data_as(POINTER(c_float)),
        batch_size,
        features,
    )

    _check_status(status, f"softmax_f32({batch_size}x{features})")
    return Y.squeeze() if Y.shape[0] == 1 else Y


def batch_matmul_f32(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Batch матрично умножение (batch_size, M, K) @ (batch_size, K, N).

    Args:
        A: Batch of matrices (batch_size, M, K)
        B: Batch of matrices (batch_size, K, N)

    Returns:
        Result batch (batch_size, M, N)

    Raises:
        ZharFFIException: При native backend грешки
        ValueError: При невалидни размери
    """
    if not HAS_NUMPY or np is None:
        raise ZharFFIException(
            ZharStatus.ERROR_BACKEND_NOT_AVAILABLE,
            "NumPy не е наличен. Инсталирайте с: pip install numpy",
        )
    if not LIB or not hasattr(LIB, 'ZharBatchMatmulF32'):
        # Python fallback
        return np.matmul(A, B)

    A = np.asarray(A, dtype=np.float32)
    B = np.asarray(B, dtype=np.float32)

    if A.ndim != 3 or B.ndim != 3:
        raise ValueError("Batch matmul изисква 3D тензори")
    if A.shape[0] != B.shape[0] or A.shape[2] != B.shape[1]:
        raise ValueError(f"Несъвместими batch размери: {A.shape} @ {B.shape}")

    batch_size, M, K = A.shape
    _, _, N = B.shape

    C = np.zeros((batch_size, M, N), dtype=np.float32)

    status = LIB.ZharBatchMatmulF32(
        A.ctypes.data_as(POINTER(c_float)),
        B.ctypes.data_as(POINTER(c_float)),
        C.ctypes.data_as(POINTER(c_float)),
        batch_size,
        M,
        K,
        N,
    )

    _check_status(
        status, f"batch_matmul_f32({batch_size}x{M}x{K} @ {batch_size}x{K}x{N})"
    )
    return C


def get_backend_info() -> dict[str, str | bool | list[str] | None]:
    """Информация за текущия backend.

    Returns:
        Dict със информация за backend
    """
    functions_list: list[str] = []
    info: dict[str, str | bool | list[str] | None] = {
        "backend": BACKEND or "python",
        "available": LIB is not None,
        "functions": functions_list,
        "version": None,
    }

    if LIB:
        # Проверка за налични функции
        basic_functions = ["ZharMatmulF32", "ZharReluInplaceF32"]
        ml_functions = ["ZharSoftmaxF32", "ZharLayerNormF32", "ZharBatchMatmulF32"]

        for func in basic_functions + ml_functions:
            if hasattr(LIB, func):
                functions_list.append(func)

        # Опит да получим версия
        if hasattr(LIB, "ZharGetVersion"):
            try:
                major = c_int()
                minor = c_int()
                patch = c_int()
                status = LIB.ZharGetVersion(
                    ctypes.byref(major), ctypes.byref(minor), ctypes.byref(patch)
                )
                if status == 0:
                    info["version"] = f"{major.value}.{minor.value}.{patch.value}"
            except (AttributeError, OSError, ValueError):
                pass

    return info


def configure_backend(num_threads: int | None = None) -> bool:
    """Конфигурира backend параметри.

    Args:
        num_threads: Брой нишки (None = автоматично)

    Returns:
        True при успех
    """
    if not LIB:
        return False

    if num_threads and hasattr(LIB, "ZharSetNumThreads"):
        try:
            status = LIB.ZharSetNumThreads(num_threads)
            _check_status(status, f"set_num_threads({num_threads})")
            logger.info("Конфигурирани %d нишки за native backend", num_threads)
        except ZharFFIException as e:
            logger.warning("Не може да конфигурира нишки: %s", e)
            return False

    return True


# Експортирани функции за обратна съвместимост
__all__ = [
    'BACKEND',
    'ZharFFIException',
    'ZharStatus',
    'batch_matmul_f32',
    'configure_backend',
    'get_backend_info',
    'matmul_f32',
    'relu_inplace_f32',
    'softmax_f32',
]
