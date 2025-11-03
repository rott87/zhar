from __future__ import annotations
import importlib, sys, types, re, builtins
from typing import Any

class PythonBridge:
    """
    Универсален мост към Python:
      - PythonВикай("math.sqrt", [9]) -> 3.0
      - PythonВикай("json.loads", ["{\"a\":1}"]) -> dict
      - PythonВикай("str#upper", ["zhar"]) -> "ZHAR"   (инстансен метод; първият аргумент е приемник)
      - PythonЗареди("os") -> импорт на модул
    Поддържани спецификатори: 'ns.meth', 'ns::meth' (еквивалент), 'recv#meth'
    """
    def __init__(self) -> None:
        # кеш на вече заредени модули (освен sys.modules)
        self._imported: set[str] = set()

    # ---------- публичен API ----------
    def call(self, name: str, args: list[Any] | None) -> Any:
        spec = str(name)
        argv = list(args or [])

        m = re.match(r'^(?:(?P<ns>[\w\.]+)(?P<sep>::|\.|#))?(?P<meth>\w+)$', spec)
        if not m:
            raise RuntimeError(f"Невалидно име за Python повикване: {spec}")

        ns   = m.group('ns')
        sep  = m.group('sep') or ''
        meth = m.group('meth')

        # Инстансен метод: recv#method  (първият аргумент е приемник)
        if sep == '#':
            if not argv:
                raise RuntimeError("Липсва приемник за инстансен метод (recv#метод).")
            recv = argv.pop(0)
            fn = getattr(recv, meth, None)
            if fn is None:
                raise RuntimeError(f"Приемникът няма метод '{meth}': {type(recv).__name__}")
            return fn(*argv)

        # Модул/клас . метод
        if ns:
            obj = self._resolve_ns(ns)
            attr = getattr(obj, meth, None)
            if attr is None:
                raise RuntimeError(f"'{ns}' няма атрибут/метод '{meth}'")
            return attr(*argv) if callable(attr) else (attr if not argv else self._raise_not_callable(ns, meth))
        else:
            # Голо име -> опитай builtins
            attr = getattr(builtins, meth, None)
            if attr is None:
                raise RuntimeError(f"Непознато голо име '{meth}'. Използвай 'модул.функция' или 'recv#метод'.")
            return attr(*argv)

    def import_module(self, mod: str) -> bool:
        """Явен импорт: PythonЗареди("име.на.модул")."""
        mod = str(mod)
        importlib.import_module(mod)
        self._imported.add(mod)
        return True

    # ---------- вътрешно ----------
    def _raise_not_callable(self, ns: str, meth: str):
        raise RuntimeError(f"'{ns}.{meth}' не е функция и не приема аргументи.")

    def _resolve_ns(self, ns: str) -> Any:
        """
        Зарежда нужните модули и връща namespace обект за 'a.b.c':
          - опитва import на пълния низ и на префикса (a), (a.b)
          - след това върви по атрибутната верига
        """
        path = str(ns)
        parts = path.split('.')

        # Опитай да импортнеш прогресивно: a, a.b, a.b.c ...
        for i in range(1, len(parts)+1):
            modname = '.'.join(parts[:i])
            try:
                importlib.import_module(modname)
                self._imported.add(modname)
            except Exception:
                # може да е клас/атрибут, не модул – игнорирай
                pass

        # Вземи първия компонент като модул/обект
        root_name = parts[0]
        root_obj: Any
        if root_name in sys.modules:
            root_obj = sys.modules[root_name]
        else:
            # ако е в builtins (напр. 'str', 'dict', 'int')
            root_obj = getattr(builtins, root_name, None)
            if root_obj is None:
                # последен шанс: import на root
                root_obj = importlib.import_module(root_name)

        # Разгърни останалите компоненти
        obj = root_obj
        for comp in parts[1:]:
            obj = getattr(obj, comp)
        return obj


_bridge_singleton: PythonBridge | None = None

def get_python_bridge() -> PythonBridge:
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = PythonBridge()
    return _bridge_singleton

# Съвместимост с шаблона от vm.py (както при Ruby):
def get_bridge() -> PythonBridge:
    return get_python_bridge()

def available() -> bool:
    return True  # ЖАР вече работи в Python среда

__all__ = ["PythonBridge", "get_python_bridge", "get_bridge", "available"]
