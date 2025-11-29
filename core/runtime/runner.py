from __future__ import annotations

from pathlib import Path

from ..compiler import compile_source


def run_file(path: str) -> None:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Не е намерен файл: {p}")
    src = p.read_text(encoding="utf-8")
    run_source(src, filename=str(p))


def run_source(src: str, filename: str = "<stdin>") -> None:
    program = compile_source(src, filename)  # type: ignore[misc]  # Legacy API
    program()
