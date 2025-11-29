from __future__ import annotations

import builtins
import importlib
import os
import re
import threading
import types
from typing import Any

from .base import BaseBridge, BridgeConfig
from .security import SecurityProfile, get_profile, get_default_profile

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


class PythonBridge(BaseBridge):
    """Python Bridge с интегриран BaseBridge за унифициран API."""

    def __init__(
        self,
        config: BridgeConfig | None = None,
        profile: SecurityProfile | None = None,
        safe: bool | None = None,
    ):
        # Поддръжка за legacy safe параметър
        if safe is not None:
            # Ако е подаден safe, създаваме config от него
            if config is None:
                config = BridgeConfig(safe_mode=safe)
            else:
                config.safe_mode = safe

        # Използваме security profile за конфигурация
        if profile:
            config = profile.to_bridge_config()
        elif config is None:
            # Използваме default profile
            default_profile = get_default_profile()
            config = default_profile.to_bridge_config()

        super().__init__(config)
        self.safe = config.safe_mode if config else SAFE_MODE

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
        """Импортира модул (имплементация на BaseBridge.import_module)."""
        return super().import_module(name)

    def _import_module_internal(self, name: str) -> Any:
        """Вътрешен метод за импортиране."""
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

    @property
    def name(self) -> str:
        """Име на bridge-а."""
        return "python"

    def _initialize(self) -> bool:
        """Инициализира bridge-а."""
        # Python bridge не изисква специална инициализация
        return True

    def _import_impl(self, module_name: str) -> Any:
        """Имплементация на импортирането."""
        return self._import_module_internal(module_name)

    def _call_impl(self, name: str, args: list[Any]) -> Any:
        """Имплементация на извикването."""
        return self._call_internal(name, args)

    def _guard_value(self, v: Any) -> Any:
        if self.safe:
            # Блокирай опасни типове (модули, код-обекти, file handles)
            if isinstance(v, (types.ModuleType, types.CodeType)):
                raise RuntimeError("PY safe-mode: забранен тип резултат")
        return v

    def _call_internal(self, name: str, args: list[Any] | None) -> Any:
        """Вътрешен метод за извикване (използва се от _call_impl)."""
        name = str(name)
        args = list(args or [])

        # Обработка на instance методи: str#upper, str#lower, etc.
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

        # Обработка на str.upper, str.lower и други string методи
        # Те са instance методи, но се извикват като str.upper("hello")
        if name.startswith("str."):
            method_name = name.split(".", 1)[1]
            if not args:
                raise RuntimeError(
                    f"PY: str.{method_name} изисква поне един аргумент (string)"
                )
            string_arg = args[0]
            if not isinstance(string_arg, str):
                raise RuntimeError(
                    f"PY: str.{method_name} изисква string като първи аргумент"
                )

            method = getattr(str, method_name, None)
            if not method:
                raise RuntimeError(f"PY: методът str.{method_name} липсва")

            # Извикваме instance метода на string обекта
            res = method(string_arg)
            return self._guard_value(res)

        # Обработка на други функции/методи
        target = self._resolve(name)
        if isinstance(target, tuple) and target[0] == "instance":
            raise RuntimeError("PY: неправилен спецификатор за instance call")
        res = target(*args)
        return self._guard_value(res)

    # Задържаме стария call() метод за съвместимост
    def call(self, name: str, args: list[Any] | None = None) -> Any:
        """Публичен метод за извикване (съвместимост с BaseBridge)."""
        return super().call(name, args)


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
