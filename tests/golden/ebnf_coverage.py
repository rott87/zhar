#!/usr/bin/env python3
"""
Golden tests for EBNF grammar coverage.

Tests every syntactic element from grammar.ebnf:
- Each production rule → input → token stream → AST
- Validates tokenization and parsing correctness
"""

import pytest
import json
from pathlib import Path
from typing import Dict, List, Any

# Add project root to path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.lexer import lex
from core.parser import Parser
from core.zhar_ast import Program

# EBNF production rules and their test cases
EBNF_TEST_CASES = {
    # Literals
    "number_literal": [
        "нека x = 42",
        "нека y = 3.14",
        "нека z = -10",
    ],
    "string_literal": [
        'нека s = "Здравей"',
        "нека s = 'Свят'",
        'нека s = "Еscaped\\nstring"',
    ],
    "boolean_literal": [
        "нека b = вярно",
        "нека b = невярно",
    ],
    "null_literal": [
        "нека n = нищо",
    ],
    # Declarations
    "let_declaration": [
        "нека x = 10",
        "нека име = \"Иван\"",
        "нека сума = 5 + 3",
    ],
    "const_declaration": [
        "константа PI = 3.14159",
        "константа ИМЕ = \"ЖАР\"",
    ],
    # Assignments
    "assignment": [
        "x = 10",
        "име = \"Ново\"",
        "сума = x + y",
    ],
    # Expressions
    "arithmetic_expression": [
        "нека резултат = 5 + 3",
        "нека резултат = 10 - 4",
        "нека резултат = 2 * 3",
        "нека резултат = 8 / 2",
        "нека резултат = 7 % 3",
    ],
    "comparison_expression": [
        "нека резултат = 5 > 3",
        "нека резултат = 5 < 10",
        "нека резултат = 5 >= 5",
        "нека резултат = 5 <= 10",
    ],
    "equality_expression": [
        "нека резултат = 5 == 5",
        "нека резултат = 5 != 3",
    ],
    "logical_expression": [
        "нека резултат = вярно и невярно",
        "нека резултат = вярно или невярно",
    ],
    "unary_expression": [
        "нека резултат = -5",
        "нека резултат = не вярно",
        "нека резултат = !вярно",
    ],
    "parenthesized_expression": [
        "нека резултат = (5 + 3) * 2",
        "нека резултат = (10 - 4) / 2",
    ],
    # Statements
    "if_statement": [
        "ако 5 > 3 тогава печат(\"Голямо\") край",
        "ако x > 0 тогава печат(\"Положително\") иначе печат(\"Отрицателно\") край",
    ],
    "while_statement": [
        "докато x > 0 направи нека x = x - 1 край",
        "докато вярно направи печат(\"Безкрайно\") край",
    ],
    "for_statement": [
        "за i в [1, 2, 3] направи печат(i) край",
        "за елемент в списък направи печат(елемент) край",
    ],
    "function_definition": [
        "функция удвои(x) нека резултат = x * 2 връщай резултат край",
        "функция сума(a, b) връщай a + b край",
    ],
    "return_statement": [
        "връщай 42",
        "връщай x + y",
        "връщай",
    ],
    "print_statement": [
        "печат(\"Здравей\")",
        "печат(x)",
        "печат(5 + 3)",
    ],
    "block_statement": [
        "{ нека x = 10 печат(x) }",
        "{ нека a = 5 нека b = 3 печат(a + b) }",
    ],
    # Import (to be implemented)
    "import_statement": [
        'импортирай "математика"',
        'импортирай "структури" като стр',
    ],
    # Complex combinations
    "nested_if": [
        "ако x > 0 тогава ако x > 10 тогава печат(\"Голямо\") край край",
    ],
    "function_call": [
        "нека резултат = удвои(5)",
        "печат(сума(2, 3))",
    ],
    "list_literal": [
        "нека списък = [1, 2, 3]",
        "нека списък = [\"а\", \"б\", \"в\"]",
        "нека списък = []",
    ],
    "dict_literal": [
        "нека речник = {\"ключ\": \"стойност\"}",
        "нека речник = {}",
    ],
}


class EBNFCoverageTest:
    """Test coverage for EBNF grammar elements."""

    def __init__(self):
        self.results: Dict[str, List[Dict[str, Any]]] = {}

    def test_production(
        self, production_name: str, test_cases: List[str]
    ) -> Dict[str, Any]:
        """Test a specific EBNF production rule."""
        results = {
            "production": production_name,
            "test_cases": [],
            "passed": 0,
            "failed": 0,
            "errors": [],
        }

        for test_case in test_cases:
            try:
                # Tokenize
                tokens = lex(test_case)

                # Check for lexer errors (if lex returns error info)
                # For now, assume lex() returns tokens directly
                if not tokens or len(tokens) == 0:
                    results["test_cases"].append(
                        {
                            "input": test_case,
                            "status": "lexer_error",
                            "errors": ["No tokens generated"],
                        }
                    )
                    results["failed"] += 1
                    continue

                # Parse
                parser = Parser(tokens)
                ast = parser.parse()

                if parser.has_errors():
                    results["test_cases"].append(
                        {
                            "input": test_case,
                            "status": "parser_error",
                            "errors": [str(e) for e in parser.errors],
                        }
                    )
                    results["failed"] += 1
                    continue

                if ast is None or not isinstance(ast, Program):
                    results["test_cases"].append(
                        {
                            "input": test_case,
                            "status": "invalid_ast",
                            "ast_type": str(type(ast)),
                        }
                    )
                    results["failed"] += 1
                    continue

                # Success
                results["test_cases"].append(
                    {
                        "input": test_case,
                        "status": "passed",
                        "token_count": len(tokens),
                        "statement_count": len(ast.body) if ast else 0,
                    }
                )
                results["passed"] += 1

            except Exception as e:
                results["test_cases"].append(
                    {"input": test_case, "status": "exception", "error": str(e)}
                )
                results["failed"] += 1
                results["errors"].append(f"{test_case}: {e}")

        return results


@pytest.mark.golden
@pytest.mark.ebnf
class TestEBNFCoverage:
    """Test coverage for all EBNF production rules."""

    def test_all_productions(self):
        """Test all EBNF production rules."""
        tester = EBNFCoverageTest()
        all_results = {}

        for production, test_cases in EBNF_TEST_CASES.items():
            results = tester.test_production(production, test_cases)
            all_results[production] = results

            # Assert that at least some tests passed
            if results["passed"] == 0 and results["failed"] > 0:
                pytest.fail(
                    f"Production '{production}' failed all tests. "
                    f"Errors: {results['errors'][:3]}"
                )

        # Save results to file
        results_file = Path(__file__).parent / "ebnf_coverage_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)

        # Summary
        total_passed = sum(r["passed"] for r in all_results.values())
        total_failed = sum(r["failed"] for r in all_results.values())
        total_tests = total_passed + total_failed

        print("\n📊 EBNF Coverage Summary:")
        print(f"   Total tests: {total_tests}")
        print(f"   ✅ Passed: {total_passed} ({total_passed/total_tests*100:.1f}%)")
        print(f"   ❌ Failed: {total_failed} ({total_failed/total_tests*100:.1f}%)")

        # Assert minimum coverage
        coverage_rate = total_passed / total_tests if total_tests > 0 else 0
        assert (
            coverage_rate >= 0.80
        ), f"EBNF coverage too low: {coverage_rate*100:.1f}% < 80%"

    @pytest.mark.parametrize("production,test_cases", EBNF_TEST_CASES.items())
    def test_production_individual(self, production, test_cases):
        """Test individual production rules (parametrized)."""
        tester = EBNFCoverageTest()
        results = tester.test_production(production, test_cases)

        # At least one test should pass
        assert results["passed"] > 0, (
            f"Production '{production}' has no passing tests. "
            f"Errors: {results['errors'][:3]}"
        )


if __name__ == "__main__":
    # Run standalone
    tester = EBNFCoverageTest()
    all_results = {}

    for production, test_cases in EBNF_TEST_CASES.items():
        print(f"Testing {production}...")
        results = tester.test_production(production, test_cases)
        all_results[production] = results
        print(f"  ✅ {results['passed']} passed, ❌ {results['failed']} failed")

    # Save results
    results_file = Path(__file__).parent / "ebnf_coverage_results.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)

    print(f"\n📄 Results saved to: {results_file}")
