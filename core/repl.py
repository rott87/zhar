#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Standalone REPL/launcher без зависимост от runtime пакета.

import re
import sys
from pathlib import Path
from typing import Any, List

# Уверяваме се, че локалните модули (ast.py, compiler.py, vm.py) са първи
sys.path.insert(0, str(Path(__file__).resolve().parent))

from compiler import compile_module
from vm import VM

# ВАЖНО: това е ТВОЕТО ast.py (локално), не stdlib-ското
from zhar_ast import (
    Binary,
    BinaryOp,
    BoolLit,
    Call,
    CallArg,
    ExprStmt,
    Identifier,
    IntLit,
    Module,
    Name,
    NullLit,
    Return,
    VarDecl,
)


# --- Мини "глобали" (вградени) ---
def _builtin_print(*args, **kw):
    print(*args, **kw)


def _builtin_type(x):
    return type(x).__name__


def _builtin_assert(cond: bool, msg: str = "Assertion failed"):
    if not cond:
        raise AssertionError(msg)


def make_globals() -> dict[str, Any]:
    g: dict[str, Any] = {}
    g["print"] = _builtin_print
    g["len"] = len
    g["type"] = _builtin_type
    g["assert"] = _builtin_assert
    g["int"] = int
    g["float"] = float
    g["str"] = str
    g["bool"] = bool
    g["list"] = list
    g["tuple"] = tuple
    g["dict"] = dict
    g["range"] = range
    g["abs"] = abs
    g["min"] = min
    g["max"] = max
    g["sum"] = sum
    try:
        import math
        import random
        import time

        g["math"] = math
        g["time"] = time
        g["random"] = random
    except Exception:
        pass
    return g


# --- Мини ExecutionContext ---
class ExecutionContext:
    def __init__(self):
        self.globals = make_globals()
        self.vm = VM()

    def run_module_from_ast(self, tree: Module, filename: str = "<stdin>"):
        co = compile_module(tree, filename=filename)
        return self.vm.run_code(co, globals=self.globals)


# --- Микро-парсер за демо синтаксис ---
TOKEN = re.compile(r"\s*(?:(\d+)|([A-Za-zА-Яа-я_][A-Za-zА-Яа-я0-9_]*)|(\S))")


def parse_expr(s: str) -> Any:
    tokens: list[tuple[str, Any]] = []
    i = 0
    while i < len(s):
        m = TOKEN.match(s, i)
        if not m:
            break
        i = m.end()
        if m.group(1):
            tokens.append(("INT", int(m.group(1))))
        elif m.group(2):
            tokens.append(("ID", m.group(2)))
        else:
            tokens.append(("SYM", m.group(3)))

    def read_term(idx):
        if idx >= len(tokens):
            raise SyntaxError("очаквах израз")
        t, v = tokens[idx]
        if t == "INT":
            return IntLit(v), idx + 1
        if t == "ID":
            low = v.lower()
            if low in ("true", "истина"):
                return BoolLit(True), idx + 1
            if low in ("false", "лъжа"):
                return BoolLit(False), idx + 1
            if low in ("null", "нищо"):
                return NullLit(), idx + 1
            return Name(id=Identifier(v)), idx + 1
        if t == "SYM" and v == "(":
            node, j = read_expr(idx + 1)
            if j >= len(tokens) or tokens[j] != ("SYM", ")"):
                raise SyntaxError("липсва ')'")
            return node, j + 1
        raise SyntaxError("невалиден терм")

    def op_of(sym):
        return {
            "+": BinaryOp.ADD,
            "-": BinaryOp.SUB,
            "*": BinaryOp.MUL,
            "/": BinaryOp.DIV,
        }.get(sym)

    def read_expr(idx):
        node, i2 = read_term(idx)
        while i2 < len(tokens) and tokens[i2][0] == "SYM":
            op = op_of(tokens[i2][1])
            if not op:
                break
            rhs, i3 = read_term(i2 + 1)
            node = Binary(left=node, op=op, right=rhs)
            i2 = i3
        return node, i2

    node, j = read_expr(0)
    if j != len(tokens):
        leftover = "".join(str(v) for t, v in tokens[j:])
        raise SyntaxError(f"неочаквано: {leftover!r}")
    return node


def parse_lines_to_module(src: str) -> Module:
    body: List = []
    for raw in src.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(
            r"^(?:нека|let)\s+([A-Za-zА-Яа-я_][\wА-Яа-я_]*)\s*=\s*(.+)$",
            line,
            flags=re.I,
        )
        if m:
            body.append(
                VarDecl(name=Identifier(m.group(1)), value=parse_expr(m.group(2)))
            )
            continue
        m = re.match(r"^(?:печат|print)\s*\((.*)\)\s*$", line, flags=re.I)
        if m:
            call = Call(
                func=Name(id=Identifier("print")),
                args=[CallArg(value=parse_expr(m.group(1)))],
            )
            body.append(ExprStmt(expr=call))
            continue
        m = re.match(r"^(?:връщай|return)\s+(.+)$", line, flags=re.I)
        if m:
            body.append(Return(value=parse_expr(m.group(1))))
            continue
        raise SyntaxError(f"Неподдържан ред: {line}")
    return Module(name="<demo>", body=body)


def main():
    ctx = ExecutionContext()
    if len(sys.argv) == 2:
        path = sys.argv[1]
        src = Path(path).read_text(encoding="utf-8")
        tree = parse_lines_to_module(src)
        result = ctx.run_module_from_ast(tree, filename=path)
        if result is not None:
            print("↳ return:", result)
        return
    print("ЖАР демо REPL. Въведи ред (празен ред = край).")
    while True:
        try:
            line = input("zhar> ").strip()
        except EOFError:
            break
        if not line:
            break
        tree = parse_lines_to_module(line)
        out = ctx.run_module_from_ast(tree, filename="<repl>")
        if out is not None:
            print("↳", out)


if __name__ == "__main__":
    main()
