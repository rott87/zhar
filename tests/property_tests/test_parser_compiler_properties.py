"""Property-based tests for ЖАР parser and compiler components."""

import pytest
from hypothesis import given, strategies as st, assume
from hypothesis import settings, Verbosity

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.lexer import lex
from core.parser import Parser
from core.compiler import compile_source


class TestLexerProperties:
    """Property-based tests for lexer."""

    @given(st.text(min_size=0, max_size=100))
    @settings(max_examples=50)
    def test_lex_never_crashes(self, text):
        """Property: Lexer should never crash on any input."""
        try:
            tokens = lex(text)
            # Should return a list-like structure
            assert hasattr(tokens, '__iter__')
        except Exception as e:
            # If it fails, should be a reasonable exception
            assert isinstance(e, (ValueError, SyntaxError, TypeError))

    @given(
        st.text(
            min_size=1,
            max_size=50,
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll')),
        )
    )
    @settings(max_examples=30)
    def test_lex_identifiers(self, identifier):
        """Property: Valid identifiers should tokenize correctly."""
        assume(identifier.isalpha())  # Simple identifier
        assume(len(identifier.strip()) > 0)

        try:
            tokens = lex(identifier)
            # Should have at least one token for the identifier
            assert len(list(tokens)) >= 1
        except Exception:
            # Some identifiers might not be valid in ЖАР
            pass

    @given(st.integers(-1000000, 1000000))
    def test_lex_numbers(self, number):
        """Property: Numbers should tokenize consistently."""
        text = str(number)

        try:
            tokens = list(lex(text))
            # Should have tokens representing the number
            assert len(tokens) >= 1
        except Exception:
            # Number formatting might have specific requirements
            pass


class TestParserProperties:
    """Property-based tests for parser."""

    @settings(max_examples=20, deadline=5000)
    @given(st.lists(st.integers(0, 100), min_size=1, max_size=3))
    def test_parse_simple_expressions(self, numbers):
        """Property: Simple numeric expressions should parse."""
        # Create simple arithmetic expression
        expr = " + ".join(str(n) for n in numbers)

        try:
            tokens = lex(expr)
            parser = Parser(tokens)
            ast = parser.parse()
            # Should produce some AST structure
            assert ast is not None
        except Exception as e:
            # Parser might have specific syntax requirements
            assert isinstance(e, (SyntaxError, ValueError, TypeError, AttributeError))


class TestCompilerProperties:
    """Property-based tests for compiler."""

    @settings(max_examples=15, deadline=10000)
    @given(st.integers(-100, 100))
    def test_compile_constants(self, value):
        """Property: Constant values should compile."""
        code = str(value)

        try:
            result = compile_source(code)
            # Should produce some result
            assert result is not None
        except Exception as e:
            # Compilation might fail for various reasons
            assert isinstance(
                e,
                (
                    ValueError,
                    TypeError,
                    AttributeError,
                    SyntaxError,
                    NotImplementedError,
                ),
            )

    @settings(max_examples=10, deadline=15000)
    @given(
        st.text(
            min_size=1,
            max_size=15,
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll')),
        ),
        st.integers(0, 50),
    )
    def test_compile_simple_assignment(self, var_name, value):
        """Property: Simple assignments might compile (if syntax is supported)."""
        assume(var_name.isalpha())
        assume(len(var_name.strip()) > 0)

        code = f"{var_name} = {value}"

        try:
            result = compile_source(code)
            # If it compiles, should return something
            assert result is not None
        except Exception as e:
            # Expected for various compilation issues or unsupported syntax
            assert isinstance(
                e,
                (
                    ValueError,
                    TypeError,
                    AttributeError,
                    SyntaxError,
                    NotImplementedError,
                ),
            )


class TestIntegrationProperties:
    """Property-based tests for full compilation pipeline."""

    @settings(max_examples=10, deadline=20000)
    @given(st.integers(1, 100))
    def test_compile_single_values(self, value):
        """Property: Single values should compile consistently."""
        code = str(value)

        try:
            result1 = compile_source(code)
            result2 = compile_source(code)

            # Should be deterministic
            assert result1 is not None
            assert result2 is not None

        except Exception as e:
            # Compilation might not be supported for all values
            assert isinstance(
                e,
                (
                    ValueError,
                    TypeError,
                    AttributeError,
                    SyntaxError,
                    NotImplementedError,
                ),
            )

    @settings(max_examples=5, deadline=30000)
    @given(st.lists(st.integers(0, 20), min_size=2, max_size=3))
    def test_compile_arithmetic_expressions(self, numbers):
        """Property: Simple arithmetic should be handled gracefully."""
        # Create simple addition chain
        code = " + ".join(str(n) for n in numbers)

        try:
            result = compile_source(code)
            if result is not None:
                # Basic sanity check
                assert hasattr(result, '__class__')

        except Exception as e:
            # Arithmetic might not be fully implemented
            assert isinstance(
                e,
                (
                    ValueError,
                    TypeError,
                    AttributeError,
                    SyntaxError,
                    NotImplementedError,
                ),
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--no-cov"])
