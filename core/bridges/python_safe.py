"""
Безопасен Python мост (FFI v1, чернова):
- Разрешителен списък за модули (allow-list)
- Четене на конфигурация от TOML и env overrides.
- В този минимален вариант без твърди таймаути.
"""

from __future__ import annotations

import importlib
import os
from dataclasses import dataclass
from typing import Any, List

try:
    import tomllib  # py311+
    _HAS_TOMLLIB = True
except Exception:
    tomllib = None  # type: ignore[assignment]
    _HAS_TOMLLIB = False

CONFIG_PATHS = [
    os.path.expanduser("~/.config/zhar/bridge.toml"),
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "config", "bridge.toml")
    ),
]


def _load_toml(path: str) -> dict[str, Any]:
    if not os.path.exists(path):
        return {}
    if not _HAS_TOMLLIB or tomllib is None:
        return {}
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


def _load_cfg() -> dict[str, Any]:
    data: dict[str, Any] = {}
    for p in CONFIG_PATHS:
        try:
            data |= _load_toml(p)
        except Exception:
            pass
    result = data.get("py_bridge", {}) if isinstance(data, dict) else {}
    return dict(result) if result else {}


@dataclass
class SafeCfg:
    safe: bool
    allow: List[str]

    @staticmethod
    def from_env_and_file() -> "SafeCfg":
        f = _load_cfg() if isinstance(_load_cfg(), dict) else {}
        safe_env = os.environ.get("ZHAR_PY_SAFE", str(f.get("safe", "1")))
        allow_env = os.environ.get("ZHAR_PY_ALLOW", f.get("allow", "math"))
        safe = str(safe_env).lower() not in ("", "0", "false", "no")
        allow = [x.strip() for x in str(allow_env).split(",") if x.strip()]
        if not allow:
            allow = ["math"]
        return SafeCfg(safe=safe, allow=allow)


class SafePythonBridge:
    def __init__(self, cfg: SafeCfg | None = None):
        self.cfg = cfg or SafeCfg.from_env_and_file()

    def call(self, spec: str, args: list[Any] | None = None) -> Any:
        if not isinstance(args, list):
            args = [args] if args is not None else []
        parts = str(spec).split(".") if spec else []
        if not parts:
            raise RuntimeError("Празно име за повикване")
        mod_name = parts[0]
        if self.cfg.safe and mod_name not in set(self.cfg.allow):
            raise RuntimeError(
                f"Забранен модул: {mod_name}. Разрешени: {','.join(self.cfg.allow)}"
            )
        mod: Any = importlib.import_module(mod_name)
        obj: Any = mod
        for p in parts[1:]:
            obj = getattr(obj, p)
        return obj(*args)

    def import_module(self, name: str) -> Any:
        if self.cfg.safe and name.split(".")[0] not in set(self.cfg.allow):
            raise RuntimeError(f"Забранен модул: {name}")
        return importlib.import_module(name)


def get_bridge() -> SafePythonBridge:
    return SafePythonBridge()
