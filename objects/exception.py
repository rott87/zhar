#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
exception.py — Йерархия и помощници за изключения в ЖАР.

Цели:
 - Единен корен ZharError и подтипове по подсистема (синтаксис, компилация, изпълнение).
 - Лек опис на местоположение (SourceSpan) и трасета (ZharTracebackFrame).
 - Помощници: make_traceback(), wrap_exception(), format_traceback().

Интеграция:
 - В parser/lexer: вдигай SyntaxErrorZ.
 - В compiler.py: вдигай CompileErrorZ.
 - В VM: вдигай/опаковай RuntimeErrorZ; замени вътрешния _wrap_exception с wrap_exception().
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, List, Optional

# =========================
# Местоположение в сорс
# =========================


@dataclass(frozen=True)
class SourcePos:
    line: int
    col: int


@dataclass(frozen=True)
class SourceSpan:
    filename: str = "<stdin>"
    start: Optional[SourcePos] = None
    end: Optional[SourcePos] = None

    def short(self) -> str:
        if self.start is None:
            return self.filename
        return f"{self.filename}:{self.start.line}:{self.start.col}"


# =========================
# Трасе (облегчено)
# =========================


@dataclass
class ZharTracebackFrame:
    filename: str
    funcname: str
    lineno: int


def format_traceback(frames: Iterable[ZharTracebackFrame]) -> str:
    lines = ["Traceback (most recent call last):"]
    for fr in frames:
        lines.append(f'  File "{fr.filename}", line {fr.lineno}, in {fr.funcname}')
    return "\n".join(lines)


# =========================
# Йерархия от изключения
# =========================


class ZharError(Exception):
    """Корен на всички изключения в ЖАР."""

    def __init__(
        self,
        message: str = "",
        span: Optional[SourceSpan] = None,
        frames: Optional[List[ZharTracebackFrame]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.span = span
        self.frames = frames or []

    def __str__(self) -> str:
        loc = f" at {self.span.short()}" if self.span else ""
        if self.frames:
            return f"{format_traceback(self.frames)}\n{self.__class__.__name__}: {self.message}{loc}"
        return f"{self.__class__.__name__}: {self.message}{loc}"


# Синтактични/фронтенд
class SyntaxErrorZ(ZharError):
    pass


class LexErrorZ(ZharError):
    pass


# Компилация
class CompileErrorZ(ZharError):
    pass


class TypeCheckErrorZ(CompileErrorZ):
    pass


# Рънтайм
class RuntimeErrorZ(ZharError):
    pass


class NameErrorZ(RuntimeErrorZ):
    pass


class AttrErrorZ(RuntimeErrorZ):
    pass


class IndexErrorZ(RuntimeErrorZ):
    pass


class KeyErrorZ(RuntimeErrorZ):
    pass


class DivisionByZeroZ(RuntimeErrorZ):
    pass


class TypeErrorZ(RuntimeErrorZ):
    pass


class ValueErrorZ(RuntimeErrorZ):
    pass


class ImportErrorZ(RuntimeErrorZ):
    pass


class AssertionErrorZ(RuntimeErrorZ):
    pass


class NotImplementedZ(RuntimeErrorZ):
    pass


# =========================
# Помощници
# =========================


def make_traceback(vm: Any) -> List[ZharTracebackFrame]:
    """
    Извлича „леко“ трасе от VM:
     - за всеки кадър: (filename, funcname, lineno от текущата инструкция)
    VM трябва да има frames; всеки frame: .code (CodeObject), .pc, .code.name, .code.filename, .bytecode[pc].lineno.
    """
    frames: List[ZharTracebackFrame] = []
    try:
        for fr in getattr(vm, "frames", []):
            code = getattr(fr, "code", None)
            if not code:
                continue
            pc = getattr(fr, "pc", 0)
            lineno = 0
            try:
                insn = code.bytecode[pc - 1] if pc > 0 else code.bytecode[0]
                lineno = getattr(insn, "lineno", 0)
            except Exception:
                pass
            frames.append(
                ZharTracebackFrame(
                    filename=getattr(code, "filename", "<unknown>"),
                    funcname=getattr(code, "name", "<module>"),
                    lineno=lineno,
                )
            )
    except Exception:
        # Не допускаме проблем в диагностика да скрие оригиналната грешка.
        return []
    return frames


def wrap_exception(
    exc: Any, *, vm: Any = None, span: Optional[SourceSpan] = None
) -> ZharError:
    """
    Превръща произволен обект/изключение в ZharError, добавяйки трасето от VM (ако е подаден).
    - Ако е вече ZharError → добавя кадри (ако липсват) и връща.
    - Ако е Python Exception → мапва към съответен подтип.
    - Ако е произволна стойност → опакова в RuntimeErrorZ(str(value)).
    """
    if isinstance(exc, ZharError):
        if vm and not exc.frames:
            exc.frames = make_traceback(vm)
        if span and not exc.span:
            exc.span = span
        return exc

    msg = str(exc)
    frames = make_traceback(vm) if vm else []

    # Мапинг от стандартни Python изключения
    mapping = [
        (ZeroDivisionError, DivisionByZeroZ),
        (KeyError, KeyErrorZ),
        (IndexError, IndexErrorZ),
        (AttributeError, AttrErrorZ),
        (NameError, NameErrorZ),
        (TypeError, TypeErrorZ),
        (ValueError, ValueErrorZ),
        (ImportError, ImportErrorZ),
        (AssertionError, AssertionErrorZ),
        (NotImplementedError, NotImplementedZ),
        (Exception, RuntimeErrorZ),
        (BaseException, RuntimeErrorZ),
    ]
    for py_type, z_type in mapping:
        if isinstance(exc, py_type):
            return z_type(msg, span=span, frames=frames)

    # Непознат тип (не-Exception) — опаковаме
    return RuntimeErrorZ(msg, span=span, frames=frames)
