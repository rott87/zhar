#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gc.py — Минимален mark-and-sweep събирач на боклук за езика ЖАР.

Дизайн:
 - Управлява само екземпляри на GCObject (вашите типове в objects/*.py).
 - Python обектите (int/str/list/...) НЕ се маркират — приемат се за външни.
 - Маркиране от корени (stack/locals/globals/consts/функции), после суийп.
 - Поддръжка на pin/unpin (временен имунитет при суийп).
 - Финализатор: опционален метод __gc_finalize__(self) в обекта.
 - Статистика и прост праг за автоматична колекция (по брой обекти).

Интеграция:
 - Във всеки конструктор на управляем тип: default_heap.track(self).
 - При присвояване на препратки в управляеми структури: извикайте write_barrier(parent, child).
 - Във VM: извикайте default_heap.collect_from_vm(vm) периодично или по праг.

Съвместимост:
 - Python 3.10+
 - Без външни зависимости
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Iterator, List, Optional, Set, Tuple, Union
import time
import weakref


# =========================
# Базов управляем обект
# =========================

class GCObject:
    """
    Базов клас за всички управляеми от ЖАР обекти.
    Подкласовете трябва да override-нат children(self) и да върнат итерируемо от GCObject-деца.
    """
    __slots__ = ("_gc_marked", "_gc_pinned")

    def __init__(self) -> None:
        self._gc_marked: bool = False
        self._gc_pinned: bool = False

    # --- GC интерфейс ---
    def children(self) -> Iterable["GCObject"]:
        """Итерира директните референции към други GCObject инстанции."""
        return ()

    # Опционално: финализатор
    # def __gc_finalize__(self) -> None:
    #     ...

    # Удобни свойства
    @property
    def gc_marked(self) -> bool:
        return self._gc_marked

    @property
    def gc_pinned(self) -> bool:
        return self._gc_pinned

    def __repr__(self) -> str:
        cls = self.__class__.__name__
        return f"<{cls} marked={int(self._gc_marked)} pinned={int(self._gc_pinned)} at 0x{id(self):x}>"


# =========================
# Heap и колектор
# =========================

@dataclass
class GCStats:
    total_tracked: int = 0
    total_collections: int = 0
    last_collected: int = 0
    last_kept: int = 0
    last_pinned: int = 0
    last_mark_roots: int = 0
    last_duration_ms: float = 0.0


class GCHeap:
    """
    Регистър на всички управляеми обекти и mark-and-sweep GC.
    """

    def __init__(self, threshold: int = 10_000) -> None:
        # Използваме dict(id->obj), защото някои обекти може да не са hashable
        self._objects: Dict[int, GCObject] = {}
        # Външни root-ове, ако желаете да пинвате от други системи (напр. C-bridge)
        self._roots: Set[int] = set()
        self._threshold: int = threshold
        self.stats: GCStats = GCStats()
        # Слаб референтен индекс (по избор) за бърза проверка дали obj е в heap
        self._weak_index: "weakref.WeakValueDictionary[int, GCObject]" = weakref.WeakValueDictionary()

    # ---------- Публичен API ----------

    def track(self, obj: GCObject) -> None:
        """Регистрира нов управляем обект в heap-а."""
        oid = id(obj)
        if oid not in self._objects:
            self._objects[oid] = obj
            self._weak_index[oid] = obj
            self.stats.total_tracked = len(self._objects)
            self.auto_collect()

    def untrack(self, obj: GCObject) -> None:
        """Ръчно отстранява обект от heap-а (обикновено не е нужно)."""
        oid = id(obj)
        self._objects.pop(oid, None)
        self._roots.discard(oid)
        try:
            del self._weak_index[oid]
        except KeyError:
            pass
        self.stats.total_tracked = len(self._objects)

    def is_tracked(self, obj: GCObject) -> bool:
        oid = id(obj)
        return oid in self._objects

    def pin(self, obj: GCObject) -> None:
        obj._gc_pinned = True

    def unpin(self, obj: GCObject) -> None:
        obj._gc_pinned = False

    def register_root(self, obj: GCObject) -> None:
        """Добавя постоянен корен (няма да се освободи, докато не се отпише)."""
        self._roots.add(id(obj))

    def unregister_root(self, obj: GCObject) -> None:
        self._roots.discard(id(obj))

    def set_threshold(self, n: int) -> None:
        self._threshold = max(1, int(n))

    def count(self) -> int:
        return len(self._objects)

    # ---------- Колекция ----------

    def auto_collect(self) -> None:
        """Автоматична колекция при надхвърляне на прага."""
        if len(self._objects) >= self._threshold:
            # По подразбиране пробваме mark от наличните регистрирани roots; ако имате VM, ползвайте collect_from_vm.
            self.collect()

    def collect(self, roots: Optional[Iterable[GCObject]] = None) -> GCStats:
        """
        Стартира GC цикъл: маркиране от корени -> суийп.
        Ако roots е None, използва само регистрираните чрез register_root() корени.
        """
        t0 = time.perf_counter()

        # 1) Clear mark flags
        for obj in self._objects.values():
            obj._gc_marked = False

        # 2) Mark
        root_count = 0
        worklist: List[GCObject] = []

        if roots is not None:
            for r in roots:
                if isinstance(r, GCObject):
                    worklist.append(r)
                    root_count += 1
        # добавяме регистрираните постоянни корени
        for oid in list(self._roots):
            obj = self._objects.get(oid)
            if obj is not None:
                worklist.append(obj)
                root_count += 1

        self._mark_from(worklist)

        # 3) Sweep
        kept = 0
        swept = 0
        pinned = 0

        to_delete: List[int] = []
        for oid, obj in self._objects.items():
            if obj._gc_pinned:
                obj._gc_marked = True
                pinned += 1
                kept += 1
                continue
            if not obj._gc_marked:
                # финализатор (по желание)
                finalize = getattr(obj, "__gc_finalize__", None)
                if callable(finalize):
                    try:
                        finalize()
                    except Exception:
                        # не допускаме финализатор да чупи GC
                        pass
                to_delete.append(oid)
                swept += 1
            else:
                kept += 1

        for oid in to_delete:
            obj = self._objects.pop(oid, None)
            if obj is not None:
                try:
                    del self._weak_index[oid]
                except KeyError:
                    pass

        # 4) Статистика
        t1 = time.perf_counter()
        self.stats.total_collections += 1
        self.stats.last_collected = swept
        self.stats.last_kept = kept
        self.stats.last_pinned = pinned
        self.stats.last_mark_roots = root_count
        self.stats.last_duration_ms = (t1 - t0) * 1000.0
        self.stats.total_tracked = len(self._objects)

        return self.stats

    # ---------- Маркиране ----------

    def _mark_from(self, worklist: List[GCObject]) -> None:
        """Итеративно маркиране (без рекурсия), DFS/BFS без значение."""
        pop = worklist.pop
        append = worklist.append

        while worklist:
            obj = pop()
            if obj._gc_marked:
                continue
            obj._gc_marked = True

            # обхождаме само GCObject деца
            try:
                for child in obj.children():
                    if isinstance(child, GCObject) and not child._gc_marked:
                        append(child)
            except Exception:
                # не допускаме странни children() да прекъснат GC
                continue

    # ---------- VM интеграция ----------

    def collect_from_vm(self, vm: Any, extra_roots: Optional[Iterable[Any]] = None) -> GCStats:
        """
        Събира всички корени от VM:
         - всеки кадър: стек, локали, globals
         - константи от текущия код и вложени функции (ако са GCObject)
         - обекти Function (ако VM ги използва) и техните вътрешности
        Добавя и extra_roots, ако са подадени.
        """
        roots: List[GCObject] = []

        def add_val(v: Any):
            """Ако v или вложените му са GCObject -> добави като корени (без да повтаряш)."""
            for obj in self._walk_python_value(v):
                roots.append(obj)

        # VM.frames: очакваме списък от кадри с .stack, .locals, .globals, .code
        frames = getattr(vm, "frames", None)
        if frames:
            for fr in frames:
                # стек
                for v in getattr(fr, "stack", []):
                    add_val(v)
                # локали (списък)
                for v in getattr(fr, "locals", []):
                    add_val(v)
                # глобали (речник)
                g = getattr(fr, "globals", {})
                if isinstance(g, dict):
                    for v in g.values():
                        add_val(v)
                # константи на активния CodeObject
                co = getattr(fr, "code", None)
                for c in getattr(co, "consts", []) if co else []:
                    add_val(c)

        if extra_roots:
            for v in extra_roots:
                add_val(v)

        return self.collect(roots)

    # ---------- Write barrier (кука) ----------

    def write_barrier(self, parent: GCObject, child: Any) -> None:
        """
        Кука за пост-assign операции в управляеми структури (списък, речник, обект с полета).
        В mark-and-sweep без инкрементален GC това е no-op, но оставяме API за бъдещи поколения (генерационен/инкрементален).
        """
        # напр. тук бихте записвали "remembered set" за поколенчески GC
        return

    # ---------- Помощни ----------

    def _walk_python_value(self, v: Any) -> Iterator[GCObject]:
        """
        Намира всички GCObject в Python стойност (включително дълбоко във списъци/кортежи/речници/набори).
        Избягва цикли чрез посещение по id().
        """
        seen: Set[int] = set()
        stack: List[Any] = [v]

        while stack:
            cur = stack.pop()
            if cur is None:
                continue

            # ако е GCObject — корен
            if isinstance(cur, GCObject):
                oid = id(cur)
                if oid in seen:
                    continue
                seen.add(oid)
                yield cur
                # и децата му също са корени (за да предотвратим неоткрити референции от VM корени)
                try:
                    for ch in cur.children():
                        if isinstance(ch, GCObject):
                            stack.append(ch)
                except Exception:
                    pass
                continue

            # ако е Python контейнер — разгъни
            if isinstance(cur, (list, tuple, set, frozenset)):
                stack.extend(cur)
                continue
            if isinstance(cur, dict):
                stack.extend(cur.keys())
                stack.extend(cur.values())
                continue

            # Duck-typing за VM Function (ако не е GCObject, но държи вътрешни GCObject-и)
            # например vm.Function(code, globals)
            if hasattr(cur, "code") and hasattr(cur, "globals"):
                code = getattr(cur, "code")
                g = getattr(cur, "globals")
                stack.append(code)
                if isinstance(g, dict):
                    stack.extend(g.values())
                # code.consts може да съдържа управляеми обекти
                consts = getattr(code, "consts", None)
                if isinstance(consts, list):
                    stack.extend(consts)
                continue

            # CodeObject сам по себе си не е GCObject, но константите му може да са:
            if hasattr(cur, "consts") and isinstance(getattr(cur, "consts"), list):
                stack.extend(getattr(cur, "consts"))

        # край на обхождането


# =========================
# Глобален heap (по избор)
# =========================

# Един споделен heap за простота; може да направите по един heap на VM, ако предпочитате.
default_heap = GCHeap()


# =========================
# Примери за интеграция
# =========================

class _DemoList(GCObject):
    """Демонстрационен управляем тип (списък от управляеми/неуправляеми стойности)."""
    __slots__ = ("items",)

    def __init__(self, items: Optional[List[Any]] = None) -> None:
        super().__init__()
        self.items: List[Any] = list(items) if items else []
        default_heap.track(self)

    def children(self) -> Iterable[GCObject]:
        for v in self.items:
            if isinstance(v, GCObject):
                yield v

    def append(self, v: Any) -> None:
        self.items.append(v)
        default_heap.write_barrier(self, v)


# Ръчен тест
if __name__ == "__main__":
    # Създаваме два списъка, вторият сочи към първия (цикъл)
    a = _DemoList()
    b = _DemoList([a])
    a.append(b)  # цикъл a <-> b

    print("Tracked before GC:", default_heap.count())
    # Без външни корени: след колекция цикличните, но не-пиннати обекти ще се изметат
    stats = default_heap.collect()
    print("Collected:", stats.last_collected, "Kept:", stats.last_kept, "Tracked after GC:", default_heap.count())

    # С root
    a2 = _DemoList()
    default_heap.register_root(a2)
    _ = _DemoList([a2])
    print("Tracked before GC 2:", default_heap.count())
    stats = default_heap.collect()
    print("Roots:", stats.last_mark_roots, "Kept:", stats.last_kept, "Tracked after GC 2:", default_heap.count())
