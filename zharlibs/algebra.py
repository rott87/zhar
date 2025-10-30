# -*- coding: utf-8 -*-
# ЖАР: Локална библиотека "Алгебра" (Python-гръб за SAFE мост)
import math, cmath
from typing import Iterable, List

def НОД(a: int, b: int) -> int:
    return math.gcd(int(a), int(b))

def НОК(a: int, b: int) -> int:
    a, b = int(a), int(b)
    g = math.gcd(a, b)
    return 0 if a == 0 or b == 0 else abs(a * b) // g

def Степен(основание, степен):
    # Цяло степенуване → int, иначе float
    try:
        if float(степен).is_integer():
            return pow(основание, int(степен))
    except Exception:
        pass
    return math.pow(основание, степен)

def КорениКвадратно(a, b, c):
    # Връща списък от два корена (реални или комплексни)
    a = float(a); b = float(b); c = float(c)
    D = b*b - 4*a*c
    if D >= 0:
        rD = math.sqrt(D)
        return [ ( -b - rD ) / (2*a), ( -b + rD ) / (2*a) ]
    rD = cmath.sqrt(D)
    return [ ( -b - rD ) / (2*a), ( -b + rD ) / (2*a) ]

def СкалярноПроизведение(v1: Iterable[float], v2: Iterable[float]) -> float:
    v1 = list(v1); v2 = list(v2)
    if len(v1) != len(v2):
        raise ValueError("Различна дължина на вектори")
    return sum(float(a)*float(b) for a,b in zip(v1,v2))

def Норма(v: Iterable[float]) -> float:
    return math.sqrt(sum(float(x)*float(x) for x in v))

def ВекторСъбиране(v1: Iterable[float], v2: Iterable[float]) -> List[float]:
    v1 = list(v1); v2 = list(v2)
    if len(v1) != len(v2):
        raise ValueError("Различна дължина на вектори")
    return [ float(a)+float(b) for a,b in zip(v1,v2) ]
