"""
Performance tests for golden files - ensure execution under 1 second.

Validates that all golden files execute within performance thresholds.
"""

import pytest
import time
from pathlib import Path
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from core.lexer import Lexer
from core.parser import Parser
from core.bg_interpreter import BGInterpreter

# Find golden files
GOLDEN_DIR = Path(__file__).parent.parent.parent / "examples" / "golden"
GOLDEN_FILES = list(GOLDEN_DIR.glob("*.zhar")) if GOLDEN_DIR.exists() else []

# Performance thresholds
MAX_EXECUTION_TIME = 1.0  # seconds
MAX_PARSE_TIME = 0.1      # seconds
MAX_LEX_TIME = 0.05       # seconds


@pytest.mark.golden
@pytest.mark.performance
class TestGoldenPerformance:
    """Performance tests for golden files."""
    
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_lex_performance(self, golden_file):
        """Each golden file should lex in under MAX_LEX_TIME."""
        source = golden_file.read_text(encoding='utf-8')
        
        start = time.perf_counter()
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        elapsed = time.perf_counter() - start
        
        assert elapsed < MAX_LEX_TIME, (
            f"Lexing {golden_file.name} took {elapsed:.3f}s (max: {MAX_LEX_TIME}s)"
        )
    
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_parse_performance(self, golden_file):
        """Each golden file should parse in under MAX_PARSE_TIME."""
        source = golden_file.read_text(encoding='utf-8')
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        start = time.perf_counter()
        parser = Parser(tokens)
        ast = parser.parse()
        elapsed = time.perf_counter() - start
        
        assert elapsed < MAX_PARSE_TIME, (
            f"Parsing {golden_file.name} took {elapsed:.3f}s (max: {MAX_PARSE_TIME}s)"
        )
    
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_execution_performance(self, golden_file):
        """Each golden file should execute in under MAX_EXECUTION_TIME."""
        source = golden_file.read_text(encoding='utf-8')
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        
        if not ast:
            pytest.skip(f"Cannot parse {golden_file.name}")
        
        interpreter = BGInterpreter()
        
        start = time.perf_counter()
        try:
            interpreter.interpret(ast)
        except Exception as e:
            # Някои golden файлове може да имат грешки при изпълнение
            # но все пак трябва да се изпълнят бързо
            pass
        elapsed = time.perf_counter() - start
        
        assert elapsed < MAX_EXECUTION_TIME, (
            f"Execution of {golden_file.name} took {elapsed:.3f}s "
            f"(max: {MAX_EXECUTION_TIME}s)"
        )
    
    def test_all_golden_files_performance_summary(self):
        """Summary test for all golden files performance."""
        results = {
            "lex": [],
            "parse": [],
            "execute": [],
        }
        
        for golden_file in GOLDEN_FILES:
            source = golden_file.read_text(encoding='utf-8')
            
            # Lex performance
            start = time.perf_counter()
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            lex_time = time.perf_counter() - start
            results["lex"].append((golden_file.name, lex_time))
            
            # Parse performance
            start = time.perf_counter()
            parser = Parser(tokens)
            ast = parser.parse()
            parse_time = time.perf_counter() - start
            results["parse"].append((golden_file.name, parse_time))
            
            # Execution performance
            if ast:
                interpreter = BGInterpreter()
                start = time.perf_counter()
                try:
                    interpreter.interpret(ast)
                except Exception:
                    pass
                exec_time = time.perf_counter() - start
                results["execute"].append((golden_file.name, exec_time))
        
        # Print summary
        print("\n📊 Golden Files Performance Summary:")
        print(f"   Total files: {len(GOLDEN_FILES)}")
        
        if results["lex"]:
            avg_lex = sum(t for _, t in results["lex"]) / len(results["lex"])
            max_lex = max(t for _, t in results["lex"])
            print(f"   Lex: avg={avg_lex:.3f}s, max={max_lex:.3f}s")
        
        if results["parse"]:
            avg_parse = sum(t for _, t in results["parse"]) / len(results["parse"])
            max_parse = max(t for _, t in results["parse"])
            print(f"   Parse: avg={avg_parse:.3f}s, max={max_parse:.3f}s")
        
        if results["execute"]:
            avg_exec = sum(t for _, t in results["execute"]) / len(results["execute"])
            max_exec = max(t for _, t in results["execute"])
            print(f"   Execute: avg={avg_exec:.3f}s, max={max_exec:.3f}s")
        
        # Assertions
        if results["lex"]:
            assert all(t < MAX_LEX_TIME for _, t in results["lex"]), \
                "Some files exceed MAX_LEX_TIME"
        
        if results["parse"]:
            assert all(t < MAX_PARSE_TIME for _, t in results["parse"]), \
                "Some files exceed MAX_PARSE_TIME"
        
        if results["execute"]:
            assert all(t < MAX_EXECUTION_TIME for _, t in results["execute"]), \
                "Some files exceed MAX_EXECUTION_TIME"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "golden and performance"])

