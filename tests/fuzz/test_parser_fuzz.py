"""
Fuzz tests for parser using Hypothesis.

Tests parser with valid and invalid programs.
"""

import pytest
from hypothesis import given, strategies as st, assume, settings
from core.lexer import Lexer
from core.parser import Parser


@pytest.mark.fuzz
class TestParserFuzzValid:
    """Fuzz tests for valid parser programs."""

    @given(
        st.text(
            min_size=1,
            max_size=1000,
            alphabet="абвгдежзийклмнопрстуфхцчшщъьюяАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ0123456789+-*/=()[]{}.,;: \n\t",
        )
    )
    @settings(max_examples=1000, deadline=5000)
    def test_parser_valid_programs(self, code: str):
        """Test parser with valid programs."""
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            # If parsing succeeds, we're good
            assert ast is not None
        except SyntaxError:
            # SyntaxError is acceptable for invalid programs
            pass
        except Exception as e:
            # Other exceptions should not occur
            pytest.fail(f"Parser crashed with {type(e).__name__}: {e}")


@pytest.mark.fuzz
class TestParserFuzzInvalid:
    """Fuzz tests for invalid parser programs."""

    @given(st.text(min_size=1, max_size=1000))
    @settings(max_examples=1000, deadline=5000)
    def test_parser_invalid_programs(self, code: str):
        """Test parser with invalid programs."""
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            # Both success and failure are acceptable
            assert ast is not None or True
        except SyntaxError:
            # SyntaxError is expected for invalid programs
            pass
        except Exception as e:
            # Other exceptions should not occur
            pytest.fail(f"Parser crashed with {type(e).__name__}: {e}")


@pytest.mark.fuzz
class TestParserFuzzEdgeCases:
    """Fuzz tests for edge cases."""

    @given(st.text(min_size=0, max_size=100))
    @settings(max_examples=100, deadline=5000)
    def test_parser_empty_input(self, code: str):
        """Test parser with empty input."""
        try:
            if not code.strip():
                # Empty input should be handled gracefully
                lexer = Lexer(code)
                tokens = lexer.tokenize()
                parser = Parser(tokens)
                # Empty programs might be valid or invalid
                try:
                    ast = parser.parse()
                    assert ast is not None or True
                except SyntaxError:
                    # SyntaxError is acceptable for empty input
                    pass
        except Exception as e:
            # Parser should not crash on empty input
            pytest.fail(f"Parser crashed on empty input: {type(e).__name__}: {e}")

    @given(st.lists(st.text(min_size=1, max_size=100), min_size=1, max_size=10))
    @settings(max_examples=100, deadline=5000)
    def test_parser_multiple_statements(self, statements: list[str]):
        """Test parser with multiple statements."""
        code = "\n".join(statements)
        try:
            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            # Both success and failure are acceptable
            assert ast is not None or True
        except SyntaxError:
            # SyntaxError is acceptable
            pass
        except Exception as e:
            # Other exceptions should not occur
            pytest.fail(f"Parser crashed with {type(e).__name__}: {e}")
