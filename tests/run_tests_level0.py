#!/usr/bin/env python3
"""
Скрипт за изпълнение на Level 0 - Critical тестове един по един.
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime

# Level 0 - Critical тестове
LEVEL_0_TESTS = [
    # Golden Tests
    ("tests/golden/test_golden_files.py", "Golden Files (Python)"),
    ("tests/golden/test_golden_files_go.py", "Golden Files (Go)"),
    ("tests/golden/test_golden_performance.py", "Golden Performance"),
    ("tests/golden/ebnf_coverage.py", "EBNF Coverage"),
    ("tests/golden/v3_acceptance_suite.py", "V3 Acceptance Suite"),
    # VM Tests
    ("tests/test_vm.py", "VM Basic"),
    ("tests/test_vm_memory.py", "VM Memory"),
    ("tests/test_vm_memory_advanced.py", "VM Memory Advanced"),
    ("tests/test_vm_tracing.py", "VM Tracing"),
    ("tests/performance/test_vm_performance.py", "VM Performance"),
    # Basic Tests
    ("tests/test_quickstart.py", "Quickstart"),
    ("tests/test_modules_basic.py", "Modules Basic"),
    ("tests/test_performance_basic.py", "Performance Basic"),
    ("tests/test_mathematics_simple.py", "Mathematics Simple"),
    ("tests/test_algebra_simple.py", "Algebra Simple"),
    ("tests/test_1_9_edge_cases_simple.py", "Edge Cases Simple"),
    # Type Inference Tests
    ("tests/type_inference/test_function_inference.py", "Type Inference Function"),
    ("tests/type_inference/test_type_inference_errors.py", "Type Inference Errors"),
    # IR Tests
    ("tests/ir/test_ir_function_registration.py", "IR Function Registration"),
    # Execution Modes
    ("tests/test_execution_modes.py", "Execution Modes"),
    # LSP Gating Tests
    ("tests/lsp/test_unknown_construct_validation.py", "LSP Unknown Construct"),
    ("tests/lsp/test_lsp_integration.py", "LSP Integration"),
    # Syntax Tests
    ("tests/syntax/tokens/test_lexer.py", "Lexer"),
    ("tests/syntax/tokens/test_parser.py", "Parser"),
    # Semantic Tests
    ("tests/semantic/test_semantic_check.py", "Semantic Check"),
]


def run_test(test_path, test_name):
    """Изпълнява един тест и връща резултата."""
    print(f"\n{'='*80}")
    print(f"Running: {test_name}")
    print(f"Path: {test_path}")
    print(f"{'='*80}\n")

    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", test_path, "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=300,  # 5 минути максимум
        )

        success = result.returncode == 0
        output = result.stdout + result.stderr

        # Извличане на статистика
        passed = 0
        failed = 0
        skipped = 0

        for line in output.split('\n'):
            if 'passed' in line and 'failed' in line:
                # Парсване на резултата: "X passed, Y failed in Zs"
                parts = line.split()
                for i, part in enumerate(parts):
                    if part == 'passed':
                        try:
                            passed = int(parts[i - 1])
                        except:
                            pass
                    elif part == 'failed':
                        try:
                            failed = int(parts[i - 1])
                        except:
                            pass
                    elif part == 'skipped':
                        try:
                            skipped = int(parts[i - 1])
                        except:
                            pass

        return {
            'success': success,
            'passed': passed,
            'failed': failed,
            'skipped': skipped,
            'output': output,
        }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'passed': 0,
            'failed': 0,
            'skipped': 0,
            'output': 'TIMEOUT after 5 minutes',
        }
    except Exception as e:
        return {
            'success': False,
            'passed': 0,
            'failed': 0,
            'skipped': 0,
            'output': f'ERROR: {str(e)}',
        }


def main():
    """Главна функция за изпълнение на всички Level 0 тестове."""
    results = []
    total_passed = 0
    total_failed = 0
    total_skipped = 0

    print("=" * 80)
    print("LEVEL 0 - CRITICAL TESTS")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    for test_path, test_name in LEVEL_0_TESTS:
        # Проверка дали файлът съществува
        if not Path(test_path).exists():
            print(f"\n⚠️  SKIPPED: {test_name} (file not found: {test_path})")
            results.append(
                {
                    'name': test_name,
                    'path': test_path,
                    'success': None,
                    'passed': 0,
                    'failed': 0,
                    'skipped': 0,
                    'output': 'File not found',
                }
            )
            continue

        result = run_test(test_path, test_name)
        result['name'] = test_name
        result['path'] = test_path
        results.append(result)

        total_passed += result['passed']
        total_failed += result['failed']
        total_skipped += result['skipped']

        # Статус
        if result['success']:
            print(
                f"\n✅ PASSED: {test_name} ({result['passed']} passed, {result['failed']} failed, {result['skipped']} skipped)"
            )
        else:
            print(
                f"\n❌ FAILED: {test_name} ({result['passed']} passed, {result['failed']} failed, {result['skipped']} skipped)"
            )
            # Показване на последните 20 реда от изхода при грешка
            output_lines = result['output'].split('\n')
            print("\nLast 20 lines of output:")
            for line in output_lines[-20:]:
                print(line)

    # Обобщение
    print("\n" + "=" * 80)
    print("LEVEL 0 - SUMMARY")
    print("=" * 80)
    print(f"Total tests run: {len(results)}")
    print(f"Total passed: {total_passed}")
    print(f"Total failed: {total_failed}")
    print(f"Total skipped: {total_skipped}")

    failed_tests = [r for r in results if not r['success'] and r['success'] is not None]
    if failed_tests:
        print(f"\n❌ Failed tests ({len(failed_tests)}):")
        for r in failed_tests:
            print(f"  - {r['name']} ({r['path']})")
    else:
        print("\n✅ All Level 0 tests passed!")

    skipped_tests = [r for r in results if r['success'] is None]
    if skipped_tests:
        print(f"\n⚠️  Skipped tests ({len(skipped_tests)}):")
        for r in skipped_tests:
            print(f"  - {r['name']} ({r['path']})")

    print(f"\nFinished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Записване на резултатите във файл
    report_file = Path("tests/LEVEL_0_TEST_RESULTS.txt")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("LEVEL 0 - CRITICAL TESTS RESULTS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

        for r in results:
            status = (
                "✅ PASSED"
                if r['success']
                else ("❌ FAILED" if r['success'] is not None else "⚠️  SKIPPED")
            )
            f.write(f"{status}: {r['name']}\n")
            f.write(f"  Path: {r['path']}\n")
            f.write(
                f"  Passed: {r['passed']}, Failed: {r['failed']}, Skipped: {r['skipped']}\n"
            )
            if not r['success'] and r['success'] is not None:
                f.write(f"  Output:\n{r['output'][-500:]}\n")  # Последните 500 символа
            f.write("\n")

        f.write("\n" + "=" * 80 + "\n")
        f.write(f"Total: {len(results)} tests\n")
        f.write(f"Passed: {total_passed}\n")
        f.write(f"Failed: {total_failed}\n")
        f.write(f"Skipped: {total_skipped}\n")

    print(f"\n📄 Full report saved to: {report_file}")

    return 0 if total_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
