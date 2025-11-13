"""
Golden file tests - canonical examples for regression testing.

Tests that golden files parse correctly and produce expected AST structure.
All golden examples are now in examples/golden/ directory.
"""

import pytest
import os
from pathlib import Path

# Add paths for imports
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from core.lexer import Lexer
from core.parser import Parser
from core.zhar_ast import Program

# Find golden files in examples/golden/
GOLDEN_DIR = Path(__file__).parent.parent.parent / "examples" / "golden"
GOLDEN_FILES = list(GOLDEN_DIR.glob("*.zhar")) if GOLDEN_DIR.exists() else []


@pytest.mark.golden
class TestGoldenFiles:
    """Test that golden files parse correctly."""
    
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_parses(self, golden_file):
        """Each golden file should parse without errors."""
        source = golden_file.read_text(encoding='utf-8')
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        # Should not have lexer errors
        assert not lexer.has_errors(), f"Lexer errors in {golden_file.name}: {lexer.errors}"
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        # Should parse successfully
        assert ast is not None, f"Parse returned None for {golden_file.name}"
        assert isinstance(ast, Program), f"Parse did not return Program for {golden_file.name}"
        assert not parser.has_errors(), f"Parser errors in {golden_file.name}: {parser.errors}"
    
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_has_statements(self, golden_file):
        """Each golden file should have at least one statement."""
        source = golden_file.read_text(encoding='utf-8')
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        
        if ast:
            assert len(ast.body) > 0, f"{golden_file.name} should have at least one statement"
    
    def test_golden_files_count(self):
        """Ensure we have at least 50 golden files."""
        assert len(GOLDEN_FILES) >= 50, (
            f"Expected at least 50 golden files, found {len(GOLDEN_FILES)}"
        )


@pytest.mark.golden
@pytest.mark.cpp
class TestGoldenFilesCpp:
    """Test golden files with C++ frontend (if available)."""
    
    @pytest.mark.skipif(True, reason="C++ frontend integration pending")
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_cpp_parses(self, golden_file):
        """Each golden file should parse with C++ frontend."""
        source = golden_file.read_text(encoding='utf-8')
        
        try:
            from core.native.cpp_adapter import parse_v3, is_v3_available
            
            if not is_v3_available():
                pytest.skip("C++ frontend not available")
            
            cpp_ast = parse_v3(source)
            assert cpp_ast is not None, f"C++ parse returned None for {golden_file.name}"
        except ImportError:
            pytest.skip("C++ adapter not available")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "golden"])
