"""
Semantic check tests for PR gates.

Tests semantic analysis and type checking for mandatory PR gates.
"""
import pytest
from core.lexer import Lexer
from core.parser import Parser
from core.semantic import semantic_check
from core.typecheck_v3 import typecheck_v3, TypecheckError


@pytest.mark.semantic
class TestSemanticCheck:
    """Semantic check tests for PR gates."""
    
    def test_semantic_check_undefined_variable(self):
        """Test semantic check detects undefined variables."""
        code = """
        нека x = y
        """
        lexer = Lexer(code)
        parser = Parser(lexer)
        prog = parser.parse()
        
        errors = semantic_check(prog)
        assert len(errors) > 0, "Should detect undefined variable 'y'"
        assert any("y" in err for err in errors), "Error should mention 'y'"
    
    def test_semantic_check_valid_code(self):
        """Test semantic check passes for valid code."""
        code = """
        нека x = 10
        нека y = x
        печат y
        """
        lexer = Lexer(code)
        parser = Parser(lexer)
        prog = parser.parse()
        
        errors = semantic_check(prog)
        assert len(errors) == 0, "Valid code should have no semantic errors"
    
    def test_typecheck_v3_type_mismatch(self):
        """Test typecheck v3 detects type mismatches."""
        code = """
        нека x = 10
        нека y = "hello"
        нека z = x + y
        """
        lexer = Lexer(code)
        parser = Parser(lexer)
        prog = parser.parse()
        
        errors = typecheck_v3(prog, strict_mode=True)
        assert len(errors) > 0, "Should detect type mismatch"
        assert any(e.error_type == "TYPE_MISMATCH" for e in errors), "Should have TYPE_MISMATCH error"
    
    def test_typecheck_v3_valid_types(self):
        """Test typecheck v3 passes for valid types."""
        code = """
        нека x = 10
        нека y = 20
        нека z = x + y
        """
        lexer = Lexer(code)
        parser = Parser(lexer)
        prog = parser.parse()
        
        errors = typecheck_v3(prog, strict_mode=True)
        # Should have no type errors for valid numeric operations
        type_errors = [e for e in errors if e.error_type == "TYPE_MISMATCH"]
        assert len(type_errors) == 0, "Valid types should have no type errors"


@pytest.mark.semantic
class TestSemanticCheckPRGates:
    """Semantic check tests for mandatory PR gates."""
    
    def test_semantic_check_fails_on_undefined(self):
        """Semantic check should fail PR gate on undefined variables."""
        code = """
        нека x = undefined_var
        """
        lexer = Lexer(code)
        parser = Parser(lexer)
        prog = parser.parse()
        
        errors = semantic_check(prog)
        assert len(errors) > 0, "Should fail PR gate on undefined variables"
    
    def test_typecheck_v3_fails_on_mismatch(self):
        """Typecheck v3 should fail PR gate on type mismatches."""
        code = """
        нека x = 10
        нека y = "hello"
        нека z = x + y
        """
        lexer = Lexer(code)
        parser = Parser(lexer)
        prog = parser.parse()
        
        errors = typecheck_v3(prog, strict_mode=True)
        critical_errors = [e for e in errors if e.error_type == "TYPE_MISMATCH"]
        assert len(critical_errors) > 0, "Should fail PR gate on type mismatches"

