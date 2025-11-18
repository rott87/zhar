"""
Operator Precedence и Associativity за Core Syntax
==================================================

Централизирана дефиниция на приоритети и асоциативност на операторите.
"""

from __future__ import annotations

from enum import Enum
from typing import Dict, Optional


class Associativity(Enum):
    """Асоциативност на оператор."""
    
    LEFT = "left"  # Лява асоциативност: a + b + c = (a + b) + c
    RIGHT = "right"  # Дясна асоциативност: a ** b ** c = a ** (b ** c)
    NONE = "none"  # Неасоциативен: a == b == c е невалидно


class OperatorInfo:
    """Информация за оператор."""
    
    def __init__(
        self,
        precedence: int,
        associativity: Associativity = Associativity.LEFT,
        is_unary: bool = False,
        is_postfix: bool = False
    ):
        """Инициализира информация за оператор.
        
        Args:
            precedence: Приоритет (по-висок = по-силен)
            associativity: Асоциативност
            is_unary: Дали е унарен оператор
            is_postfix: Дали е постфиксен оператор
        """
        self.precedence = precedence
        self.associativity = associativity
        self.is_unary = is_unary
        self.is_postfix = is_postfix


# Приоритети на операторите (по-висок = по-силен)
# Базирани на EBNF граматиката и стандартните практики

OPERATOR_PRECEDENCE: Dict[str, OperatorInfo] = {
    # Логически оператори (най-нисък приоритет)
    "или": OperatorInfo(4, Associativity.LEFT),
    "OR": OperatorInfo(4, Associativity.LEFT),
    
    "и": OperatorInfo(5, Associativity.LEFT),
    "AND": OperatorInfo(5, Associativity.LEFT),
    
    # Оператори за сравнение
    "==": OperatorInfo(10, Associativity.NONE),
    "≡": OperatorInfo(10, Associativity.NONE),
    "равно_на": OperatorInfo(10, Associativity.NONE),
    "!=": OperatorInfo(10, Associativity.NONE),
    "≠": OperatorInfo(10, Associativity.NONE),
    "различно_от": OperatorInfo(10, Associativity.NONE),
    
    "<": OperatorInfo(10, Associativity.NONE),
    "по_малко_от": OperatorInfo(10, Associativity.NONE),
    "<=": OperatorInfo(10, Associativity.NONE),
    "≤": OperatorInfo(10, Associativity.NONE),
    "по_малко_или_равно_на": OperatorInfo(10, Associativity.NONE),
    
    ">": OperatorInfo(10, Associativity.NONE),
    "по_голямо_от": OperatorInfo(10, Associativity.NONE),
    ">=": OperatorInfo(10, Associativity.NONE),
    "≥": OperatorInfo(10, Associativity.NONE),
    "по_голямо_или_равно_на": OperatorInfo(10, Associativity.NONE),
    
    # Аритметични оператори
    "+": OperatorInfo(20, Associativity.LEFT),
    "плюс": OperatorInfo(20, Associativity.LEFT),
    "-": OperatorInfo(20, Associativity.LEFT),
    "минус": OperatorInfo(20, Associativity.LEFT),
    
    "*": OperatorInfo(30, Associativity.LEFT),
    "по": OperatorInfo(30, Associativity.LEFT),
    "умножено_по": OperatorInfo(30, Associativity.LEFT),
    "/": OperatorInfo(30, Associativity.LEFT),
    "деление_на": OperatorInfo(30, Associativity.LEFT),
    "разделено_на": OperatorInfo(30, Associativity.LEFT),
    "%": OperatorInfo(30, Associativity.LEFT),
    
    # Степенуване (дясна асоциативност)
    "**": OperatorInfo(35, Associativity.RIGHT),
    "^": OperatorInfo(35, Associativity.RIGHT),
    
    # Унарни оператори (префикс)
    "не": OperatorInfo(40, Associativity.RIGHT, is_unary=True),
    "NOT": OperatorInfo(40, Associativity.RIGHT, is_unary=True),
    "!": OperatorInfo(40, Associativity.RIGHT, is_unary=True),
    "-": OperatorInfo(40, Associativity.RIGHT, is_unary=True),  # Префиксен минус
    
    # Функционални оператори (най-висок приоритет)
    "(": OperatorInfo(40, Associativity.LEFT),  # Повикване на функция
    "[": OperatorInfo(40, Associativity.LEFT),  # Индексация
    ".": OperatorInfo(45, Associativity.LEFT),  # Достъп до атрибут
    
    # Тернарен оператор (най-нисък приоритет)
    "?": OperatorInfo(2, Associativity.RIGHT),
    ":": OperatorInfo(2, Associativity.RIGHT),  # Част от тернарен оператор
}


def get_operator_precedence(operator: str) -> int:
    """Връща приоритета на оператор.
    
    Args:
        operator: Операторът
        
    Returns:
        Приоритет (0 ако не е намерен)
    """
    info = OPERATOR_PRECEDENCE.get(operator)
    if info:
        return info.precedence
    return 0


def get_operator_associativity(operator: str) -> Associativity:
    """Връща асоциативността на оператор.
    
    Args:
        operator: Операторът
        
    Returns:
        Асоциативност (LEFT по подразбиране)
    """
    info = OPERATOR_PRECEDENCE.get(operator)
    if info:
        return info.associativity
    return Associativity.LEFT


def is_unary_operator(operator: str) -> bool:
    """Проверява дали операторът е унарен.
    
    Args:
        operator: Операторът
        
    Returns:
        True ако е унарен
    """
    info = OPERATOR_PRECEDENCE.get(operator)
    if info:
        return info.is_unary
    return False


def is_postfix_operator(operator: str) -> bool:
    """Проверява дали операторът е постфиксен.
    
    Args:
        operator: Операторът
        
    Returns:
        True ако е постфиксен
    """
    info = OPERATOR_PRECEDENCE.get(operator)
    if info:
        return info.is_postfix
    return False


def get_left_binding_power(operator: str) -> int:
    """Връща left binding power на оператор (за Pratt parser).
    
    Args:
        operator: Операторът
        
    Returns:
        Left binding power
    """
    info = OPERATOR_PRECEDENCE.get(operator)
    if info:
        if info.associativity == Associativity.RIGHT:
            # За дясна асоциативност, left binding power е по-нисък
            return info.precedence - 1
        return info.precedence
    return 0


def get_right_binding_power(operator: str) -> int:
    """Връща right binding power на оператор (за Pratt parser).
    
    Args:
        operator: Операторът
        
    Returns:
        Right binding power
    """
    info = OPERATOR_PRECEDENCE.get(operator)
    if info:
        if info.associativity == Associativity.LEFT:
            # За лява асоциативност, right binding power е по-нисък
            return info.precedence - 1
        return info.precedence
    return 0

