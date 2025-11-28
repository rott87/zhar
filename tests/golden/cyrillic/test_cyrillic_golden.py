"""
ЖАР 3.0.2 – Cyrillic Core Hardening: Golden Tests for Cyrillic

Тества кирилични идентификатори, функции, класове и низове.
"""

import pytest
import subprocess
import sys
from pathlib import Path

# Път до golden тестовете
GOLDEN_DIR = Path(__file__).parent
PROJECT_ROOT = GOLDEN_DIR.parent.parent.parent


def run_zhar(zhar_file: Path) -> str:
    """Изпълнява ЖАР файл и връща stdout."""
    result = subprocess.run(
        [sys.executable, "-m", "cli.zhar", "run", str(zhar_file)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=PROJECT_ROOT,
    )
    if result.returncode != 0:
        pytest.fail(f"ЖАР изпълнение провалено:\nstderr: {result.stderr}\nstdout: {result.stdout}")
    return result.stdout


def load_expected(expect_file: Path) -> str:
    """Зарежда очаквания изход."""
    return expect_file.read_text(encoding="utf-8")


class TestCyrillicIdentifiers:
    """Тестове за кирилични идентификатори."""

    def test_identifiers(self):
        """Тества прости кирилични идентификатори."""
        zhar_file = GOLDEN_DIR / "identifiers.zhar"
        expect_file = GOLDEN_DIR / "identifiers.expect"
        
        if not zhar_file.exists():
            pytest.skip(f"Файлът {zhar_file} не съществува")
        
        actual = run_zhar(zhar_file)
        expected = load_expected(expect_file)
        
        assert actual.strip() == expected.strip(), f"Очаквано:\n{expected}\n\nПолучено:\n{actual}"


class TestCyrillicFunctions:
    """Тестове за функции с кирилични имена."""

    def test_functions(self):
        """Тества функции с кирилични имена и параметри."""
        zhar_file = GOLDEN_DIR / "functions.zhar"
        expect_file = GOLDEN_DIR / "functions.expect"
        
        if not zhar_file.exists():
            pytest.skip(f"Файлът {zhar_file} не съществува")
        
        actual = run_zhar(zhar_file)
        expected = load_expected(expect_file)
        
        assert actual.strip() == expected.strip(), f"Очаквано:\n{expected}\n\nПолучено:\n{actual}"


class TestCyrillicClasses:
    """Тестове за класове с кирилични имена."""

    def test_classes(self):
        """Тества класове с кирилични имена."""
        zhar_file = GOLDEN_DIR / "classes.zhar"
        expect_file = GOLDEN_DIR / "classes.expect"
        
        if not zhar_file.exists():
            pytest.skip(f"Файлът {zhar_file} не съществува")
        
        actual = run_zhar(zhar_file)
        expected = load_expected(expect_file)
        
        assert actual.strip() == expected.strip(), f"Очаквано:\n{expected}\n\nПолучено:\n{actual}"


class TestCyrillicStrings:
    """Тестове за кирилични низове."""

    def test_strings(self):
        """Тества кирилични низове и Unicode."""
        zhar_file = GOLDEN_DIR / "strings.zhar"
        expect_file = GOLDEN_DIR / "strings.expect"
        
        if not zhar_file.exists():
            pytest.skip(f"Файлът {zhar_file} не съществува")
        
        actual = run_zhar(zhar_file)
        expected = load_expected(expect_file)
        
        assert actual.strip() == expected.strip(), f"Очаквано:\n{expected}\n\nПолучено:\n{actual}"


class TestUnicodeUtils:
    """Тестове за unicode_utils модула."""

    def test_is_valid_identifier(self):
        """Тества валидация на идентификатори."""
        from core.unicode_utils import is_valid_identifier
        
        # Валидни идентификатори
        assert is_valid_identifier("български")
        assert is_valid_identifier("идентификатор_123")
        assert is_valid_identifier("_приватно")
        assert is_valid_identifier("myVariable")
        
        # Невалидни идентификатори
        assert not is_valid_identifier("123начало")
        assert not is_valid_identifier("")
        assert not is_valid_identifier("с интервал")

    def test_is_xid_start(self):
        """Тества XID_Start функцията."""
        from core.unicode_utils import is_xid_start
        
        assert is_xid_start("а")  # Cyrillic
        assert is_xid_start("_")  # Underscore
        assert is_xid_start("a")  # Latin
        assert not is_xid_start("1")  # Digit

    def test_is_xid_continue(self):
        """Тества XID_Continue функцията."""
        from core.unicode_utils import is_xid_continue
        
        assert is_xid_continue("а")  # Cyrillic
        assert is_xid_continue("1")  # Digit
        assert is_xid_continue("_")  # Underscore
        assert not is_xid_continue(" ")  # Space

    def test_confusable_detection(self):
        """Тества детекция на confusable символи."""
        from core.unicode_utils import (
            has_confusable_chars,
            find_confusables,
            detect_homoglyph_attack,
        )
        
        # Чисти идентификатори - няма confusables в чист контекст
        assert not has_confusable_chars("data")  # Pure Latin
        assert not has_confusable_chars("дата")  # Pure Cyrillic
        
        # Идентификатор с кирилско 'а' вместо латинско 'a' - смесен скрипт
        mixed = "dаta"  # Contains Cyrillic 'а' (U+0430)
        assert has_confusable_chars(mixed)
        
        # find_confusables намира ВСИЧКИ потенциални confusables (и кирилски, и латински)
        confusables = find_confusables(mixed)
        assert len(confusables) >= 1  # Поне кирилското 'а'
        # Проверяваме че кирилското 'а' е намерено
        cyrillic_confusables = [c for c in confusables if c[2] == "Cyrillic"]
        assert len(cyrillic_confusables) >= 1
        assert cyrillic_confusables[0][1] == "а"  # Cyrillic 'а'

    def test_mixed_script_detection(self):
        """Тества детекция на смесени скриптове."""
        from core.unicode_utils import is_mixed_script
        
        assert not is_mixed_script("български")  # Pure Cyrillic
        assert not is_mixed_script("english")  # Pure Latin
        assert is_mixed_script("myПроменлива")  # Mixed


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

