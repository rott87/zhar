import os

import pytest

from core.syntax.ast import *
from core.syntax.parser import parse


def read_example(name):
    path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
        "examples",
        name,
    )
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_hello_example():
    src = read_example("basic/ex01_hello.zhar")
    prog = parse(src)
    assert len(prog.body) == 1
    stmt = prog.body[0]
    assert isinstance(stmt, ExprStmt)
    call = stmt.expr
    assert isinstance(call, Call)
    assert call.func == "Печат"
    assert len(call.args) == 1
    assert isinstance(call.args[0], String)


def test_arithmetic_example():
    src = read_example("basic/ex02_arith_basic.zhar")
    prog = parse(src)
    assert len(prog.body) == 1
    stmt = prog.body[0]
    assert isinstance(stmt, ExprStmt)
    call = stmt.expr
    assert isinstance(call, Call)
    assert call.func == "Печат"


def test_vars_example():
    src = read_example("basic/ex04_vars_sum.zhar")
    prog = parse(src)
    for stmt in prog.body:
        if isinstance(stmt, Assign):
            assert isinstance(stmt.name, str)
            assert isinstance(stmt.value, (Number, Call, Name))
        elif isinstance(stmt, ExprStmt):
            assert isinstance(stmt.expr, Call)


def test_string_concat_example():
    src = read_example("basic/ex05_strings_concat.zhar")
    prog = parse(src)
    assert len(prog.body) > 0
    for stmt in prog.body:
        assert isinstance(stmt, ExprStmt)
        assert isinstance(stmt.expr, Call)


def test_unicode_example():
    src = read_example("basic/ex06_unicode.zhar")
    prog = parse(src)
    assert len(prog.body) > 0
    # Проверяваме че всички Unicode идентификатори са запазени правилно
    for stmt in prog.body:
        if isinstance(stmt, ExprStmt) and isinstance(stmt.expr, Call):
            assert stmt.expr.func in ("Печат", "Печати", "Print")


def test_list_example():
    src = read_example("basic/ex07_list_len.zhar")
    prog = parse(src)
    assert len(prog.body) > 0
    has_list = False
    for stmt in prog.body:
        if isinstance(stmt, ExprStmt):
            expr = stmt.expr
            if isinstance(expr, ListExpr):
                has_list = True
                break
    assert has_list, "Expected to find a list expression"


def test_math_example():
    src = read_example("basic/ex08_math_sqrt.zhar")
    prog = parse(src)
    assert len(prog.body) > 0
    has_math = False
    for stmt in prog.body:
        if isinstance(stmt, ExprStmt):
            expr = stmt.expr
            if isinstance(expr, Call) and expr.func in ("корен", "sqrt"):
                has_math = True
                break
    assert has_math, "Expected to find a math function call"


def test_comparison_example():
    src = read_example("basic/ex11_comparisons.zhar")
    prog = parse(src)
    assert len(prog.body) > 0
    has_comparison = False
    for stmt in prog.body:
        if isinstance(stmt, ExprStmt):
            expr = stmt.expr
            if isinstance(expr, Call) and expr.func.startswith("__binop__"):
                if expr.func[len("__binop__") :] in ("==", "!=", "<", ">", "<=", ">="):
                    has_comparison = True
                    break
    assert has_comparison, "Expected to find a comparison operator"
