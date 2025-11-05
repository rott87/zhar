from __future__ import annotations

import builtins
import importlib
import os
import re
import threading
import types
from typing import Any

# Конфигурация през env:
#  ZHAR_PY_SAFE=1 (default ако не е указан)  -> safe mode
#  ZHAR_PY_ALLOW="json,math,datetime"        -> допълнително позволени модули
#  ZHAR_PY_DENY="os,subprocess"              -> допълнително забранени


_DEFAULT_ALLOW = {
    "math",
    "json",
    "datetime",
    "random",
    "time",
    "statistics",
    "hashlib",
    "hmac",
    "base64",
    "uuid",
    "re",
    "itertools",
    "functools",
    "operator",
    "collections",
    "decimal",
    "fractions",
    "typing",
    "dataclasses",
}
_DEFAULT_DENY = {
    "subprocess",
    "os",
    "sys",
    "pathlib",
    "shutil",
    "socket",
    "ssl",
    "http",
    "urllib",
    "builtins",
    "importlib",
    "ctypes",
}


def _parse_csv(env_name: str) -> set[str]:
    v = os.getenv(env_name, "").strip()
    if not v:
        return set()
    return {x.strip() for x in v.split(",") if x.strip()}


SAFE_MODE = os.getenv("ZHAR_PY_SAFE", "1") != "0"
ALLOW = _DEFAULT_ALLOW | _parse_csv("ZHAR_PY_ALLOW")
DENY = _DEFAULT_DENY | _parse_csv("ZHAR_PY_DENY")


class PythonBridge:
    def __init__(self, safe: bool | None = None):
        self.safe = SAFE_MODE if safe is None else safe

    # --- Guards ---
    def _assert_allowed_module(self, name: str):
        mod0 = name.split(".", 1)[0]
        if self.safe:
            if mod0 in DENY:
                raise RuntimeError(f"PY safe-mode: забранен модул '{mod0}'")
            if ALLOW and mod0 not in ALLOW:
                raise RuntimeError(f"PY safe-mode: модул '{mod0}' не е в allowlist")
        return mod0

    def import_module(self, name: str) -> Any:
        mod0 = self._assert_allowed_module(name)
        return importlib.import_module(name)

    def _resolve(self, dotted: str):
        # "pkg.mod.func" или "str#upper" (инстансен метод на стринг)
        if "#" in dotted:
            # инстансен метод: първият аргумент е приемник
            ty, meth = dotted.split("#", 1)
            return ("instance", ty, meth)
        parts = dotted.split(".")
        self._assert_allowed_module(parts[0])
        obj = importlib.import_module(parts[0])
        for p in parts[1:]:
            obj = getattr(obj, p)
        return obj

    def _guard_value(self, v: Any) -> Any:
        if self.safe:
            # Блокирай опасни типове (модули, код-обекти, file handles)
            if isinstance(v, (types.ModuleType, types.CodeType)):
                raise RuntimeError("PY safe-mode: забранен тип резултат")
        return v

    def call(self, name: str, args: list[Any] | None) -> Any:
        name = str(name)
        args = list(args or [])
        if "#" in name:
            ty, meth = name.split("#", 1)
            if ty != "str":
                raise RuntimeError(
                    "PY safe-mode: instance calls разрешени само за str#*"
                )
            recv = args[0] if args else ""
            fn = getattr(str, meth, None)
            if not fn:
                raise RuntimeError(f"PY: методът str#{meth} липсва")
            res = fn(recv)
            return self._guard_value(res)
        target = self._resolve(name)
        if isinstance(target, tuple) and target[0] == "instance":
            raise RuntimeError("PY: неправилен спецификатор за instance call")
        res = target(*args)
        return self._guard_value(res)


_bridge_singleton: PythonBridge | None = None


def get_python_bridge() -> PythonBridge:
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = PythonBridge()
    return _bridge_singleton


# съвместимост
def get_bridge() -> PythonBridge:
    return get_python_bridge()


def available() -> bool:
    return True


__all__ = ["PythonBridge", "get_python_bridge", "get_bridge", "available"]
