#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
objects/str.py — Управляем низ за ЖАР.

- Иммутабилен wrapper над Python str.
- Интеграция с mark-and-sweep GC (gc.default_heap).
- Няма вътрешни деца (children() е празно).
- Интероп: приема и връща Python str, където е удобно.
"""

from __future__ import annotations

from gc import GCObject, default_heap
from typing import Any, Iterable, Iterator, List


def _as_str(value: Any) -> str:
    """Позволява Str или обикновен str; хвърля ясно изключение иначе."""
    if isinstance(value, Str):
        return value.value
    if isinstance(value, str):
        return value
    raise TypeError(f"Очаквах Str или str, а получих {type(value).__name__}")


class Str(GCObject):
    __slots__ = ("value",)

    EMPTY: "Str"  # ще се инициализира по-долу

    def __init__(self, value: str = "") -> None:
        super().__init__()
        if not isinstance(value, str):
            raise TypeError("Str приема само Python str.")
        self.value: str = value
        default_heap.track(self)

    # --- GC интерфейс ---
    def children(self) -> Iterable[GCObject]:
        return ()

    # --- Представяне и преобразувания ---
    def __repr__(self) -> str:
        return f"Str({self.value!r})"

    def __str__(self) -> str:
        return self.value

    def to_python(self) -> str:
        """Връща голия Python низ."""
        return self.value

    # --- Булева стойност и хеш ---
    def __bool__(self) -> bool:
        return len(self.value) != 0

    def __hash__(self) -> int:
        return hash(self.value)

    # --- Дължина, обхождане, индексиране/срезове ---
    def __len__(self) -> int:
        return len(self.value)

    def __iter__(self) -> Iterator["Str"]:
        # Връща по един символ като Str
        for ch in self.value:
            yield Str(ch)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return Str(self.value[index])
        # Индекс (допуска отрицателни; вдига IndexError при извън диапазон)
        if not isinstance(index, int):
            raise TypeError("Индексирането на Str изисква int или slice.")
        return Str(self.value[index])

    # --- Сравнения (лексикографски) ---
    def __eq__(self, other: object) -> bool:
        try:
            return self.value == _as_str(other)  # type: ignore[arg-type]
        except TypeError:
            return False

    def __lt__(self, other: "Str|str") -> bool:
        return self.value < _as_str(other)

    def __le__(self, other: "Str|str") -> bool:
        return self.value <= _as_str(other)

    def __gt__(self, other: "Str|str") -> bool:
        return self.value > _as_str(other)

    def __ge__(self, other: "Str|str") -> bool:
        return self.value >= _as_str(other)

    # --- Конкатенация и повторение ---
    def __add__(self, other: "Str|str") -> "Str":
        return Str(self.value + _as_str(other))

    def __radd__(self, other: "Str|str") -> "Str":
        return Str(_as_str(other) + self.value)

    def __mul__(self, n: int) -> "Str":
        if not isinstance(n, int):
            raise TypeError("Умн. на Str изисква цяло число вдясно.")
        return Str(self.value * n)

    def __rmul__(self, n: int) -> "Str":
        return self.__mul__(n)

    # --- Основни методи върху низове (върнатите стойности са Str където е уместно) ---
    def upper(self) -> "Str":
        return Str(self.value.upper())

    def lower(self) -> "Str":
        return Str(self.value.lower())

    def strip(self, chars: "Str|str|None" = None) -> "Str":
        c = None if chars is None else _as_str(chars)
        return Str(self.value.strip(c))

    def lstrip(self, chars: "Str|str|None" = None) -> "Str":
        c = None if chars is None else _as_str(chars)
        return Str(self.value.lstrip(c))

    def rstrip(self, chars: "Str|str|None" = None) -> "Str":
        c = None if chars is None else _as_str(chars)
        return Str(self.value.rstrip(c))

    def startswith(self, prefix: "Str|str") -> bool:
        return self.value.startswith(_as_str(prefix))

    def endswith(self, suffix: "Str|str") -> bool:
        return self.value.endswith(_as_str(suffix))

    def find(self, sub: "Str|str", start: int = 0, end: "int|None" = None) -> int:
        return self.value.find(
            _as_str(sub), start, len(self.value) if end is None else end
        )

    def replace(self, old: "Str|str", new: "Str|str", count: int = -1) -> "Str":
        return Str(self.value.replace(_as_str(old), _as_str(new), count))

    def split(self, sep: "Str|str|None" = None, maxsplit: int = -1) -> List["Str"]:
        s = None if sep is None else _as_str(sep)
        return [Str(p) for p in self.value.split(s, maxsplit)]

    def join(self, parts: Iterable["Str|str"]) -> "Str":
        return Str(_as_str(self).join(_as_str(p) for p in parts))  # type: ignore

    # --- Преобразувания към числа (удобни помощници) ---
    def to_int(self, base: int = 10) -> int:
        return int(self.value, base=base)

    def to_float(self) -> float:
        return float(self.value)


# Глобална константа
Str.EMPTY = Str("")


# ------------ Помощни функции ------------
def box(value: "Str|str") -> Str:
    """Унифицирай към Str: Str -> Str, str -> Str."""
    return value if isinstance(value, Str) else Str(str(value))


def unbox(value: "Str|str") -> str:
    """Вземи голия низ: Str -> str, str -> str."""
    return value.value if isinstance(value, Str) else str(value)
