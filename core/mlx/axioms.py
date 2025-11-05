# -*- coding: utf-8 -*-
# core/mlx/axioms.py
"""
Система за аксиоми и доказателствени скици в ЖАР MLX
"""
from dataclasses import dataclass
import numpy as np

def _asf32(x): 
    """Конвертира към float32 масив"""
    a = np.asarray(x)
    return a.astype(np.float32) if a.dtype != np.float32 else a

@dataclass
class ProofSketch:
    """
    Скица на доказателство - пази стъпките и бележките
    """
    steps: int = 0
    notes: list = None
    
    def __post_init__(self):
        if self.notes is None: 
            self.notes = []
    
    def add(self, msg): 
        """Добавя стъпка към доказателството"""
        self.steps += 1
        self.notes.append(str(msg))
        return self
    
    def __str__(self):
        return f"Доказателство ({self.steps} стъпки): {'; '.join(self.notes)}"

class Axiom:
    """
    Аксиома - функция която проверява нарушения и връща доказателство
    
    Сигнатура: ax(x, y_pred, ctx) -> (violation_float_in_[0,∞), ProofSketch)
    - 0 значи спазена аксиома
    - По-голяма стойност = по-голямо нарушение
    """
    def __init__(self, name, fn):
        self.name = name
        self.fn = fn
    
    def __call__(self, x, y_pred, ctx=None):
        v, pr = self.fn(x, y_pred, ctx or {})
        if not isinstance(pr, ProofSketch):
            pr = ProofSketch(steps=int(pr) if isinstance(pr, (int,)) else 1)
        return float(v), pr
    
    def __repr__(self):
        return f"Аксиома('{self.name}')"

def аксиома(име):
    """Декоратор за създаване на аксиома на български"""
    def wrap(fn): 
        return Axiom(име, fn)
    return wrap

# Помощни функции за "мека" логика
def sigmoid(x): 
    """Сигмоидна функция"""
    return 1.0/(1.0+np.exp(-np.clip(x, -500, 500)))

def soft_equals(a, b, eps=1e-3):
    """Мека проверка за равенство с толеранс"""
    a = _asf32(a)
    b = _asf32(b)
    return float(np.maximum(0.0, np.abs(a - b) - eps).mean())

def soft_monotone(y, axis=0, eps=0.0):
    """Мека проверка за монотоничност"""
    y = _asf32(y)
    dif = np.diff(y, axis=axis)
    viol = np.maximum(0.0, -dif + eps).mean()
    return float(viol)

def soft_positive(x, eps=0.0):
    """Мека проверка за положителност"""
    x = _asf32(x)
    viol = np.maximum(0.0, eps - x).mean()
    return float(viol)

def soft_bounded(x, lower, upper, eps=0.0):
    """Мека проверка за ограниченост в интервал"""
    x = _asf32(x)
    lower_viol = np.maximum(0.0, lower - x + eps).mean()
    upper_viol = np.maximum(0.0, x - upper + eps).mean()
    return float(lower_viol + upper_viol)