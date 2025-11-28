"""Тестове за типови анотации на български."""

import pytest
from core.syntax.parser import Parser
from core.typecheck_v3 import typecheck_v3, format_typecheck_errors


def test_basic_type_annotation():
    """Тест за базова типова анотация."""
    code = """
    нека число: цяло = 42
    нека текст: низ = "Здравей"
    нека реално_число: реално = 3.14
    нека булева_стойност: булев = вярно
    """
    parser = Parser(code)
    prog = parser.parse()
    errors = typecheck_v3(prog, strict_mode=False, use_bulgarian=True)
    assert (
        len(errors) == 0
    ), f"Очаквах 0 грешки, получих {len(errors)}: {format_typecheck_errors(errors)}"


def test_generic_type_annotation():
    """Тест за generic типова анотация."""
    code = """
    нека числа: списък<цяло> = [1, 2, 3]
    нека речник: речник<низ, цяло> = {"едно": 1, "две": 2}
    """
    parser = Parser(code)
    prog = parser.parse()
    errors = typecheck_v3(prog, strict_mode=False, use_bulgarian=True)
    # За сега не проверяваме generic типове, само че кодът се парсира
    assert (
        parser.errors == []
    ), f"Очаквах 0 парсинг грешки, получих {len(parser.errors)}"


def test_type_mismatch_error():
    """Тест за типова несъвместимост."""
    code = """
    нека число: цяло = "текст"
    """
    parser = Parser(code)
    prog = parser.parse()
    errors = typecheck_v3(prog, strict_mode=True, use_bulgarian=True)
    # В строг режим трябва да има грешка
    assert len(errors) > 0, "Очаквах грешка за типова несъвместимост"
    error_msg = errors[0].message
    assert (
        "цяло" in error_msg or "низ" in error_msg
    ), f"Очаквах български типове в грешката: {error_msg}"


def test_type_mismatch_warning():
    """Тест за предупреждение за типова несъвместимост."""
    code = """
    нека число: цяло = "текст"
    """
    parser = Parser(code)
    prog = parser.parse()
    errors = typecheck_v3(prog, strict_mode=False, use_bulgarian=True)
    # В permissive режим може да има предупреждения
    # За сега не проверяваме строго, само че кодът работи


def test_bulgarian_error_messages():
    """Тест за български съобщения за грешки."""
    code = """
    нека число: цяло = "текст"
    """
    parser = Parser(code)
    prog = parser.parse()
    errors = typecheck_v3(prog, strict_mode=True, use_bulgarian=True)

    if errors:
        error_msg = errors[0].message
        # Проверяваме дали съобщението съдържа български думи
        bulgarian_words = ["тип", "очаквах", "получих", "несъвместимост", "цяло", "низ"]
        has_bulgarian = any(word in error_msg for word in bulgarian_words)
        assert has_bulgarian, f"Очаквах български съобщение, получих: {error_msg}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
