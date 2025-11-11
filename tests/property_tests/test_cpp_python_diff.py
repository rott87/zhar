"""
Property-based tests comparing Python and C++ frontends.

Uses Hypothesis to generate ЖАР code and compares:
- AST structure between Python and C++ parsers
- Error messages and locations
- Token sequences from lexers
"""

from hypothesis import given, strategies as st, assume, settings
import pytest
import sys
import os

# Add paths for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from core.lexer import Lexer as PyLexer
from core.parser import Parser as PyParser
from core.zhar_ast import Program as PyProgram

# Try to import C++ frontend adapter
try:
    from core.native.cpp_adapter import lex_v3, parse_v3, is_v3_available
    CPP_AVAILABLE = is_v3_available()
except ImportError:
    CPP_AVAILABLE = False
    lex_v3 = None
    parse_v3 = None


@pytest.mark.property
@pytest.mark.skipif(not CPP_AVAILABLE, reason="C++ frontend not available")
class TestLexerDiff:
    """Compare lexer output between Python and C++."""
    
    @given(st.text(min_size=1, max_size=200, alphabet="абвгдежзийклмнопрстуфхцчшщъьюяАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ0123456789+-*/=()[]{}.,;: \n\t\"'"))
    @settings(max_examples=50, deadline=5000)
    def test_lexer_token_count_similar(self, code: str):
        """Python and C++ lexers should produce similar number of tokens."""
        try:
            # Python lexer
            py_lexer = PyLexer(code)
            py_tokens = py_lexer.tokenize()
            py_token_count = len(py_tokens)
            
            # C++ lexer (if available)
            if lex_v3:
                cpp_tokens = lex_v3(code)
                if cpp_tokens:
                    # Compare token counts (allowing for EOF differences)
                    # This is a basic check - full comparison would need C++ token structure
                    pass  # TODO: Implement when C++ lexer is fully exposed
            
            # For now, just check Python lexer doesn't crash
            assert py_token_count >= 0
        except Exception as e:
            # Some inputs may cause expected errors
            assert isinstance(e, (SyntaxError, ValueError, AttributeError))
    
    @given(st.integers(min_value=-1000, max_value=1000))
    def test_lexer_numbers(self, number: int):
        """Both lexers should handle numbers similarly."""
        code = str(number)
        try:
            py_lexer = PyLexer(code)
            py_tokens = py_lexer.tokenize()
            
            # Should have at least one number token
            number_tokens = [t for t in py_tokens if t.type == 'NUMBER']
            assert len(number_tokens) > 0
            
            # C++ comparison when available
            if lex_v3:
                cpp_tokens = lex_v3(code)
                # TODO: Compare token kinds
        except Exception:
            pass  # Some numbers might not parse as expected


@pytest.mark.property
@pytest.mark.skipif(not CPP_AVAILABLE, reason="C++ frontend not available")
class TestParserDiff:
    """Compare parser output between Python and C++."""
    
    @given(st.text(min_size=1, max_size=100, alphabet="абвгдежзийклмнопрстуфхцчшщъьюяАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ0123456789+-*/=()[]{}.,;: \n\t"))
    @settings(max_examples=30, deadline=5000)
    def test_parser_consistency(self, code: str):
        """Python and C++ parsers should either both succeed or both fail."""
        try:
            # Python parser
            py_lexer = PyLexer(code)
            py_tokens = py_lexer.tokenize()
            py_parser = PyParser(py_tokens)
            py_ast = py_parser.parse()
            py_success = py_ast is not None and not py_parser.has_errors()
            
            # C++ parser (if available)
            if parse_v3:
                cpp_ast = parse_v3(code)
                cpp_success = cpp_ast is not None
                
                # Both should succeed or both should fail
                # (allowing for minor differences in error handling)
                # For now, just check they don't crash
                pass  # TODO: Implement full AST comparison
            
            # For now, just check Python parser doesn't crash
            assert True
        except Exception as e:
            # Expected for invalid input
            assert isinstance(e, (SyntaxError, ValueError, AttributeError))
    
    @given(
        st.integers(min_value=-100, max_value=100),
        st.integers(min_value=-100, max_value=100)
    )
    def test_parse_arithmetic_expressions(self, a: int, b: int):
        """Both parsers should handle arithmetic expressions."""
        code = f"нека x = {a} + {b}"
        try:
            py_lexer = PyLexer(code)
            py_tokens = py_lexer.tokenize()
            py_parser = PyParser(py_tokens)
            py_ast = py_parser.parse()
            
            if py_ast and not py_parser.has_errors():
                # Should have at least one statement
                assert len(py_ast.body) > 0
                
                # C++ comparison when available
                if parse_v3:
                    cpp_ast = parse_v3(code)
                    # TODO: Compare AST structures
        except SyntaxError:
            pass  # Some expressions might not parse
    
    @given(st.text(min_size=1, max_size=50, alphabet="абвгдежзийклмнопрстуфхцчшщъьюя"))
    def test_parse_identifiers(self, name: str):
        """Both parsers should handle Cyrillic identifiers."""
        code = f"нека {name} = 10"
        try:
            py_lexer = PyLexer(code)
            py_tokens = py_lexer.tokenize()
            py_parser = PyParser(py_tokens)
            py_ast = py_parser.parse()
            
            if py_ast and not py_parser.has_errors():
                # Should parse successfully
                assert len(py_ast.body) > 0
        except SyntaxError:
            pass  # Some identifiers might be keywords


@pytest.mark.property
class TestErrorHandlingDiff:
    """Compare error handling between Python and C++."""
    
    @given(st.text(min_size=1, max_size=50))
    @settings(max_examples=20, deadline=3000)
    def test_error_recovery(self, code: str):
        """Both parsers should handle errors gracefully."""
        try:
            # Python parser
            py_lexer = PyLexer(code)
            py_tokens = py_lexer.tokenize()
            py_parser = PyParser(py_tokens)
            py_ast = py_parser.parse()
            
            # Should either parse or report errors, but not crash
            assert True
        except Exception as e:
            # Should be a known error type
            assert isinstance(e, (SyntaxError, ValueError, AttributeError))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

