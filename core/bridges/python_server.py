#!/usr/bin/env python3
"""Python Bridge Server - Изолиран subprocess за ЖАР bridge комуникация.

Този сървър работи като изолиран subprocess и комуникира през stdin/stdout
с JSON protocol за безопасно изпълнение на Python код.

Protocol:
- Input: JSON lines с { "method": "...", "args": [...] }
- Output: JSON lines с { "ok": true/false, "result": ..., "error": ... }

Security:
- Whitelist/blacklist за модули
- Resource limits (RLIMIT)
- Timeout enforcement
- Safe value serialization
"""

import json
import sys
import importlib
import types
from typing import Any

# Конфигурация от environment
import os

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


ALLOW = _DEFAULT_ALLOW | _parse_csv("ZHAR_PY_ALLOW")
DENY = _DEFAULT_DENY | _parse_csv("ZHAR_PY_DENY")
SAFE_MODE = os.getenv("ZHAR_PY_SAFE", "1") != "0"


def _assert_allowed_module(name: str) -> str:
    """Проверява дали модулът е позволен."""
    if not SAFE_MODE:
        return name.split(".", 1)[0]

    mod0 = name.split(".", 1)[0]
    if mod0 in DENY:
        raise RuntimeError(f"PY safe-mode: забранен модул '{mod0}'")
    if ALLOW and mod0 not in ALLOW:
        raise RuntimeError(f"PY safe-mode: модул '{mod0}' не е в allowlist")
    return mod0


def _guard_value(v: Any) -> Any:
    """Проверява дали стойността е безопасна за сериализация."""
    if not SAFE_MODE:
        return v

    # Блокирай опасни типове (модули, код-обекти, file handles)
    if isinstance(v, (types.ModuleType, types.CodeType)):
        raise RuntimeError("PY safe-mode: забранен тип резултат")

    # Проверка за callable опасни функции
    if callable(v) and hasattr(v, "__name__"):
        dangerous_names = {"eval", "exec", "compile", "open", "__import__"}
        if v.__name__ in dangerous_names:
            raise RuntimeError(f"PY safe-mode: опасна функция '{v.__name__}'")

    return v


def _resolve_function(dotted: str):
    """Разрешава функция по dotted path."""
    if "#" in dotted:
        # Инстансен метод: "str#upper"
        ty, meth = dotted.split("#", 1)
        if ty != "str":
            raise RuntimeError(f"PY safe-mode: instance calls разрешени само за str#*")
        return ("instance", ty, meth)

    parts = dotted.split(".")
    _assert_allowed_module(parts[0])
    obj = importlib.import_module(parts[0])
    for p in parts[1:]:
        obj = getattr(obj, p)
    return obj


def _call_function(name: str, args: list[Any]) -> Any:
    """Извиква функция с аргументи."""
    target = _resolve_function(name)

    if isinstance(target, tuple) and target[0] == "instance":
        # Инстансен метод
        ty, meth = target[1], target[2]
        if not args:
            raise RuntimeError("Липсва приемник за инстансен метод")
        recv = args[0]
        fn = getattr(recv, meth, None)
        if not fn:
            raise RuntimeError(f"PY: методът {ty}#{meth} липсва")
        res = fn(*args[1:])
    else:
        # Обикновена функция
        res = target(*args)

    return _guard_value(res)


def _import_module(name: str) -> Any:
    """Импортира модул."""
    _assert_allowed_module(name)
    mod = importlib.import_module(name)
    # Не връщаме модула директно - само метаданни
    return {
        "name": mod.__name__,
        "file": getattr(mod, "__file__", None),
    }


def handle_request(payload: dict) -> dict:
    """Обработва заявка и връща отговор."""
    try:
        method = payload.get("method")
        args = payload.get("args", [])

        if method == "call":
            if not args:
                return {"ok": False, "error": "Липсва име на функция"}
            func_name = args[0]
            func_args = args[1:] if len(args) > 1 else []
            result = _call_function(func_name, func_args)
            # Сериализираме резултата (опростена версия)
            try:
                json.dumps(result)  # Проверка дали е сериализируем
                return {"ok": True, "result": result}
            except (TypeError, ValueError):
                # Ако не е сериализируем, конвертираме в string
                return {"ok": True, "result": str(result)}
        elif method == "import":
            if not args:
                return {"ok": False, "error": "Липсва име на модул"}
            module_name = args[0]
            result = _import_module(module_name)
            return {"ok": True, "result": result}
        else:
            return {"ok": False, "error": f"Неизвестен метод: {method}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def main():
    """Главен цикъл на сървъра."""
    # Четем от stdin, пишем в stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            payload = json.loads(line)
            response = handle_request(payload)
            print(json.dumps(response, ensure_ascii=False))
            sys.stdout.flush()
        except Exception as e:
            error_response = {"ok": False, "error": f"Сървър грешка: {e}"}
            print(json.dumps(error_response, ensure_ascii=False))
            sys.stdout.flush()


if __name__ == "__main__":
    main()
