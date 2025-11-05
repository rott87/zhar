import pytest

from core.syntax.ast import *
from core.syntax.lexer import LexError
from core.syntax.parser import ParseError, Parser, parse


def test_basic_assignment():
    prog = parse("x = 123")
    assert len(prog.body) == 1
    assert isinstance(prog.body[0], Assign)
    assert prog.body[0].name == "x"
    assert isinstance(prog.body[0].value, Number)
    assert prog.body[0].value.value == 123


def test_expression_statement():
    prog = parse('Печат("hello")')
    assert len(prog.body) == 1
    assert isinstance(prog.body[0], ExprStmt)
    expr = prog.body[0].expr
    assert isinstance(expr, Call)
    assert expr.func == "Печат"
    assert len(expr.args) == 1
    assert isinstance(expr.args[0], String)
    assert expr.args[0].value == "hello"


def test_arithmetic_expression():
    prog = parse("1 + 2 * 3")
    assert len(prog.body) == 1
    expr = prog.body[0].expr
    assert isinstance(expr, Call)
    assert expr.func == "__binop__+"
    assert len(expr.args) == 2
    assert isinstance(expr.args[0], Number)
    assert expr.args[0].value == 1
    rhs = expr.args[1]
    assert isinstance(rhs, Call)
    assert rhs.func == "__binop__*"
    assert rhs.args[0].value == 2
    assert rhs.args[1].value == 3


def test_list_literal():
    prog = parse("[1, 2, 3]")
    assert len(prog.body) == 1
    expr = prog.body[0].expr
    assert isinstance(expr, ListExpr)
    assert len(expr.elements) == 3
    assert all(isinstance(e, Number) for e in expr.elements)
    assert [e.value for e in expr.elements] == [1, 2, 3]


def test_dict_literal():
    prog = parse("{1: 'one', 2: 'two'}")
    assert len(prog.body) == 1
    expr = prog.body[0].expr
    assert isinstance(expr, DictExpr)
    assert len(expr.entries) == 2
    assert all(isinstance(k, Number) and isinstance(v, String) for k, v in expr.entries)
    assert [(k.value, v.value) for k, v in expr.entries] == [(1, "one"), (2, "two")]


def test_while_statement():
    prog = parse("while x > 0 x = x - 1 end")
    assert len(prog.body) == 1
    while_stmt = prog.body[0]
    assert isinstance(while_stmt, While)
    assert isinstance(while_stmt.cond, Call)
    assert while_stmt.cond.func == "__binop__>"
    assert len(while_stmt.body) == 1
    assert isinstance(while_stmt.body[0], Assign)


def test_nested_expressions():
    prog = parse("f((1 + 2) * [3, 4])")
    assert len(prog.body) == 1
    expr = prog.body[0].expr
    assert isinstance(expr, Call)
    assert expr.func == "f"
    assert len(expr.args) == 1


def test_multiple_statements():
    prog = parse("x = 1; y = 2\nz = 3")
    assert len(prog.body) == 3
    assert all(isinstance(stmt, Assign) for stmt in prog.body)
    assert [stmt.name for stmt in prog.body] == ["x", "y", "z"]


def test_unclosed_list():
    with pytest.raises(ParseError) as e:
        parse("[1, 2")
    assert "]" in str(e.value)


def test_unclosed_dict():
    with pytest.raises(ParseError) as e:
        parse("{1: 2")
    assert "}" in str(e.value)


def test_invalid_expression():
    with pytest.raises(LexError) as e:
        parse("1 @ 3")  # @ не е валиден оператор
    assert "Непознат символ" in str(e.value)


def test_invalid_assignment():
    with pytest.raises(ParseError) as e:
        parse("while")  # незавършен while без условие
    assert "Неочакван токен" in str(e.value)
