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
    # сигнатури
    LIB.ZharMatmulF32.argtypes = [
        POINTER(c_float),
        POINTER(c_float),
        POINTER(c_float),
        c_int,
        c_int,
        c_int,
    ]
    LIB.ZharReluInplaceF32.argtypes = [POINTER(c_float), c_int]
    # по избор за go:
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
        LIB.ZharMatmulF32(
            A.ctypes.data_as(POINTER(c_float)),
            B.ctypes.data_as(POINTER(c_float)),
            C.ctypes.data_as(POINTER(c_float)),
            M,
            K,
            N,
        )
        return C
    return A @ B


def relu_inplace_f32(X: np.ndarray) -> np.ndarray:
    X = np.ascontiguousarray(X, dtype=np.float32)
    if LIB:
        LIB.ZharReluInplaceF32(X.ctypes.data_as(POINTER(c_float)), X.size)
        return X
    X[X < 0] = 0
    return X
