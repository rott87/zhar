# -*- coding: utf-8 -*-
"""
ЖАР MLX - Доказателствено-Насочено Обучение (ДОНО)

Машинно обучение с обясними модели и верифицируеми аксиоми на български език.
"""

from .axioms import Axiom, ProofSketch, аксиома

# Готови аксиоми от библиотеката
from .axioms_library import (
    linear_law_axiom,
    monotone_axis0_axiom,
    parity_sum_axiom,
    positivity_axiom,
    symmetry_axiom,
    unit_interval_axiom,
)
from .integrator import TrainerWithAxioms
from .semantic_loss import SemanticLoss


# Помощни функции за лесно създаване на аксиоми
def Аксиома_Паритет():
    """Създава аксиома за паритет на сумата"""
    return parity_sum_axiom


def Аксиома_Монотонност():
    """Създава аксиома за монотонност по първа координата"""
    return monotone_axis0_axiom


def Аксиома_Линейност():
    """Създава аксиома за линеен закон"""
    return linear_law_axiom


def Аксиома_Положителност():
    """Създава аксиома за положителност"""
    return positivity_axiom


def Аксиома_Ограниченост():
    """Създава аксиома за ограниченост в [0,1]"""
    return unit_interval_axiom


__version__ = "2.2.2"
__all__ = [
    "Axiom",
    "ProofSketch",
    "аксиома",
    "SemanticLoss",
    "TrainerWithAxioms",
    "parity_sum_axiom",
    "monotone_axis0_axiom",
    "linear_law_axiom",
    "positivity_axiom",
    "unit_interval_axiom",
    "symmetry_axiom",
    "Аксиома_Паритет",
    "Аксиома_Монотонност",
    "Аксиома_Линейност",
    "Аксиома_Положителност",
    "Аксиома_Ограниченост",
]
