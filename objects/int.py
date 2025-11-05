#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
objects/int.py — Управляемо целочислено число за ЖАР.

- Иммутабилен wrapper над Python int.
- Интеграция с нашия mark-and-sweep GC (gc.default_heap).
- Няма вътрешни деца (children() е празен итерируем).
- Удобни помощници: box()/unbox(), to_python().

Бележка: VM в момента работи директно с Python типове. Този клас е за режим,
в който искаш обектно-ориентиран heap (в бъдеще: общи "Value" типове).
Може да се смесва с Python int — методите автоматично приемат и двата.
"""

from __future__ import annotations

from gc import GCObject, default_heap
from typing import Any, Iterable


def _as_int(value: Any) -> int:
    """Позволява Int или обикновен int; хвърля ясно изключение иначе."""
    if isinstance(value, Int):
        return value.value
    if isinstance(value, int) and not isinstance(value, bool):
        return int(value)
    raise TypeError(f"Очаквах Int или int, а получих {type(value).__name__}")


class Int(GCObject):
    __slots__ = ("value",)

    # Константи за удобство
    ZERO: "Int"  # ще се инициализират по-долу
    ONE: "Int"

    def __init__(self, value: int = 0) -> None:
        super().__init__()
        # Не позволяваме bool като int (True/False) — канонизирай към 0/1 при нужда външно
        if isinstance(value, bool):
            raise TypeError("Int не приема bool; използвай Int(1) или Int(0).")
        self.value: int = int(value)
        default_heap.track(self)

    # --- GC интерфейс ---
    def children(self) -> Iterable[GCObject]:
        return ()

    # --- Представяне ---
    def __repr__(self) -> str:
        return f"Int({self.value})"

    def __int__(self) -> int:
        return self.value

    def to_python(self) -> int:
        """Връща голото Python int."""
        return self.value

    # --- Сравнения ---
    def __eq__(self, other: object) -> bool:
        try:
            return self.value == _as_int(other)  # type: ignore[arg-type]
        except TypeError:
            return False

    def __lt__(self, other: "Int|int") -> bool:
        return self.value < _as_int(other)

    def __le__(self, other: "Int|int") -> bool:
        return self.value <= _as_int(other)

    def __gt__(self, other: "Int|int") -> bool:
        return self.value > _as_int(other)

    def __ge__(self, other: "Int|int") -> bool:
        return self.value >= _as_int(other)

    # --- Унарни ---
    def __neg__(self) -> "Int":
        return Int(-self.value)

    def __pos__(self) -> "Int":
        return Int(+self.value)

    def __invert__(self) -> "Int":
        return Int(~self.value)

    # --- Аритметика ---
    def __add__(self, other: "Int|int") -> "Int":
        return Int(self.value + _as_int(other))

    def __sub__(self, other: "Int|int") -> "Int":
        return Int(self.value - _as_int(other))

    def __mul__(self, other: "Int|int") -> "Int":
        return Int(self.value * _as_int(other))

    def __floordiv__(self, other: "Int|int") -> "Int":
        o = _as_int(other)
        if o == 0:
            raise ZeroDivisionError("целочислено деление на нула")
        return Int(self.value // o)

    # Забележка: истинското деление (/) би върнало Float; липсва FloatObj тук.
    def __mod__(self, other: "Int|int") -> "Int":
        o = _as_int(other)
        if o == 0:
            raise ZeroDivisionError("остатък при деление на нула")
        return Int(self.value % o)

    def __pow__(self, other: "Int|int", modulo: "Int|int|None" = None) -> "Int":
        if modulo is None:
            return Int(pow(self.value, _as_int(other)))
        return Int(pow(self.value, _as_int(other), _as_int(modulo)))

    # --- Битови операции ---
    def __and__(self, other: "Int|int") -> "Int":
        return Int(self.value & _as_int(other))

    def __or__(self, other: "Int|int") -> "Int":
        return Int(self.value | _as_int(other))

    def __xor__(self, other: "Int|int") -> "Int":
        return Int(self.value ^ _as_int(other))

    def __lshift__(self, other: "Int|int") -> "Int":
        return Int(self.value << _as_int(other))

    def __rshift__(self, other: "Int|int") -> "Int":
        return Int(self.value >> _as_int(other))

    # --- Обратни операции (за смесване с Python int) ---
    __radd__ = __add__

    def __rsub__(self, other: "Int|int") -> "Int":
        return Int(_as_int(other) - self.value)

    __rmul__ = __mul__

    def __rfloordiv__(self, other: "Int|int") -> "Int":
        if self.value == 0:
            raise ZeroDivisionError("целочислено деление на нула")
        return Int(_as_int(other) // self.value)

    def __rmod__(self, other: "Int|int") -> "Int":
        if self.value == 0:
            raise ZeroDivisionError("остатък при деление на нула")
        return Int(_as_int(other) % self.value)

    def __rand__(self, other: "Int|int") -> "Int":
        return Int(_as_int(other) & self.value)

    def __ror__(self, other: "Int|int") -> "Int":
        return Int(_as_int(other) | self.value)

    def __rxor__(self, other: "Int|int") -> "Int":
        return Int(_as_int(other) ^ self.value)

    def __rlshift__(self, other: "Int|int") -> "Int":
        return Int(_as_int(other) << self.value)

    def __rrshift__(self, other: "Int|int") -> "Int":
        return Int(_as_int(other) >> self.value)

    # --- Хешируемост (полезно за ключове в dict/set) ---
    def __hash__(self) -> int:
        return hash(self.value)


# Глобални константи (след дефиницията)
Int.ZERO = Int(0)
Int.ONE = Int(1)


# ------------ Помощни функции ------------
def box(value: "Int|int") -> Int:
    """Унифицирай към Int: Int -> Int, int -> Int."""
    return value if isinstance(value, Int) else Int(int(value))


def unbox(value: "Int|int") -> int:
    """Вземи голото int: Int -> int, int -> int."""
    return value.value if isinstance(value, Int) else int(value)
