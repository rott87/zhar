#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
objects/list.py — Управляем списък за ЖАР (динамичен масив).

- Съдържа произволни Python стойности и/или управляеми GCObject обекти.
- Интегриран с mark-and-sweep GC: children() връща само GCObject елементи;
  при всяка операция за запис се извиква default_heap.write_barrier(self, child).
- Интероп: методи са изоморфни с Python list там, където има смисъл.
"""

from __future__ import annotations

from gc import GCObject, default_heap
from typing import Any, Iterable, Iterator
from typing import List as _PyList
from typing import Sequence, overload


class List(GCObject):
    __slots__ = ("_items",)

    def __init__(self, items: Iterable[Any] | None = None) -> None:
        """
        Създава нов управляем списък. Ако items е подаден, копира елементите.
        """
        super().__init__()
        self._items: _PyList[Any] = list(items) if items is not None else []
        default_heap.track(self)

    # ------------- GC интерфейс -------------

    def children(self) -> Iterable[GCObject]:
        for v in self._items:
            if isinstance(v, GCObject):
                yield v

    # ------------- Представяне и помощници -------------

    def __repr__(self) -> str:
        return f"List({self._items!r})"

    def to_python(self) -> _PyList[Any]:
        """Върни копие като обикновен Python list."""
        return list(self._items)

    # ------------- Основни протоколни методи -------------

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Any]:
        return iter(self._items)

    def __bool__(self) -> bool:
        return bool(self._items)

    def __contains__(self, item: Any) -> bool:
        return item in self._items

    @overload
    def __getitem__(self, idx: int) -> Any:
        ...

    @overload
    def __getitem__(self, idx: slice) -> "List":
        ...

    def __getitem__(self, idx):
        if isinstance(idx, slice):
            return List(self._items[idx])
        return self._items[idx]

    @overload
    def __setitem__(self, idx: int, value: Any) -> None:
        ...

    @overload
    def __setitem__(self, idx: slice, value: Iterable[Any]) -> None:
        ...

    def __setitem__(self, idx, value) -> None:
        if isinstance(idx, slice):
            seq = list(value)
            self._items[idx] = seq
            for v in seq:
                if isinstance(v, GCObject):
                    default_heap.write_barrier(self, v)
            return
        self._items[idx] = value
        if isinstance(value, GCObject):
            default_heap.write_barrier(self, value)

    def __delitem__(self, idx) -> None:
        del self._items[idx]

    # ------------- Списъчни операции -------------

    def append(self, value: Any) -> None:
        self._items.append(value)
        if isinstance(value, GCObject):
            default_heap.write_barrier(self, value)

    def extend(self, values: Iterable[Any]) -> None:
        seq = list(values)
        self._items.extend(seq)
        for v in seq:
            if isinstance(v, GCObject):
                default_heap.write_barrier(self, v)

    def insert(self, index: int, value: Any) -> None:
        self._items.insert(index, value)
        if isinstance(value, GCObject):
            default_heap.write_barrier(self, value)

    def clear(self) -> None:
        self._items.clear()

    def pop(self, index: int = -1) -> Any:
        return self._items.pop(index)

    def remove(self, value: Any) -> None:
        self._items.remove(value)

    def index(self, value: Any, start: int = 0, stop: int | None = None) -> int:
        if stop is None:
            stop = len(self._items)
        for i in range(start, stop):
            if self._items[i] == value:
                return i
        raise ValueError(f"{value!r} is not in List")

    def count(self, value: Any) -> int:
        return self._items.count(value)

    def copy(self) -> "List":
        return List(self._items)

    # ------------- Конкатенация и повторение -------------

    def __add__(self, other: "List | Sequence[Any]") -> "List":
        if isinstance(other, List):
            return List(self._items + other._items)
        return List(self._items + list(other))

    def __radd__(self, other: "Sequence[Any]") -> "List":
        return List(list(other) + self._items)

    def __iadd__(self, other: "Iterable[Any]") -> "List":
        self.extend(other)
        return self

    def __mul__(self, n: int) -> "List":
        if not isinstance(n, int):
            raise TypeError("Умн. на List изисква цяло число вдясно.")
        return List(self._items * n)

    def __rmul__(self, n: int) -> "List":
        return self.__mul__(n)

    # ------------- Сортиране и обръщане (in-place) -------------

    def reverse(self) -> None:
        self._items.reverse()

    def sort(self, *, key=None, reverse: bool = False) -> None:
        self._items.sort(key=key, reverse=reverse)
        # не се променят референциите, бариера не е нужна

    # ------------- Удобни „фабрики“ -------------

    @classmethod
    def from_iterable(cls, it: Iterable[Any]) -> "List":
        return cls(it)
