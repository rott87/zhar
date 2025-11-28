import logging
import os
from typing import TYPE_CHECKING, Any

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
        np = None

# Конфигуриране на logging за ЖАР runtime
logger = logging.getLogger("zhar.rt")
log_level = os.getenv("ZHAR_LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=getattr(logging, log_level, logging.INFO))

try:
    from core.native.ffi import BACKEND
    from core.native.ffi import matmul_f32 as _native_matmul
    from core.native.ffi import relu_inplace_f32 as _native_relu

    _HAVE_NATIVE = True
    logger.info("ЖАР Native backend зареден: %s", BACKEND)
except (ImportError, OSError, RuntimeError) as e:
    _HAVE_NATIVE = False
    BACKEND = "python"
    logger.info("ЖАР Native backend не е наличен, използва се Python fallback: %s", e)


class Kernels:
    """ЖАР Native Kernels - ускорени математически операции."""

    def __init__(self, workers: int | None = None):
        self.workers = workers
        self.backend = BACKEND

    def matmul(self, A: np.ndarray, B: np.ndarray) -> np.ndarray:
        """Матрично умножение с native ускорение."""
        if not HAS_NUMPY or np is None:
            raise RuntimeError("NumPy не е наличен. Инсталирайте с: pip install numpy")

        if _HAVE_NATIVE:
            return _native_matmul(A, B)
        # Python fallback
        A = np.asarray(A, dtype=np.float32)
        B = np.asarray(B, dtype=np.float32)
        return A @ B

    def relu(self, X: np.ndarray) -> np.ndarray:
        """ReLU активация с native ускорение."""
        if not HAS_NUMPY or np is None:
            raise RuntimeError("NumPy не е наличен. Инсталирайте с: pip install numpy")

        if _HAVE_NATIVE:
            return _native_relu(np.asarray(X, dtype=np.float32))
        # Python fallback
        X = np.asarray(X, dtype=np.float32)
        X[X < 0] = 0
        return X

    def info(self) -> dict[str, Any]:
        """Информация за текущия backend."""
        return {
            "backend": self.backend,
            "native_available": _HAVE_NATIVE,
            "workers": self.workers,
            "env_vars": {
                "ZHAR_NATIVE": os.getenv("ZHAR_NATIVE", "auto"),
                "OMP_NUM_THREADS": os.getenv("OMP_NUM_THREADS", "не е зададен"),
                "GOMAXPROCS": os.getenv("GOMAXPROCS", "не е зададен"),
            },
        }


# Глобален kernels instance
KERNELS_INSTANCE = Kernels()
