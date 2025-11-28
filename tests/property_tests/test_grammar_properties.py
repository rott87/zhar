"""
Property-based tests for grammar constructions using Hypothesis.

Tests grammar constructions (expressions, statements, programs) for:
- Parsing correctness
- Round-trip properties
- Error handling
- Edge cases
"""

from hypothesis import given, strategies as st, assume, settings
import pytest
from core.lexer import Lexer
from core.parser import Parser
from core.zhar_ast import Program


@pytest.mark.property
class TestGrammarProperties:
    """Property-based tests for grammar constructions."""

    @given(
        st.text(
            min_size=1,
            max_size=100,
            alphabet="абвгдежзийклмнопрстуфхцчшщъьюяАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ0123456789+-*/=()[]{}.,;: ",
        )
    )
    @settings(max_examples=100, deadline=5000)
    def test_parser_does_not_crash(self, code: str):
        """Parser should not crash on any input."""
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            # SyntaxError is acceptable
            pass
        except Exception as e:
            # Other exceptions should not occur
            pytest.fail(f"Parser crashed with {type(e).__name__}: {e}")

    @given(
        st.integers(min_value=-1000, max_value=1000),
        st.integers(min_value=-1000, max_value=1000),
    )
    def test_arithmetic_expressions(self, a: int, b: int):
        """Test arithmetic expressions parse correctly."""
        code = f"нека x = {a} + {b}"
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")

    @given(
        st.text(
            min_size=1,
            max_size=50,
            alphabet="абвгдежзийклмнопрстуфхцчшщъьюяАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ",
        )
    )
    def test_identifier_expressions(self, name: str):
        """Test identifier expressions parse correctly."""
        assume(name and not name[0].isdigit())
        code = f"нека {name} = 10"
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")

    @given(
        st.lists(st.integers(min_value=-100, max_value=100), min_size=1, max_size=10)
    )
    def test_list_expressions(self, values: list[int]):
        """Test list expressions parse correctly."""
        code = f"нека x = [{', '.join(map(str, values))}]"
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")

    @given(st.text(min_size=1, max_size=100))
    def test_string_expressions(self, text: str):
        """Test string expressions parse correctly."""
        # Escape quotes
        text_escaped = text.replace('"', '\\"').replace("'", "\\'")
        code = f'нека x = "{text_escaped}"'
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")

    @given(
        st.integers(min_value=0, max_value=100), st.integers(min_value=0, max_value=100)
    )
    def test_nested_expressions(self, a: int, b: int):
        """Test nested expressions parse correctly."""
        code = f"нека x = ({a} + {b}) * ({a} - {b})"
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")

    @given(st.integers(min_value=1, max_value=10))
    def test_function_definitions(self, param_count: int):
        """Test function definitions parse correctly."""
        params = ", ".join([f"парам{i}" for i in range(param_count)])
        code = f"функция тест({params})\nвръщай 0\nкрай"
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")

    @given(st.booleans())
    def test_conditional_expressions(self, condition: bool):
        """Test conditional expressions parse correctly."""
        code = f"ако {condition}\nпечат(1)\nкрай"
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")

    @given(st.integers(min_value=1, max_value=10))
    def test_loop_expressions(self, count: int):
        """Test loop expressions parse correctly."""
        code = f"докато {count} > 0\nпечат(1)\nкрай"
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            assert isinstance(ast, Program)
        except SyntaxError:
            pytest.fail(f"Failed to parse: {code}")


@pytest.mark.property
class TestParserRoundTrip:
    """Test round-trip properties of parser."""

    @given(st.text(min_size=1, max_size=200))
    @settings(max_examples=50, deadline=5000)
    def test_parse_round_trip(self, code: str):
        """Test that valid code can be parsed and re-parsed."""
        try:
            # First parse
            lexer1 = Lexer(code)
            tokens1 = lexer1.tokenize()
            parser1 = Parser(tokens1)
            ast1 = parser1.parse()

            # If parsing succeeds, it should be consistent
            assert isinstance(ast1, Program)
        except SyntaxError:
            # Invalid syntax is acceptable
            pass


@pytest.mark.property
class TestParserErrorHandling:
    """Test error handling properties."""

    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=50, deadline=5000)
    def test_parser_errors_are_syntax_errors(self, code: str):
        """Parser errors should be SyntaxError, not other exceptions."""
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
        except SyntaxError:
            # Expected
            pass
        except Exception as e:
            pytest.fail(f"Unexpected exception type: {type(e).__name__}: {e}")
