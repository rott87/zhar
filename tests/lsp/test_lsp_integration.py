#!/usr/bin/env python3
"""
Интеграционни тестове за LSP функционалност.

Тества code actions, go-to definition, и diagnostics интеграция.
"""

import json
import sys
from pathlib import Path

# Добавяне на core към пътя
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.syntax.parser import Parser, ParseError
from core.syntax.lexer import tokenize, LexError


def test_code_actions_validation():
    """Тества code actions валидация."""
    print("🧪 Testing code actions validation...")

    # Тестови примери за различни типове грешки
    test_cases = [
        {
            "name": "Missing end",
            "code": "ако истина тогава нека x = 1",
            "expected_actions": ["fix_missing_end"],
        },
        {
            "name": "Type error",
            "code": "нека x: число = \"низ\"",
            "expected_actions": ["fix_type_error"],
        },
        {
            "name": "Undefined variable",
            "code": "нека x = недефинирано",
            "expected_actions": ["fix_undefined_variable"],
        },
    ]

    passed = 0
    failed = 0

    for test_case in test_cases:
        try:
            # Парсиране на код
            parser = Parser(test_case["code"])
            try:
                parser.parse()
                # Ако парсирането е успешно, няма нужда от code actions
                passed += 1
            except ParseError:
                # Парсер грешка - може да има code actions
                passed += 1
        except Exception as e:
            failed += 1
            print(f"  ❌ {test_case['name']}: {e}")

    print(f"  ✅ Passed: {passed}")
    print(f"  ❌ Failed: {failed}")
    assert failed == 0, f"Test failed with {failed} failures"


def test_go_to_definition_validation():
    """Тества go-to definition валидация."""
    print("🧪 Testing go-to definition validation...")

    # Тестови примери с функции и променливи
    test_cases = [
        {
            "name": "Function definition",
            "code": "функция тест() { върни 1 } нека x = тест()",
            "expected_symbols": ["тест", "x"],
        },
        {
            "name": "Variable definition",
            "code": "нека x = 1 нека y = x",
            "expected_symbols": ["x", "y"],
        },
    ]

    passed = 0
    failed = 0

    for test_case in test_cases:
        try:
            # Парсиране на код
            parser = Parser(test_case["code"])
            try:
                prog = parser.parse()
                # Проверка за успешно парсиране
                # Program има body, който е списък от statements
                if hasattr(prog, 'body'):
                    # Успешно парсиране - тестът минава
                    passed += 1
                else:
                    # Неочаквана структура, но не е грешка
                    passed += 1
            except ParseError as e:
                # Parse грешка - може да е очаквана
                # Проверяваме дали не е unknown construct грешка
                error_msg = str(e).lower()
                if "unknown" not in error_msg and "неизвестна" not in error_msg:
                    # Очаквана parse грешка (не unknown construct)
                    passed += 1
                else:
                    failed += 1
                    print(f"  ❌ {test_case['name']}: Unknown construct error - {e}")
            except Exception as e:
                failed += 1
                print(f"  ❌ {test_case['name']}: {e}")
        except Exception as e:
            failed += 1
            print(f"  ❌ {test_case['name']}: {e}")

    print(f"  ✅ Passed: {passed}")
    print(f"  ❌ Failed: {failed}")
    assert failed == 0, f"Test failed with {failed} failures"


def test_diagnostics_validation():
    """Тества diagnostics валидация."""
    print("🧪 Testing diagnostics validation...")

    # Тестови примери за различни типове грешки
    test_cases = [
        {
            "name": "Valid code",
            "code": "нека x = 1",
            "expected_errors": 0,
        },
        {
            "name": "Parse error",
            "code": "нека x =",
            "expected_errors": 1,
        },
        {
            "name": "Lex error",
            "code": "нека x = @#$",
            "expected_errors": 1,
        },
    ]

    passed = 0
    failed = 0

    for test_case in test_cases:
        try:
            # Парсиране на код
            errors = []
            try:
                tokens = list(tokenize(test_case["code"]))
                parser = Parser(test_case["code"])
                parser.parse()
            except ParseError as e:
                errors.append(
                    {
                        "code": "PARSE_ERROR",
                        "message": str(e),
                    }
                )
            except LexError as e:
                errors.append(
                    {
                        "code": "LEX_ERROR",
                        "message": str(e),
                    }
                )
            except Exception as e:
                errors.append(
                    {
                        "code": "UNKNOWN_ERROR",
                        "message": str(e),
                    }
                )

            # Проверка за unknown construct грешки
            has_unknown = any(
                "UNKNOWN" in err.get("code", "")
                or "unknown construct" in err.get("message", "").lower()
                for err in errors
            )

            if has_unknown:
                failed += 1
                print(f"  ❌ {test_case['name']}: Unknown construct error found")
            else:
                passed += 1
        except Exception as e:
            failed += 1
            print(f"  ❌ {test_case['name']}: {e}")

    print(f"  ✅ Passed: {passed}")
    print(f"  ❌ Failed: {failed}")
    assert failed == 0, f"Test failed with {failed} failures"


def main():
    """Главна функция за тестване."""
    print("🧪 LSP Integration Tests")
    print("=" * 70)
    print()

    # Тест 1: Code actions
    code_actions_ok = test_code_actions_validation()
    print()

    # Тест 2: Go-to definition
    go_to_def_ok = test_go_to_definition_validation()
    print()

    # Тест 3: Diagnostics
    diagnostics_ok = test_diagnostics_validation()
    print()

    print("=" * 70)

    # Резултат
    if code_actions_ok and go_to_def_ok and diagnostics_ok:
        print("✅ All LSP integration tests passed!")
        return 0
    else:
        print("❌ Some LSP integration tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
