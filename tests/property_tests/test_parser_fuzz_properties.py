"""
Property-based and fuzz tests for parser.

Extends existing property tests with fuzz testing capabilities.
"""
import pytest
from hypothesis import given, strategies as st
from core.lexer import Lexer
from core.parser import Parser


@pytest.mark.property
@pytest.mark.fuzz
class TestParserFuzzProperties:
    """Fuzz tests for parser with property-based testing."""
    
    @given(st.text(min_size=1, max_size=1000))
    def test_parser_handles_arbitrary_input(self, text):
        """Parser should handle arbitrary text input without crashing."""
        try:
            lexer = Lexer(text)
            parser = Parser(lexer)
            # Should not raise unhandled exceptions
            result = parser.parse()
            # Result should be valid (even if it's an error AST)
            assert result is not None
        except (SyntaxError, ValueError):
            # Expected for invalid input
            pass
        except Exception as e:
            # Unexpected exceptions should be caught
            pytest.fail(f"Parser crashed on input: {text[:50]}... Error: {e}")
    
    @given(st.text(min_size=1, max_size=100))
    def test_parser_idempotency(self, code):
        """Parser should produce consistent results for same input."""
        try:
            lexer1 = Lexer(code)
            parser1 = Parser(lexer1)
            result1 = parser1.parse()
            
            lexer2 = Lexer(code)
            parser2 = Parser(lexer2)
            result2 = parser2.parse()
            
            # Results should be equivalent
            assert str(result1) == str(result2), "Parser not idempotent"
        except (SyntaxError, ValueError):
            # Expected for invalid input
            pass
    
    @given(st.lists(st.text(min_size=1, max_size=50), min_size=1, max_size=10))
    def test_parser_handles_multiple_statements(self, statements):
        """Parser should handle multiple statements."""
        code = "\n".join(statements)
        try:
            lexer = Lexer(code)
            parser = Parser(lexer)
            result = parser.parse()
            assert result is not None
        except (SyntaxError, ValueError):
            # Expected for invalid input
            pass
        except Exception as e:
            pytest.fail(f"Parser crashed on multiple statements. Error: {e}")


@pytest.mark.property
@pytest.mark.fuzz
class TestParserEdgeCases:
    """Edge case fuzz tests for parser."""
    
    @given(st.text(min_size=0, max_size=10))
    def test_parser_handles_empty_and_short_input(self, text):
        """Parser should handle empty and very short input."""
        try:
            lexer = Lexer(text)
            parser = Parser(lexer)
            result = parser.parse()
            # Should not crash
            assert result is not None or text == ""
        except Exception as e:
            if text:
                pytest.fail(f"Parser crashed on short input: {text}. Error: {e}")
    
    @given(st.text(min_size=1000, max_size=10000))
    def test_parser_handles_large_input(self, text):
        """Parser should handle large input without memory issues."""
        try:
            lexer = Lexer(text)
            parser = Parser(lexer)
            result = parser.parse()
            # Should not crash or hang
            assert result is not None
        except (SyntaxError, ValueError, MemoryError):
            # Expected for very large invalid input
            pass
        except Exception as e:
            pytest.fail(f"Parser crashed on large input. Error: {e}")

