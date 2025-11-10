"""
Tests for Parser/Optimizer None access safety.

Ensures no None access errors in compilation pipeline.
"""
import pytest
from core.parser import Parser
from core.lexer import Lexer
from core.optimizer import Optimizer
from core.compiler import Compiler


@pytest.mark.critical
class TestParserNoneAccess:
    """Test parser None access safety."""
    
    def test_parser_peek_safe(self):
        """Test _peek_safe() handles None correctly."""
        code = "нека x = 10"
        lexer = Lexer(code)
        parser = Parser(lexer.tokenize())
        
        # Should not raise on None
        try:
            ast = parser.parse()
            assert ast is not None
        except SyntaxError as e:
            # SyntaxError is acceptable, but not None access
            assert "None" not in str(e), f"None access error: {e}"
    
    def test_parser_empty_input(self):
        """Test parser handles empty input."""
        code = ""
        lexer = Lexer(code)
        parser = Parser(lexer.tokenize())
        
        try:
            ast = parser.parse()
            assert ast is not None
        except SyntaxError:
            # SyntaxError is acceptable for empty input
            pass
    
    def test_parser_incomplete_expression(self):
        """Test parser handles incomplete expressions."""
        code = "нека x ="
        lexer = Lexer(code)
        parser = Parser(lexer.tokenize())
        
        try:
            ast = parser.parse()
            # Should either parse or raise SyntaxError, not None access
        except SyntaxError as e:
            assert "None" not in str(e), f"None access error: {e}"
    
    def test_parser_unexpected_token(self):
        """Test parser handles unexpected tokens."""
        code = "нека x = )"
        lexer = Lexer(code)
        parser = Parser(lexer.tokenize())
        
        try:
            ast = parser.parse()
        except SyntaxError as e:
            assert "None" not in str(e), f"None access error: {e}"


@pytest.mark.critical
class TestOptimizerNoneAccess:
    """Test optimizer None access safety."""
    
    def test_optimizer_none_arg(self):
        """Test optimizer handles None arg correctly."""
        from core.compiler import Code, Instruction
        
        # Create code with None arg
        code = Code(
            instrs=[Instruction("LOAD_CONST", None)],
            consts=[],
            names=[],
        )
        
        optimizer = Optimizer()
        
        try:
            optimized = optimizer.optimize(code)
            assert optimized is not None
        except (IndexError, TypeError, AttributeError) as e:
            # These are acceptable, but should be handled gracefully
            assert "None" not in str(e) or "arg" in str(e).lower(), \
                f"Unexpected None access: {e}"
    
    def test_optimizer_empty_code(self):
        """Test optimizer handles empty code."""
        from core.compiler import Code
        
        code = Code(instrs=[], consts=[], names=[])
        optimizer = Optimizer()
        
        try:
            optimized = optimizer.optimize(code)
            assert optimized is not None
        except Exception as e:
            assert "None" not in str(e), f"None access error: {e}"


@pytest.mark.critical
class TestTypeErrors:
    """Test type error handling in compilation pipeline."""
    
    def test_parser_type_errors(self):
        """Test parser handles type errors correctly."""
        code = "нека x = 10 + \"hello\""
        lexer = Lexer(code)
        parser = Parser(lexer.tokenize())
        
        try:
            ast = parser.parse()
            # Parser should parse, type checking happens later
            assert ast is not None
        except SyntaxError as e:
            assert "None" not in str(e), f"None access error: {e}"
    
    def test_compiler_type_errors(self):
        """Test compiler handles type errors correctly."""
        code = "нека x = 10 + \"hello\""
        lexer = Lexer(code)
        parser = Parser(lexer.tokenize())
        compiler = Compiler()
        
        try:
            bytecode = compiler.compile(parser.parse())
            assert bytecode is not None
        except Exception as e:
            # Type errors should be caught, not cause None access
            assert "None" not in str(e), f"None access error: {e}"

