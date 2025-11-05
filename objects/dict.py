#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
objects/dict.py — Управляем речник за ЖАР.

- Съхранява произволни Python стойности и/или управлявани GCObject обекти.
- Интегриран с mark-and-sweep GC:
    * children() връща ВСИЧКИ управлявани ключове и стойности (ако са GCObject).
    * При запис (set / update / setdefault и т.н.) се извиква write_barrier.
- Интероп: API е близък до Python dict; to_python() връща shallow копие.
"""

from __future__ import annotations

from gc import GCObject, default_heap
from typing import Any, Iterable, Iterator, Mapping, MutableMapping, Tuple


def _maybe_barrier(owner: GCObject, *objs: Any) -> None:
    """Извикай write_barrier за всички управлявани обекти сред *objs."""
    for o in objs:
        if isinstance(o, GCObject):
            default_heap.write_barrier(owner, o)


class Dict(GCObject, MutableMapping):
    __slots__ = ("_map",)

    def __init__(
        self, items: Iterable[Tuple[Any, Any]] | Mapping[Any, Any] | None = None
    ) -> None:
        """
        Създава нов управляем речник.
        items може да е:
          - итерируем от (ключ, стойност) двойки
          - Mapping (друг dict)
          - None (празен)
        """
        super().__init__()
        self._map: dict[Any, Any] = {}
        if items is not None:
            if isinstance(items, Mapping):
                for k, v in items.items():
                    self._map[k] = v
                    _maybe_barrier(self, k, v)
            else:
                for k, v in items:
                    self._map[k] = v
                    _maybe_barrier(self, k, v)
        default_heap.track(self)

    # ------------- GC интерфейс -------------

    def children(self):
        # Заб.: Ключовете рядко са управлявани, но ако са — ги маркираме.
        for k, v in self._map.items():
            if isinstance(k, GCObject):
                yield k
            if isinstance(v, GCObject):
                yield v

    # ------------- Представяне и помощници -------------

    def __repr__(self) -> str:
        return f"Dict({self._map!r})"

    def to_python(self) -> dict[Any, Any]:
        """Shallow копие като обикновен Python dict."""
        return dict(self._map)

    # ------------- Протокол MutableMapping -------------

    def __getitem__(self, key: Any) -> Any:
        return self._map[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        self._map[key] = value
        _maybe_barrier(self, key, value)

    def __delitem__(self, key: Any) -> None:
        del self._map[key]

    def __iter__(self) -> Iterator[Any]:
        return iter(self._map)

    def __len__(self) -> int:
        return len(self._map)

    # ------------- Обичайни методи -------------

    def get(self, key: Any, default: Any = None) -> Any:  # типово за удобство
        return self._map.get(key, default)

    def setdefault(self, key: Any, default: Any = None) -> Any:
        if key in self._map:
            return self._map[key]
        self._map[key] = default
        _maybe_barrier(self, key, default)
        return default

    def update(
        self, other: Mapping[Any, Any] | Iterable[Tuple[Any, Any]] = (), **kwargs: Any
    ) -> None:
        if isinstance(other, Mapping):
            for k, v in other.items():
                self._map[k] = v
                _maybe_barrier(self, k, v)
        else:
            for k, v in other:
                self._map[k] = v
                _maybe_barrier(self, k, v)
        if kwargs:
            for k, v in kwargs.items():
                self._map[k] = v
                _maybe_barrier(self, k, v)

    def pop(self, key: Any, default: Any = ...):
        if default is ...:
            return self._map.pop(key)
        return self._map.pop(key, default)

    def popitem(self) -> tuple[Any, Any]:
        return self._map.popitem()

    def clear(self) -> None:
        self._map.clear()

    def copy(self) -> "Dict":
        return Dict(self._map)

    # ------------- Оператори за обединение (Python 3.9+) -------------

    def __or__(self, other: Mapping[Any, Any]) -> "Dict":
        if not isinstance(other, Mapping):
            return NotImplemented  # type: ignore
        new = dict(self._map)
        for k, v in other.items():
            new[k] = v
        return Dict(new)

    def __ror__(self, other: Mapping[Any, Any]) -> "Dict":
        if not isinstance(other, Mapping):
            return NotImplemented  # type: ignore
        new = dict(other)
        for k, v in self._map.items():
            new[k] = v
        return Dict(new)

    def __ior__(self, other: Mapping[Any, Any]):
        self.update(other)
        return self
