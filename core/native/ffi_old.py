# -*- coding: utf-8 -*-
"""
ЖАР Native FFI - Стабилизирано API v2.1.0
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
from ctypes import POINTER, c_float, c_int, c_char_p, c_void_p
from typing import Optional, Tuple, Union

# Logger за FFI операции
ffi_logger = logging.getLogger("zhar.ffi_old")
ffi_logger.setLevel(getattr(logging, os.environ.get("ZHAR_FFI_LOG", "WARNING").upper()))
from enum import IntEnum
import logging

import numpy as np

logger = logging.getLogger("zhar.ffi")


class ZharStatus(IntEnum):
    """Унифицирани status кодове за ЖАР native operations"""
    SUCCESS = 0
    ERROR_INVALID_ARGS = -1
    ERROR_NULL_POINTER = -2
    ERROR_DIMENSION_MISMATCH = -3
    ERROR_MEMORY_ALLOCATION = -4
    ERROR_BACKEND_NOT_AVAILABLE = -5
    ERROR_UNSUPPORTED_OPERATION = -6
    ERROR_RUNTIME_ERROR = -7


class ZharFFIException(Exception):
    """Изключение за FFI грешки"""
    def __init__(self, status: ZharStatus, message: str):
        self.status = status
        self.message = message
        super().__init__(f"ZharFFI Error {status.name}: {message}")


BASE_CPP = os.path.join(os.path.dirname(__file__), "cpp", "libzhar_cpp_kernels.so")
BASE_GO = os.path.join(os.path.dirname(__file__), "go", "libzhar_go_kernels.so")


def _load_backend() -> Tuple[Optional[str], Optional[ctypes.CDLL]]:
    """
    Зарежда най-подходящия backend с error handling
    """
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
            logger.info(f"Заредени {name} native backend от {p}")
            return name, lib
        except OSError as e:
            logger.debug(f"Не може да зареди {p}: {e}")
            continue
            
    logger.warning("Няма налични native backends - използва се Python fallback")
    return None, None


def _check_status(status: int, operation: str) -> None:
    """Проверява ZharStatus и хвърля изключение при грешка"""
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
            except:
                pass
                
        raise ZharFFIException(ZharStatus(status), error_msg)


BACKEND, LIB = _load_backend()

if LIB:
    try:
        # =============================================================================
        # Основни математически kernels 
        # =============================================================================
        LIB.ZharMatmulF32.argtypes = [
            POINTER(c_float), POINTER(c_float), POINTER(c_float),
            c_int, c_int, c_int
        ]
        LIB.ZharMatmulF32.restype = c_int  # ZharStatus
        
        LIB.ZharReluInplaceF32.argtypes = [POINTER(c_float), c_int]
        LIB.ZharReluInplaceF32.restype = c_int  # ZharStatus
        
        # =============================================================================
        # ML функции (нови в 2.1.0)
        # =============================================================================
        LIB.ZharSoftmaxF32.argtypes = [
            POINTER(c_float), POINTER(c_float), c_int, c_int
        ]
        LIB.ZharSoftmaxF32.restype = c_int
        
        LIB.ZharLayerNormF32.argtypes = [
            POINTER(c_float), POINTER(c_float), POINTER(c_float),
            POINTER(c_float), c_int, c_int, c_float
        ]
        LIB.ZharLayerNormF32.restype = c_int
        
        LIB.ZharBatchMatmulF32.argtypes = [
            POINTER(c_float), POINTER(c_float), POINTER(c_float),
            c_int, c_int, c_int, c_int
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
        
        logger.info(f"ЖАР Native FFI API успешно инициализиран ({BACKEND} backend)")
        
    except Exception as e:
        logger.warning(f"Някои advanced функции не са налични: {e}")
else:
    logger.info("ЖАР Native FFI работи в Python-only режим")


# =============================================================================
# Унифицирани Wrapper Functions със стандартизиран error handling
# =============================================================================

def matmul_f32(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """
    Матрично умножение A @ B с error handling
    
    Args:
        A: Input matrix 1 (M x K)
        B: Input matrix 2 (K x N) 
        
    Returns:
        Result matrix (M x N)
        
    Raises:
        ZharFFIException: При native backend грешки
        ValueError: При невалидни размери
    """
    if not LIB:
        raise ZharFFIException(ZharStatus.ERROR_BACKEND_NOT_AVAILABLE, 
                             "Native backend не е наличен")
    
    # Validation
    A = np.asarray(A, dtype=np.float32)
    B = np.asarray(B, dtype=np.float32)
    
    if A.ndim != 2 or B.ndim != 2:
        raise ValueError("Матриците трябва да са 2D")
    if A.shape[1] != B.shape[0]:
        raise ValueError(f"Несъвместими размери: {A.shape} @ {B.shape}")
    
    M, K = A.shape
    K2, N = B.shape
    
    # Подготовка на резултата
    C = np.zeros((M, N), dtype=np.float32)
    
    # Native call със status проверка
    status = LIB.ZharMatmulF32(
        A.ctypes.data_as(POINTER(c_float)),
        B.ctypes.data_as(POINTER(c_float)), 
        C.ctypes.data_as(POINTER(c_float)),
        M, K, N
    )
    
    _check_status(status, f"matmul_f32({M}x{K} @ {K}x{N})")
    return C


def relu_inplace_f32(X: np.ndarray) -> np.ndarray:
    """
    ReLU активация in-place с error handling
    
    Args:
        X: Input array
        
    Returns:
        Modified array (same instance)
        
    Raises:
        ZharFFIException: При native backend грешки
    """
    if not LIB:
        # Python fallback
        X = np.asarray(X, dtype=np.float32)
        X[X < 0] = 0
        return X
    
    X = np.asarray(X, dtype=np.float32)
    
    status = LIB.ZharReluInplaceF32(
        X.ctypes.data_as(POINTER(c_float)),
        X.size
    )
    
    _check_status(status, f"relu_inplace_f32(size={X.size})")
    return X
        
        LIB.ZharListAcceleration.argtypes = [
            POINTER(ctypes.c_void_p), c_int, POINTER(ctypes.c_void_p)
        ]
        LIB.ZharListAcceleration.restype = c_int
        
        LIB.ZharVMOpcodeAccel.argtypes = [
            ctypes.c_void_p, c_int, ctypes.c_void_p
        ]
        LIB.ZharVMOpcodeAccel.restype = c_int
        
        # Performance profiling functions
        LIB.ZharPerfBegin.argtypes = []
        LIB.ZharPerfEnd.argtypes = [ctypes.c_char_p]
        LIB.ZharGetPerfStats.argtypes = [ctypes.c_char_p]
        LIB.ZharGetPerfStats.restype = ctypes.c_double
        
        # VM Memory integration functions
        LIB.ZharInitVMMemoryIntegration.argtypes = [ctypes.c_size_t]
        LIB.ZharNotifyGCCycle.argtypes = []
        
    except AttributeError as e:
        ffi_logger.warning(f"Some advanced functions not available: {e}")
    
    # по избор за go backend:
    try:
        LIB.ZharSetProcs.argtypes = [c_int]
        procs = int(os.getenv("ZHAR_WORKERS", "0"))
        if procs > 0:
            LIB.ZharSetProcs(procs)
    except AttributeError:
        pass


def matmul_f32(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    A = np.ascontiguousarray(A, dtype=np.float32)
    B = np.ascontiguousarray(B, dtype=np.float32)
    M, K = A.shape
    K2, N = B.shape
    if K != K2:
        raise ValueError("несъвместими размери")
    C = np.empty((M, N), dtype=np.float32)
    if LIB:
        status = LIB.ZharMatmulF32(
            A.ctypes.data_as(POINTER(c_float)),
            B.ctypes.data_as(POINTER(c_float)),
            C.ctypes.data_as(POINTER(c_float)),
            M,
            K,
            N,
        )
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharMatmulF32 failed: {error_msg}")
        return C
    return A @ B


def relu_inplace_f32(X: np.ndarray) -> np.ndarray:
    X = np.ascontiguousarray(X, dtype=np.float32)
    if LIB:
        status = LIB.ZharReluInplaceF32(X.ctypes.data_as(POINTER(c_float)), X.size)
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharReluInplaceF32 failed: {error_msg}")
        return X
    X[X < 0] = 0
    return X


# Нови разширени функции
def softmax_f32(X: np.ndarray) -> np.ndarray:
    """Softmax активация по последната ос"""
    X = np.ascontiguousarray(X, dtype=np.float32)
    if X.ndim == 1:
        X = X.reshape(1, -1)
    batch_size, features = X.shape
    output = np.empty_like(X)
    
    if LIB and hasattr(LIB, 'ZharSoftmaxF32'):
        status = LIB.ZharSoftmaxF32(
            X.ctypes.data_as(POINTER(c_float)),
            output.ctypes.data_as(POINTER(c_float)),
            batch_size,
            features
        )
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharSoftmaxF32 failed: {error_msg}")
        return output.squeeze() if X.ndim == 1 else output
    
    # Fallback към NumPy
    max_vals = np.max(X, axis=-1, keepdims=True)
    exp_x = np.exp(X - max_vals)
    return exp_x / np.sum(exp_x, axis=-1, keepdims=True)


def layer_norm_f32(X: np.ndarray, gamma: Optional[np.ndarray] = None, 
                   beta: Optional[np.ndarray] = None, eps: float = 1e-5) -> np.ndarray:
    """Layer Normalization"""
    X = np.ascontiguousarray(X, dtype=np.float32)
    if X.ndim == 1:
        X = X.reshape(1, -1)
    batch_size, features = X.shape
    output = np.empty_like(X)
    
    if LIB and hasattr(LIB, 'ZharLayerNormF32'):
        gamma_ptr = gamma.ctypes.data_as(POINTER(c_float)) if gamma is not None else None
        beta_ptr = beta.ctypes.data_as(POINTER(c_float)) if beta is not None else None
        
        status = LIB.ZharLayerNormF32(
            X.ctypes.data_as(POINTER(c_float)),
            gamma_ptr,
            beta_ptr,
            output.ctypes.data_as(POINTER(c_float)),
            batch_size,
            features,
            c_float(eps)
        )
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharLayerNormF32 failed: {error_msg}")
        return output.squeeze() if X.ndim == 1 else output
    
    # Fallback към NumPy
    mean = np.mean(X, axis=-1, keepdims=True)
    variance = np.var(X, axis=-1, keepdims=True)
    normalized = (X - mean) / np.sqrt(variance + eps)
    
    if gamma is not None:
        normalized *= gamma
    if beta is not None:
        normalized += beta
        
    return normalized


def batch_matmul_f32(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Batch матрично умножение"""
    A = np.ascontiguousarray(A, dtype=np.float32)
    B = np.ascontiguousarray(B, dtype=np.float32)
    
    if A.ndim != 3 or B.ndim != 3:
        raise ValueError("A и B трябва да са 3D arrays")
    
    batch_size, M, K = A.shape
    batch_size2, K2, N = B.shape
    
    if batch_size != batch_size2 or K != K2:
        raise ValueError("несъвместими размери")
    
    C = np.empty((batch_size, M, N), dtype=np.float32)
    
    if LIB and hasattr(LIB, 'ZharBatchMatmulF32'):
        status = LIB.ZharBatchMatmulF32(
            A.ctypes.data_as(POINTER(c_float)),
            B.ctypes.data_as(POINTER(c_float)),
            C.ctypes.data_as(POINTER(c_float)),
            batch_size,
            M,
            K,
            N
        )
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharBatchMatmulF32 failed: {error_msg}")
        return C
    
    # Fallback към NumPy
    return A @ B


# Версия и информация
def get_version() -> Tuple[int, int, int]:
    """Получава версията на C++ kernels"""
    if LIB and hasattr(LIB, 'ZharGetVersion'):
        major = c_int()
        minor = c_int()
        patch = c_int()
        LIB.ZharGetVersion(ctypes.byref(major), ctypes.byref(minor), ctypes.byref(patch))
        return (major.value, minor.value, patch.value)
    return (0, 0, 0)


def set_num_threads(num_threads: int) -> bool:
    """Задава брой threads за parallel операции"""
    if LIB and hasattr(LIB, 'ZharSetNumThreads'):
        status = LIB.ZharSetNumThreads(num_threads)
        return status == 0
    return False


# ================================
# ЖАР-specific Integration Functions
# ================================

def process_number_array(numbers: np.ndarray) -> np.ndarray:
    """Процесира ЖАР числа с VM оптимизации"""
    numbers = np.ascontiguousarray(numbers, dtype=np.float32)
    output = np.empty_like(numbers, dtype=np.float32)
    
    # Handle empty arrays
    if numbers.size == 0:
        return output
    
    if LIB and hasattr(LIB, 'ZharProcessNumberArray'):
        status = LIB.ZharProcessNumberArray(
            numbers.ctypes.data_as(ctypes.c_void_p),
            numbers.size,
            output.ctypes.data_as(ctypes.c_void_p)
        )
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharProcessNumberArray failed: {error_msg}")
        return output
    
    # Fallback към NumPy
    return numbers.copy()


def string_operations(text: str) -> str:
    """ЖАР string операции с поддръжка за кирилица"""
    if not text:
        return text
    
    encoded = text.encode('utf-8')
    output = bytearray(len(encoded))
    
    if LIB and hasattr(LIB, 'ZharStringOperations'):
        # Create ctypes buffers
        input_buffer = ctypes.create_string_buffer(encoded)
        output_buffer = ctypes.create_string_buffer(len(encoded))
        
        status = LIB.ZharStringOperations(
            input_buffer,
            len(encoded),
            output_buffer
        )
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharStringOperations failed: {error_msg}")
        
        try:
            return output_buffer.value.decode('utf-8')
        except UnicodeDecodeError:
            return text
    
    # Fallback - прост case toggle
    return text.swapcase()


def accelerate_list_ops(items: list) -> list:
    """Ускорява ЖАР list операции"""
    if not items:
        return items
    
    # За демонстрация - в реалността ще работи с ЖАР VM обекти
    if LIB and hasattr(LIB, 'ZharListAcceleration'):
        # Simplified implementation за тестване
        return items.copy()
    
    return items


def vm_opcode_acceleration(opcodes: bytes) -> int:
    """Ускорява ЖАР VM opcode изпълнение"""
    if not opcodes:
        return 0
    
    result = ctypes.c_int()
    
    if LIB and hasattr(LIB, 'ZharVMOpcodeAccel'):
        status = LIB.ZharVMOpcodeAccel(
            opcodes,
            len(opcodes),
            ctypes.byref(result)
        )
        if status != 0:
            error_msg = LIB.ZharGetStatusString(status).decode('utf-8') if hasattr(LIB, 'ZharGetStatusString') else f"Error code: {status}"
            raise RuntimeError(f"ZharVMOpcodeAccel failed: {error_msg}")
        return result.value
    
    # Fallback simulation
    return len(opcodes)


# ================================
# Performance Profiling Functions
# ================================

class ZharProfiler:
    """Context manager за профилиране на ЖАР операции"""
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name.encode('utf-8')
    
    def __enter__(self):
        if LIB and hasattr(LIB, 'ZharPerfBegin'):
            LIB.ZharPerfBegin()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if LIB and hasattr(LIB, 'ZharPerfEnd'):
            LIB.ZharPerfEnd(self.operation_name)


def get_performance_stats(operation_name: str) -> float:
    """Получава средно време за изпълнение на операция"""
    if LIB and hasattr(LIB, 'ZharGetPerfStats'):
        return LIB.ZharGetPerfStats(operation_name.encode('utf-8'))
    return -1.0


# ================================
# VM Memory Integration Functions
# ================================

def init_vm_memory_integration(heap_size: int = 1024 * 1024):
    """Инициализира интеграция с ЖАР VM паметта"""
    if LIB and hasattr(LIB, 'ZharInitVMMemoryIntegration'):
        LIB.ZharInitVMMemoryIntegration(heap_size)


def notify_gc_cycle():
    """Уведомява C++ backend за GC цикъл в ЖАР VM"""
    if LIB and hasattr(LIB, 'ZharNotifyGCCycle'):
        LIB.ZharNotifyGCCycle()


# Утилити за ЖАР интеграция
def initialize_zhar_backend(heap_size: int = 1024 * 1024, num_threads: int = 0):
    """Инициализира ЖАР backend с оптимални настройки"""
    if num_threads > 0:
        set_num_threads(num_threads)
    
    init_vm_memory_integration(heap_size)
    
    if LIB:
        version = get_version()
        backend_name = BACKEND if BACKEND else "none"
        ffi_logger.info(f"ЖАР Native Backend: {backend_name} v{version[0]}.{version[1]}.{version[2]}")
        return True
    
    ffi_logger.warning("ЖАР Native Backend: не е зареден, използва се fallback")
    return False
