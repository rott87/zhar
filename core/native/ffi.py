# -*- coding: utf-8 -*-
import ctypes
import os
from ctypes import POINTER, c_float, c_int
from typing import Optional, Tuple

import numpy as np

BASE_CPP = os.path.join(os.path.dirname(__file__), "cpp", "libzhar_cpp_kernels.so")
BASE_GO = os.path.join(os.path.dirname(__file__), "go", "libzhar_go_kernels.so")


def _load_backend() -> Tuple[Optional[str], Optional[ctypes.CDLL]]:
    pref = os.getenv("ZHAR_NATIVE", "auto")  # auto|cpp|go|off
    order = []
    if pref == "cpp":
        order = [BASE_CPP]
    elif pref == "go":
        order = [BASE_GO]
    elif pref == "off":
        return None, None
    else:
        order = [BASE_CPP, BASE_GO]
    for p in order:
        try:
            lib = ctypes.CDLL(p)
            name = "cpp" if p.endswith("_cpp_kernels.so") else "go"
            return name, lib
        except OSError:
            continue
    return None, None


BACKEND, LIB = _load_backend()

if LIB:
    # сигнатури за основните функции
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
    
    # Нови разширени функции
    try:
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
        
        # Утилити функции
        LIB.ZharGetVersion.argtypes = [POINTER(c_int), POINTER(c_int), POINTER(c_int)]
        LIB.ZharSetNumThreads.argtypes = [c_int]
        LIB.ZharSetNumThreads.restype = c_int
        LIB.ZharGetStatusString.argtypes = [c_int]
        LIB.ZharGetStatusString.restype = ctypes.c_char_p
        
    except AttributeError as e:
        print(f"Warning: Some advanced functions not available: {e}")
    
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
