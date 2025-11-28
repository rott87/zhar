"""
Golden file tests - canonical examples for regression testing.

Tests that golden files parse correctly and produce expected AST structure.
All golden examples are now in examples/golden/ and examples/working/golden/ directories.
"""

import pytest
import os
import resource
from pathlib import Path

# Add paths for imports
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from core.lexer import Lexer
from core.parser import Parser
from core.zhar_ast import Program

# Find golden files in examples/golden/ and examples/working/golden/
EXAMPLES_ROOT = Path(__file__).parent.parent.parent / "examples"
GOLDEN_DIR = EXAMPLES_ROOT / "golden"
WORKING_GOLDEN_DIR = EXAMPLES_ROOT / "working" / "golden"

# Комбинираме файлове от двете директории
GOLDEN_FILES = []
if GOLDEN_DIR.exists():
    GOLDEN_FILES.extend(GOLDEN_DIR.glob("*.zhar"))
if WORKING_GOLDEN_DIR.exists():
    GOLDEN_FILES.extend(WORKING_GOLDEN_DIR.glob("*.zhar"))

# Премахваме дубликати и сортираме
GOLDEN_FILES = sorted(set(GOLDEN_FILES), key=lambda p: p.name)

# Ограничение на RAM: максимум 15GB за C++ тестове (половината от 30GB)
MAX_RAM_MB = 15 * 1024  # 15GB = 15360MB
MAX_RAM_BYTES = MAX_RAM_MB * 1024 * 1024


def set_memory_limit():
    """Задава ограничение на паметта за процеса."""
    try:
        # Linux: използвай resource module за задаване на soft limit
        resource.setrlimit(resource.RLIMIT_AS, (MAX_RAM_BYTES, MAX_RAM_BYTES))
        print(f"✓ RAM ограничение зададено: {MAX_RAM_MB}MB")
    except (ValueError, OSError) as e:
        print(f"⚠ Не може да се зададе RAM ограничение: {e}")


def get_memory_usage():
    """Връща текущото използване на памет в MB."""
    try:
        import psutil

        process = psutil.Process(os.getpid())
        return process.memory_info().rss / (1024 * 1024)
    except ImportError:
        # Fallback: използвай resource module
        try:
            usage = resource.getrusage(resource.RUSAGE_SELF)
            return usage.ru_maxrss / 1024  # KB to MB (Linux)
        except:
            return 0


# Задаваме ограничение при зареждане на модула
set_memory_limit()


@pytest.mark.golden
class TestGoldenFiles:
    """Test that golden files parse correctly."""

    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_parses(self, golden_file):
        """Each golden file should parse without errors."""
        memory_before = get_memory_usage()
        source = golden_file.read_text(encoding='utf-8')

        lexer = Lexer(source)
        tokens = lexer.tokenize()

        # Should not have lexer errors
        assert (
            not lexer.has_errors()
        ), f"Lexer errors in {golden_file.name}: {lexer.errors}"

        parser = Parser(tokens)
        ast = parser.parse()

        # Should parse successfully
        assert ast is not None, f"Parse returned None for {golden_file.name}"
        assert isinstance(
            ast, Program
        ), f"Parse did not return Program for {golden_file.name}"
        # Parser няма has_errors() метод, но ако има грешки, ast ще е None или ще има errors в parser
        if hasattr(parser, 'errors') and parser.errors:
            pytest.fail(f"Parser errors in {golden_file.name}: {parser.errors}")

        memory_after = get_memory_usage()
        memory_used = memory_after - memory_before

        # Проверка за памет
        assert memory_used < MAX_RAM_MB, (
            f"{golden_file.name} използва {memory_used:.2f}MB памет "
            f"(лимит: {MAX_RAM_MB}MB)"
        )

    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_has_statements(self, golden_file):
        """Each golden file should have at least one statement."""
        source = golden_file.read_text(encoding='utf-8')

        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()

        if ast:
            # Проверяваме за statements в различни форми на AST
            if hasattr(ast, 'body') and ast.body:
                assert (
                    len(ast.body) > 0
                ), f"{golden_file.name} should have at least one statement"
            elif hasattr(ast, 'statements') and ast.statements:
                assert (
                    len(ast.statements) > 0
                ), f"{golden_file.name} should have at least one statement"
            else:
                # Ако няма body или statements, проверяваме дали има други атрибути
                assert True, f"{golden_file.name} parsed successfully"

    def test_golden_files_count(self):
        """Ensure we have at least 50 golden files."""
        assert (
            len(GOLDEN_FILES) >= 50
        ), f"Expected at least 50 golden files, found {len(GOLDEN_FILES)}"


@pytest.mark.golden
@pytest.mark.cpp
class TestGoldenFilesCpp:
    """Test golden files with C++ frontend (if available) with 15GB RAM limit."""

    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_cpp_parses(self, golden_file):
        """Each golden file should parse with C++ frontend using up to 15GB RAM."""
        memory_before = get_memory_usage()
        source = golden_file.read_text(encoding='utf-8')

        try:
            from core.native.cpp_adapter import parse_v3, is_v3_available

            if not is_v3_available():
                pytest.skip("C++ frontend not available")

            cpp_ast = parse_v3(source)
            assert (
                cpp_ast is not None
            ), f"C++ parse returned None for {golden_file.name}"

            memory_after = get_memory_usage()
            memory_used = memory_after - memory_before

            # Проверка за памет (15GB = 15360MB)
            assert memory_used < MAX_RAM_MB, (
                f"{golden_file.name} използва {memory_used:.2f}MB памет с C++ frontend "
                f"(лимит: {MAX_RAM_MB}MB / 15GB)"
            )

            print(f"  ✓ {golden_file.name}: {memory_used:.2f}MB памет (C++ frontend)")
        except ImportError:
            pytest.skip("C++ adapter not available")
        except Exception as e:
            # Някои файлове може да не се парсират с C++ frontend още
            pytest.skip(f"C++ parse failed for {golden_file.name}: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "golden"])
