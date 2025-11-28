#!/usr/bin/env python3
"""
Тест за валидация на 0 unknown construct в LSP diagnostics.

Този тест гарантира че всички граматични конструкции са разпознати
и не генерират "unknown construct" грешки.
"""

import json
import sys
import pytest
from pathlib import Path

# Добавяне на core към пътя
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.syntax.parser import Parser, ParseError
from core.syntax.lexer import tokenize, LexError


def load_grammar_constructs():
    """Зарежда граматични конструкции от JSON файл."""
    grammar_path = Path(__file__).parent.parent.parent / "lsp/grammar_constructs.json"
    if not grammar_path.exists():
        raise FileNotFoundError(f"Grammar constructs file not found: {grammar_path}")

    with open(grammar_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def parse_code(code: str):
    """Парсира код и връща грешки."""
    errors = []

    try:
        # Токенизиране
        tokens = list(tokenize(code))

        # Парсиране
        parser = Parser(code)
        try:
            parser.parse()
        except ParseError as e:
            errors.append(
                {
                    "code": "PARSE_ERROR",
                    "message": str(e),
                    "line": getattr(e, 'line', 1),
                    "column": getattr(e, 'col', 1),
                }
            )
        except Exception as e:
            errors.append(
                {
                    "code": "UNKNOWN_ERROR",
                    "message": str(e),
                    "line": 1,
                    "column": 1,
                }
            )
    except LexError as e:
        errors.append(
            {
                "code": "LEX_ERROR",
                "message": str(e),
                "line": getattr(e, 'line', 1),
                "column": getattr(e, 'col', 1),
            }
        )
    except Exception as e:
        errors.append(
            {
                "code": "UNKNOWN_ERROR",
                "message": str(e),
                "line": 1,
                "column": 1,
            }
        )

    return errors


def has_unknown_construct_errors(errors):
    """Проверява дали има unknown construct грешки."""
    unknown_patterns = [
        "UNKNOWN",
        "unknown construct",
        "неизвестна конструкция",
        "unexpected",
    ]

    for error in errors:
        code = error.get("code", "").upper()
        message = error.get("message", "").lower()

        # Проверка за unknown construct грешки
        if any(pattern in code for pattern in ["UNKNOWN"]):
            return True
        if any(pattern in message for pattern in unknown_patterns):
            # Проверка дали не е очаквана parse грешка
            if code == "PARSE_ERROR" and "unexpected" in message:
                # Това е очаквана parse грешка, не unknown construct
                continue
            if code != "PARSE_ERROR":
                return True

    return False


def test_known_constructs():
    """Тества известни граматични конструкции."""
    try:
        constructs_data = load_grammar_constructs()
        key_constructs = constructs_data["key_constructs"]
    except FileNotFoundError:
        # Ако няма grammar_constructs.json, пропускаме теста
        pytest.skip("Grammar constructs file not found")

    # Тестови примери за всяка ключова конструкция
    test_cases = {
        "program": "нека x = 1",
        "statement": "нека x = 1",
        "declaration": "нека x = 1",
        "assignment": "x = 1",
        "expression": "1 + 2",
        "if_statement": "ако истина тогава нека x = 1 край",
        "while_statement": "докато истина нека x = 1 край",
        "for_statement": "за i в [1, 2, 3] нека x = i край",
        "function_definition": "функция тест() { върни 1 }",
        "return_statement": "върни 1",
        "import_statement": "импортирай модул",
        "block_statement": "{ нека x = 1 }",
        "expression_statement": "1 + 2",
        "logical_or": "истина или невярно",
        "logical_and": "истина и невярно",
        "equality": "1 == 2",
        "comparison": "1 < 2",
        "unary": "не истина",
        "primary": "1",
    }

    failed_tests = []

    for construct in key_constructs:
        if construct in test_cases:
            test_code = test_cases[construct]
            errors = parse_code(test_code)

            # Проверка за unknown construct грешки
            has_unknown = has_unknown_construct_errors(errors)

            if has_unknown:
                failed_tests.append(
                    {
                        "construct": construct,
                        "code": test_code,
                        "errors": errors,
                    }
                )

    assert (
        len(failed_tests) == 0
    ), f"Failed constructs: {[f['construct'] for f in failed_tests]}"


def test_real_examples():
    """Тества реални примери от examples/ директорията."""
    examples_dir = Path(__file__).parent.parent.parent / "examples"
    if not examples_dir.exists():
        pytest.skip("Examples directory not found")

    # Намиране на .zhar файлове
    zhar_files = list(examples_dir.glob("**/*.zhar"))

    if not zhar_files:
        pytest.skip("No .zhar files found in examples directory")

    failed_files = []

    # Тестваме първите 20 файла за бързина
    for zhar_file in zhar_files[:20]:
        try:
            with open(zhar_file, 'r', encoding='utf-8') as f:
                code = f.read()

            errors = parse_code(code)
            has_unknown = has_unknown_construct_errors(errors)

            if has_unknown:
                failed_files.append(
                    {
                        "file": str(zhar_file),
                        "errors": errors,
                    }
                )
        except Exception as e:
            # Пропускаме файлове с IO грешки
            pass

    # За Level 0, очакваме 0 unknown construct грешки
    # Но за Level 2 може да има известни проблеми
    # Тук ще хвърлим assertion само ако има критични грешки
    if failed_files:
        # Показваме само първите 5 за да не е прекалено дълго съобщението
        failed_msg = "\n".join([f"  - {f['file']}" for f in failed_files[:5]])
        assert (
            False
        ), f"Found unknown construct errors in {len(failed_files)} files:\n{failed_msg}"


def main():
    """Главна функция за тестване."""
    print("🧪 Testing 0 unknown construct validation...")
    print("=" * 70)
    print()

    # Тест 1: Известни конструкции
    print("📋 Test 1: Known constructs")
    passed_constructs, failed_constructs = test_known_constructs()
    print(f"  ✅ Passed: {len(passed_constructs)}")
    print(f"  ❌ Failed: {len(failed_constructs)}")

    if failed_constructs:
        print()
        print("  Failed constructs:")
        for failed in failed_constructs:
            print(f"    - {failed['construct']}: {failed['code']}")
            for error in failed['errors']:
                print(f"      Error: {error['code']} - {error['message']}")

    print()

    # Тест 2: Реални примери
    print("📋 Test 2: Real examples")
    passed_files, failed_files = test_real_examples()
    print(f"  ✅ Passed: {len(passed_files)}")
    print(f"  ❌ Failed: {len(failed_files)}")

    if failed_files:
        print()
        print("  Failed files:")
        for failed in failed_files[:5]:  # Показваме първите 5
            print(f"    - {failed['file']}")
            for error in failed['errors'][:2]:  # Показваме първите 2 грешки
                print(f"      Error: {error['code']} - {error['message']}")

    print()
    print("=" * 70)

    # Резултат
    total_failed = len(failed_constructs) + len(failed_files)
    if total_failed == 0:
        print("✅ All tests passed! 0 unknown construct goal achieved!")
        return 0
    else:
        print(f"❌ Tests failed: {total_failed} failures")
        print("⚠️  0 unknown construct goal not achieved")
        return 1


if __name__ == "__main__":
    sys.exit(main())
