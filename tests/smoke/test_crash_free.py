"""
Crash-free rate tests for smoke tests and REPL.

Tests ensure crash-free rate ≥99.9% on smoke tests and REPL.
"""
import pytest
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any
import statistics


@pytest.mark.smoke
class TestCrashFreeRate:
    """Test crash-free rate for smoke tests and REPL."""
    
    def test_smoke_tests_crash_free(self):
        """Test smoke tests crash-free rate."""
        # Run smoke tests multiple times
        iterations = 1000
        crashes = 0
        total = 0
        
        for _ in range(iterations):
            try:
                # Run a simple smoke test
                result = subprocess.run(
                    [sys.executable, "-m", "pytest", "tests/smoke/", "-v", "-x"],
                    capture_output=True,
                    timeout=30,
                    cwd=Path.cwd(),
                )
                total += 1
                if result.returncode != 0:
                    crashes += 1
            except subprocess.TimeoutExpired:
                crashes += 1
                total += 1
            except Exception:
                crashes += 1
                total += 1
        
        # Calculate crash-free rate
        crash_free_rate = (total - crashes) / total if total > 0 else 0.0
        
        # Assert crash-free rate ≥99.9%
        assert crash_free_rate >= 0.999, \
            f"Crash-free rate {crash_free_rate:.3f} < 99.9% (crashes: {crashes}/{total})"
    
    def test_repl_crash_free(self):
        """Test REPL crash-free rate."""
        # Run REPL with various inputs
        iterations = 1000
        crashes = 0
        total = 0
        
        test_inputs = [
            "нека x = 10",
            "печат(10)",
            "функция тест()\nвръщай 0\nкрай",
            "ако истина\nпечат(1)\nкрай",
            "докато лъжа\nпечат(1)\nкрай",
        ]
        
        for _ in range(iterations):
            for test_input in test_inputs:
                try:
                    # Run REPL with test input
                    result = subprocess.run(
                        [sys.executable, "-m", "cli.zhar", "repl"],
                        input=test_input.encode(),
                        capture_output=True,
                        timeout=10,
                        cwd=Path.cwd(),
                    )
                    total += 1
                    if result.returncode != 0:
                        crashes += 1
                except subprocess.TimeoutExpired:
                    crashes += 1
                    total += 1
                except Exception:
                    crashes += 1
                    total += 1
        
        # Calculate crash-free rate
        crash_free_rate = (total - crashes) / total if total > 0 else 0.0
        
        # Assert crash-free rate ≥99.9%
        assert crash_free_rate >= 0.999, \
            f"REPL crash-free rate {crash_free_rate:.3f} < 99.9% (crashes: {crashes}/{total})"
    
    def test_parser_crash_free(self):
        """Test parser crash-free rate."""
        from core.lexer import Lexer
        from core.parser import Parser
        
        # Test with various inputs
        test_inputs = [
            "нека x = 10",
            "печат(10)",
            "функция тест()\nвръщай 0\nкрай",
            "ако истина\nпечат(1)\nкрай",
            "докато лъжа\nпечат(1)\nкрай",
            "",  # Empty input
            "невалиден код",  # Invalid code
        ]
        
        crashes = 0
        total = 0
        
        for _ in range(1000):
            for test_input in test_inputs:
                try:
                    lexer = Lexer(test_input)
                    tokens = lexer.tokenize()
                    parser = Parser(tokens)
                    _ = parser.parse()
                    total += 1
                except SyntaxError:
                    # SyntaxError is acceptable
                    total += 1
                except Exception:
                    crashes += 1
                    total += 1
        
        # Calculate crash-free rate
        crash_free_rate = (total - crashes) / total if total > 0 else 0.0
        
        # Assert crash-free rate ≥99.9%
        assert crash_free_rate >= 0.999, \
            f"Parser crash-free rate {crash_free_rate:.3f} < 99.9% (crashes: {crashes}/{total})"
    
    def test_vm_crash_free(self):
        """Test VM crash-free rate."""
        from core.lexer import Lexer
        from core.parser import Parser
        from core.compiler import compile_to_vm
        from core.convert import convert_to_vm_tuple
        from core.vm import VM
        
        # Test with various inputs
        test_inputs = [
            "нека x = 10",
            "печат(10)",
            "функция тест()\nвръщай 0\nкрай",
        ]
        
        crashes = 0
        total = 0
        
        for _ in range(1000):
            for test_input in test_inputs:
                try:
                    lexer = Lexer(test_input)
                    parser = Parser(lexer.tokenize())
                    prog = parser.parse()
                    tuple_ast = convert_to_vm_tuple(prog)
                    bytecode = compile_to_vm(tuple_ast)
                    vm = VM()
                    _ = vm.run_module(bytecode)
                    total += 1
                except Exception:
                    crashes += 1
                    total += 1
        
        # Calculate crash-free rate
        crash_free_rate = (total - crashes) / total if total > 0 else 0.0
        
        # Assert crash-free rate ≥99.9%
        assert crash_free_rate >= 0.999, \
            f"VM crash-free rate {crash_free_rate:.3f} < 99.9% (crashes: {crashes}/{total})"

