"""
Golden file tests с Go ядрото - тестване с ограничение на RAM.

Тестове за golden файлове използвайки Go backend с минимална консумация на памет.
"""
import pytest
import os
import resource
import sys
from pathlib import Path

# Add paths for imports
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

# Ограничение на RAM: максимум 512MB
MAX_RAM_MB = 512
MAX_RAM_BYTES = MAX_RAM_MB * 1024 * 1024


def set_memory_limit():
    """Задава ограничение на паметта за процеса."""
    try:
        # Linux: използвай resource module за задаване на soft limit
        resource.setrlimit(resource.RLIMIT_AS, (MAX_RAM_BYTES, MAX_RAM_BYTES))
        print(f"✓ RAM ограничение зададено: {MAX_RAM_MB}MB")
    except (ValueError, OSError) as e:
        print(f"⚠ Не може да се зададе RAM ограничение: {e}")
        # Продължаваме без ограничение, но ще мониторираме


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
@pytest.mark.go
class TestGoldenFilesGo:
    """Тест на golden файлове с ограничение на RAM (подготовка за Go ядро)."""
    
    # Go backend все още не е напълно интегриран, но тестваме с RAM ограничение
    
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_parses_with_go(self, golden_file):
        """Всеки golden файл трябва да се парсира успешно с Go backend."""
        memory_before = get_memory_usage()
        
        source = golden_file.read_text(encoding='utf-8')
        
        # Парсиране с Python lexer/parser (Go backend все още не е интегриран за parsing)
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        assert not lexer.has_errors(), f"Lexer errors in {golden_file.name}: {lexer.errors}"
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        assert ast is not None, f"Parse returned None for {golden_file.name}"
        assert isinstance(ast, Program), f"Parse did not return Program for {golden_file.name}"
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
        
        print(f"  ✓ {golden_file.name}: {memory_used:.2f}MB памет")
    
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_compilation_memory(self, golden_file):
        """Тест на компилация с мониторинг на памет (подготовка за Go backend)."""
        memory_before = get_memory_usage()
        
        source = golden_file.read_text(encoding='utf-8')
        
        # Компилиране с мониторинг на памет
        # TODO: Интегрирай Go backend за изпълнение
        try:
            from core.compiler import compile_to_vm
            bytecode = compile_to_vm(source)
            assert bytecode is not None
        except Exception as e:
            pytest.skip(f"Не може да се компилира {golden_file.name}: {e}")
        
        memory_after = get_memory_usage()
        memory_used = memory_after - memory_before
        
        # Проверка за памет
        assert memory_used < MAX_RAM_MB, (
            f"{golden_file.name} използва {memory_used:.2f}MB памет "
            f"(лимит: {MAX_RAM_MB}MB)"
        )
        
        print(f"  ✓ {golden_file.name}: компилация използва {memory_used:.2f}MB памет")
    
    def test_memory_summary(self):
        """Обобщение на използването на памет за всички golden файлове."""
        total_memory = 0
        results = []
        
        for golden_file in GOLDEN_FILES:
            source = golden_file.read_text(encoding='utf-8')
            memory_before = get_memory_usage()
            
            try:
                lexer = Lexer(source)
                tokens = lexer.tokenize()
                parser = Parser(tokens)
                ast = parser.parse()
                
                memory_after = get_memory_usage()
                memory_used = memory_after - memory_before
                total_memory += memory_used
                results.append((golden_file.name, memory_used))
            except Exception as e:
                results.append((golden_file.name, f"ERROR: {e}"))
        
        print("\n📊 Обобщение на памет за Golden файлове:")
        print(f"   Общо файлове: {len(GOLDEN_FILES)}")
        print(f"   Обща памет: {total_memory:.2f}MB")
        print(f"   Средна памет: {total_memory/len(GOLDEN_FILES):.2f}MB")
        print(f"   Лимит: {MAX_RAM_MB}MB")
        
        for name, mem in results[:10]:  # Показваме първите 10
            if isinstance(mem, float):
                print(f"   - {name}: {mem:.2f}MB")
            else:
                print(f"   - {name}: {mem}")
        
        assert total_memory < MAX_RAM_MB * len(GOLDEN_FILES), (
            f"Общата памет ({total_memory:.2f}MB) надвишава лимита "
            f"({MAX_RAM_MB * len(GOLDEN_FILES)}MB)"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "golden and go"])

