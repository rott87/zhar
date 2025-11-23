import pytest

from core.syntax.lexer import LexError, Tok, tokenize


def test_basic_tokens():
    src = "x = 123"
    tokens = list(tokenize(src))
    assert len(tokens) == 4  # x, =, 123, EOF
    assert tokens[0] == Tok("IDENT", "x", 1, 1)
    assert tokens[1] == Tok("OP", "=", 1, 3)
    assert tokens[2] == Tok("NUMBER", "123", 1, 5)
    assert tokens[3] == Tok("EOF", "", 1, 8)


def test_string_tokens():
    src = "\"hello\" 'world'"
    tokens = list(tokenize(src))
    assert len(tokens) == 3  # "hello", 'world', EOF
    assert tokens[0] == Tok("STRING", "hello", 1, 1)
    assert tokens[1] == Tok("STRING", "world", 1, 9)


def test_operator_tokens():
    src = "a + b - c * d / e % f"
    tokens = list(tokenize(src))
    ops = [t for t in tokens if t.kind == "OP"]
    assert len(ops) == 5  # +, -, *, /, %
    assert [op.value for op in ops] == ["+", "-", "*", "/", "%"]


def test_comparison_tokens():
    src = "a < b > c <= d >= e == f != g"
    tokens = list(tokenize(src))
    ops = [t for t in tokens if t.kind == "OP"]
    assert len(ops) == 6  # <, >, <=, >=, ==, !=
    assert [op.value for op in ops] == ["<", ">", "<=", ">=", "==", "!="]


def test_bracket_tokens():
    src = "a[1] {x: y} (2 + 3)"
    tokens = list(tokenize(src))
    brackets = [t.kind for t in tokens if t.kind in "[]{}()"]
    assert brackets == ["[", "]", "{", "}", "(", ")"]


def test_cyrillic_identifier():
    src = "Печат(123)"
    tokens = list(tokenize(src))
    # "Печат" е ключова дума (PRINT), не идентификатор
    assert tokens[0] == Tok("PRINT", "Печат", 1, 1)
    assert tokens[1] == Tok("(", "(", 1, 6)
    assert tokens[2] == Tok("NUMBER", "123", 1, 7)
    assert tokens[3] == Tok(")", ")", 1, 10)


def test_multiline_tokens():
    src = "x = 1\ny = 2"
    tokens = list(tokenize(src))
    assert tokens[0] == Tok("IDENT", "x", 1, 1)
    assert tokens[3] == Tok("IDENT", "y", 2, 1)


def test_comments():
    src = """x = 1  # comment
    y = 2  // another comment
    z = 3"""
    tokens = list(tokenize(src))
    assert len([t for t in tokens if t.kind == "NUMBER"]) == 3


def test_string_escape():
    src = r'"hello\n\t\"world\""'
    tokens = list(tokenize(src))
    assert tokens[0] == Tok("STRING", 'hello\n\t"world"', 1, 1)


def test_invalid_token():
    with pytest.raises(LexError) as e:
        list(tokenize("x = @"))
    assert "Непознат символ" in str(e.value)


def test_unclosed_string():
    with pytest.raises(LexError) as e:
        list(tokenize('"unclosed'))
    assert "Незатворен низ" in str(e.value)


def test_invalid_escape():
    with pytest.raises(LexError) as e:
        list(tokenize('"test\\'))  # незавършен escape sequence
    assert "Незаконен escape" in str(e.value)
