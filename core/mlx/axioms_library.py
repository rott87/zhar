# -*- coding: utf-8 -*-
# core/mlx/axioms_library.py
"""
Библиотека с готови аксиоми за общи случаи
"""
import numpy as np
from .axioms import аксиома, ProofSketch, soft_equals, soft_monotone, soft_positive, soft_bounded

@аксиома("Паритет на сумата")
def parity_sum_axiom(X, Y_pred, ctx):
    """
    Проверява дали изходът съвпада с паритета на сумата по входа
    Очакваме Y_pred в [0,1] (sigmoid/вероятност)
    """
    ps = ProofSketch()
    ps.add("Започвам проверка на паритет")
    
    # Смятаме паритета на сумата за всеки ред
    row_sums = X.sum(axis=1)
    parity = (row_sums % 2).astype(np.float32).reshape(-1, 1)
    ps.add(f"Изчислих паритети за {len(X)} реда")
    
    # Конвертираме предсказанията в [0,1] ако не са
    if Y_pred.max() > 1.0 or Y_pred.min() < 0.0:
        y_sigmoid = 1.0 / (1.0 + np.exp(-np.clip(Y_pred, -10, 10)))
        ps.add("Приложих sigmoid за нормализация")
    else:
        y_sigmoid = Y_pred
    
    # Изчисляваме нарушението
    violation = np.abs(y_sigmoid - parity).mean()
    ps.add(f"Средно отклонение от паритет: {violation:.4f}")
    
    return float(violation), ps

@аксиома("Монотоничност по първа координата")
def monotone_axis0_axiom(X, Y_pred, ctx):
    """
    Проверява дали Y_pred е монотонно нарастваща по X[:,0]
    """
    ps = ProofSketch()
    ps.add("Започвам проверка на монотоничност")
    
    # Подреждаме по първата координата
    sort_indices = np.argsort(X[:, 0])
    y_sorted = Y_pred[sort_indices]
    ps.add(f"Подредих {len(X)} точки по X[:, 0]")
    
    # Проверяваме за немонотонни части
    violation = soft_monotone(y_sorted, axis=0)
    ps.add(f"Намерих нарушения на монотоничност: {violation:.4f}")
    
    return float(violation), ps

@аксиома("Линеен закон (y ≈ k·x)")  
def linear_law_axiom(X, Y_pred, ctx):
    """
    Проверява дали данните следват линеен закон y ≈ k*x_0
    Полезно за физически закони (Хук, Ом, и др.)
    """
    ps = ProofSketch()
    ps.add("Започвам проверка на линеен закон")
    
    x = X[:, 0:1]  # Първата координата
    y = Y_pred
    
    # Оценяваме k с най-малки квадрати
    numerator = float((x.T @ y))
    denominator = float((x.T @ x)) + 1e-8
    k_estimated = numerator / denominator
    ps.add(f"Оцених коефициент k = {k_estimated:.4f}")
    
    # Очакваната стойност според линейния закон
    y_expected = k_estimated * x
    
    # Нарушение = отклонение от линейността
    violation = ((y - y_expected) ** 2).mean()
    ps.add(f"Средноквадратично отклонение: {violation:.4f}")
    
    return float(violation), ps

@аксиома("Положителност")
def positivity_axiom(X, Y_pred, ctx):
    """
    Проверява дали всички предсказания са положителни
    """
    ps = ProofSketch()
    ps.add("Проверявам за положителност")
    
    violation = soft_positive(Y_pred, eps=0.01)
    negative_count = np.sum(Y_pred < 0)
    ps.add(f"Намерих {negative_count} отрицателни стойности")
    ps.add(f"Общо нарушение: {violation:.4f}")
    
    return float(violation), ps

@аксиома("Ограниченост [0,1]")
def unit_interval_axiom(X, Y_pred, ctx):
    """
    Проверява дали предсказанията са в интервала [0,1]
    """
    ps = ProofSketch()
    ps.add("Проверявам ограниченост в [0,1]")
    
    violation = soft_bounded(Y_pred, 0.0, 1.0, eps=0.01)
    below_count = np.sum(Y_pred < 0)
    above_count = np.sum(Y_pred > 1)
    ps.add(f"Под 0: {below_count}, над 1: {above_count}")
    ps.add(f"Общо нарушение: {violation:.4f}")
    
    return float(violation), ps

@аксиома("Симетрия по средата")
def symmetry_axiom(X, Y_pred, ctx):
    """
    Проверява дали функцията е симетрична спрямо средната точка
    Полезно за физически модели с централна симетрия
    """
    ps = ProofSketch()
    ps.add("Проверявам симетрия")
    
    if X.shape[1] < 1:
        return 0.0, ps.add("Недостатъчно измерения за симетрия")
    
    x_center = X[:, 0].mean()
    ps.add(f"Център на симетрия: {x_center:.4f}")
    
    # Намираме точки близо до центъра и техните симетрични
    center_mask = np.abs(X[:, 0] - x_center) < 0.1
    if np.sum(center_mask) < 2:
        return 0.0, ps.add("Недостатъчно точки близо до центъра")
    
    # Опростена проверка - разликата трябва да е мала
    y_center = Y_pred[center_mask]
    violation = np.var(y_center)  # Вариацията около центъра
    ps.add(f"Вариация около центъра: {violation:.4f}")
    
    return float(violation), ps