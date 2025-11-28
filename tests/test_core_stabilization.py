#!/usr/bin/env python3
"""
Цялостен тест на системата за стабилизация
Проверява всички ядра, дефинирани в docs/CORES.md
"""

import sys
import traceback
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

# Добавяне на project root към path
sys.path.insert(0, str(Path(__file__).parent.parent))


@dataclass
class StabilizationResult:
    """Резултат от тест"""

    name: str
    success: bool
    error: Optional[str] = None
    output: Optional[Any] = None
    duration: float = 0.0


@dataclass
class CoreTestSuite:
    """Тестова сюита за ядро"""

    core_name: str
    tests: List[StabilizationResult] = field(default_factory=list)
    total: int = 0
    passed: int = 0
    failed: int = 0

    def add_test(self, result: StabilizationResult):
        self.tests.append(result)
        self.total += 1
        if result.success:
            self.passed += 1
        else:
            self.failed += 1

    def summary(self) -> Dict[str, Any]:
        return {
            "core": self.core_name,
            "total": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "success_rate": (self.passed / self.total * 100) if self.total > 0 else 0,
        }


class SystemTester:
    """Цялостен тестер на системата"""

    def __init__(self):
        self.suites: Dict[str, CoreTestSuite] = {}
        self.overall_stats = {
            "total_tests": 0,
            "total_passed": 0,
            "total_failed": 0,
            "cores_tested": 0,
            "cores_passed": 0,
        }

    def test_core_simple_runtime(self) -> CoreTestSuite:
        """Тест на core/simple_runtime"""
        suite = CoreTestSuite("core/simple_runtime")
        import time

        # Тест 1: Базов импорт
        try:
            from core.reference_runtime import compile_and_run, get_core_capabilities

            result = StabilizationResult("import", True)
        except Exception as e:
            result = StabilizationResult("import", False, str(e))
        suite.add_test(result)

        # Тест 2: Базов израз
        try:
            from core.reference_runtime import compile_and_run

            start = time.time()
            result_dict = compile_and_run("нека x = 5")
            duration = time.time() - start

            if result_dict.get("success"):
                result = StabilizationResult(
                    "basic_expression", True, None, result_dict, duration
                )
            else:
                diagnostics = result_dict.get("diagnostics", [])
                error_msg = (
                    diagnostics[0].get("message", "Unknown error")
                    if diagnostics
                    else "Unknown error"
                )
                result = StabilizationResult(
                    "basic_expression", False, error_msg, result_dict
                )
        except Exception as e:
            result = StabilizationResult("basic_expression", False, str(e))
            result.output = traceback.format_exc()
        suite.add_test(result)

        # Тест 3: Аритметика
        try:
            from core.reference_runtime import compile_and_run

            start = time.time()
            result_dict = compile_and_run("нека резултат = 10 + 20")
            duration = time.time() - start

            if result_dict.get("success"):
                result = StabilizationResult(
                    "arithmetic", True, None, result_dict, duration
                )
            else:
                diagnostics = result_dict.get("diagnostics", [])
                error_msg = (
                    diagnostics[0].get("message", "Unknown error")
                    if diagnostics
                    else "Unknown error"
                )
                result = StabilizationResult(
                    "arithmetic", False, error_msg, result_dict
                )
        except Exception as e:
            result = StabilizationResult("arithmetic", False, str(e))
            result.output = traceback.format_exc()
        suite.add_test(result)

        # Тест 4: Функция
        try:
            from core.reference_runtime import compile_and_run

            code = """
нека функция сума = функция(а, б) {
    връщай а + б
}
нека резултат = сума(5, 3)
"""
            start = time.time()
            result_dict = compile_and_run(code)
            duration = time.time() - start

            if result_dict.get("success"):
                result = StabilizationResult(
                    "function", True, None, result_dict, duration
                )
            else:
                diagnostics = result_dict.get("diagnostics", [])
                error_msg = (
                    diagnostics[0].get("message", "Unknown error")
                    if diagnostics
                    else "Unknown error"
                )
                result = StabilizationResult("function", False, error_msg, result_dict)
        except Exception as e:
            result = StabilizationResult("function", False, str(e))
            result.output = traceback.format_exc()
        suite.add_test(result)

        # Тест 5: Capabilities
        try:
            from core.reference_runtime import get_core_capabilities

            caps = get_core_capabilities()
            if caps.get("engine_name") == "reference-runtime":
                result = StabilizationResult("capabilities", True, None, caps)
            else:
                result = StabilizationResult(
                    "capabilities",
                    False,
                    f"Wrong engine: {caps.get('engine_name')}",
                    caps,
                )
        except Exception as e:
            result = StabilizationResult("capabilities", False, str(e))
        suite.add_test(result)

        return suite

    def test_core_optimized_runtime(self) -> CoreTestSuite:
        """Тест на core/optimized_runtime"""
        suite = CoreTestSuite("core/optimized_runtime")
        import time

        # Тест 1: Импорт
        try:
            from core.optimized_runtime import OptimizedRuntime

            result = StabilizationResult("import", True)
        except Exception as e:
            result = StabilizationResult("import", False, str(e))
        suite.add_test(result)

        # Тест 2: Инициализация
        try:
            from core.optimized_runtime import OptimizedRuntime

            runtime = OptimizedRuntime(
                use_cache=True,
                use_profiling=False,
                use_jit=False,
                use_memory_optimization=False,
            )
            result = StabilizationResult("initialization", True)
        except Exception as e:
            result = StabilizationResult("initialization", False, str(e))
        suite.add_test(result)

        # Тест 3: Базов compile_and_run
        try:
            from core.optimized_runtime import OptimizedRuntime

            runtime = OptimizedRuntime(
                use_cache=False,
                use_profiling=False,
                use_jit=False,
                use_memory_optimization=False,
            )
            start = time.time()
            result_val, stats = runtime.compile_and_run("нека x = 42")
            duration = time.time() - start

            if result_val is not None or stats:
                result = StabilizationResult(
                    "compile_and_run",
                    True,
                    None,
                    {"result": result_val, "stats": stats},
                    duration,
                )
            else:
                result = StabilizationResult(
                    "compile_and_run", False, "No result returned"
                )
        except Exception as e:
            result = StabilizationResult("compile_and_run", False, str(e))
            result.output = traceback.format_exc()
        suite.add_test(result)

        return suite

    def test_core_sandbox(self) -> CoreTestSuite:
        """Тест на core/sandbox_core"""
        suite = CoreTestSuite("core/sandbox_core")

        # Тест 1: Импорт
        try:
            from core.sandbox import SandboxManager, ExecutionMode, Permission

            result = StabilizationResult("import", True)
        except Exception as e:
            result = StabilizationResult("import", False, str(e))
        suite.add_test(result)

        # Тест 2: Инициализация
        try:
            from core.sandbox import SandboxManager, ExecutionMode

            manager = SandboxManager(mode=ExecutionMode.SANDBOX)
            result = StabilizationResult("initialization", True)
        except Exception as e:
            result = StabilizationResult("initialization", False, str(e))
        suite.add_test(result)

        # Тест 3: Permission проверка
        try:
            from core.sandbox import SandboxManager, ExecutionMode, Permission

            manager = SandboxManager(mode=ExecutionMode.SANDBOX)
            has_memory = manager.провери_разрешение("памет")
            if has_memory:
                result = StabilizationResult("permission_check", True)
            else:
                result = StabilizationResult(
                    "permission_check",
                    False,
                    "Memory permission should be available in SANDBOX mode",
                )
        except Exception as e:
            result = StabilizationResult("permission_check", False, str(e))
        suite.add_test(result)

        return suite

    def test_core_repl(self) -> CoreTestSuite:
        """Тест на core/repl_core"""
        suite = CoreTestSuite("core/repl_core")

        # Тест 1: Импорт
        try:
            from core import repl

            result = StabilizationResult("import", True)
        except Exception as e:
            result = StabilizationResult("import", False, str(e))
        suite.add_test(result)

        # Тест 2: ExecutionContext
        try:
            from core.repl import ExecutionContext

            ctx = ExecutionContext()
            result = StabilizationResult("execution_context", True)
        except Exception as e:
            result = StabilizationResult("execution_context", False, str(e))
        suite.add_test(result)

        return suite

    def test_core_native(self) -> CoreTestSuite:
        """Тест на core/native/*"""
        suite = CoreTestSuite("core/native/*")

        # Тест 1: FFI импорт
        try:
            from core.native import ffi

            result = StabilizationResult("ffi_import", True)
        except Exception as e:
            result = StabilizationResult("ffi_import", False, str(e))
        suite.add_test(result)

        # Тест 2: C++ adapter
        try:
            from core.native import cpp_adapter

            result = StabilizationResult("cpp_adapter_import", True)
        except Exception as e:
            result = StabilizationResult("cpp_adapter_import", False, str(e))
        suite.add_test(result)

        # Тест 3: Проверка на native файлове
        try:
            cpp_path = Path("core/native/cpp")
            if cpp_path.exists():
                result = StabilizationResult(
                    "cpp_directory_exists", True, None, str(cpp_path)
                )
            else:
                result = StabilizationResult(
                    "cpp_directory_exists", False, f"Directory not found: {cpp_path}"
                )
        except Exception as e:
            result = StabilizationResult("cpp_directory_exists", False, str(e))
        suite.add_test(result)

        return suite

    def run_all_tests(self):
        """Изпълнява всички тестове"""
        print("=" * 70)
        print("ЦЯЛОСТЕН ТЕСТ НА СИСТЕМАТА - Стабилизация")
        print("=" * 70)
        print()

        # Тест на всички ядра
        test_methods = [
            ("core/simple_runtime", self.test_core_simple_runtime),
            ("core/optimized_runtime", self.test_core_optimized_runtime),
            ("core/sandbox_core", self.test_core_sandbox),
            ("core/repl_core", self.test_core_repl),
            ("core/native/*", self.test_core_native),
        ]

        for core_name, test_method in test_methods:
            print(f"\n{'='*70}")
            print(f"Тестване на: {core_name}")
            print(f"{'='*70}")
            try:
                suite = test_method()
                self.suites[core_name] = suite
                self.overall_stats["cores_tested"] += 1

                # Показване на резултати
                for test in suite.tests:
                    status = "✅ PASS" if test.success else "❌ FAIL"
                    print(f"  {status}: {test.name}")
                    if not test.success and test.error:
                        print(f"      Error: {test.error}")
                    if test.duration > 0:
                        print(f"      Duration: {test.duration:.4f}s")

                # Статистика за ядрото
                summary = suite.summary()
                self.overall_stats["total_tests"] += summary["total"]
                self.overall_stats["total_passed"] += summary["passed"]
                self.overall_stats["total_failed"] += summary["failed"]

                if summary["failed"] == 0:
                    self.overall_stats["cores_passed"] += 1

                print(
                    f"\n  Статистика: {summary['passed']}/{summary['total']} passed ({summary['success_rate']:.1f}%)"
                )

            except Exception as e:
                print(f"  ❌ CRITICAL: Грешка при тестване на {core_name}: {e}")
                traceback.print_exc()

    def print_summary(self):
        """Печата обобщение"""
        print("\n" + "=" * 70)
        print("ОБОБЩЕНИЕ")
        print("=" * 70)
        print()

        print(f"Ядра тествани: {self.overall_stats['cores_tested']}")
        print(f"Ядра успешни: {self.overall_stats['cores_passed']}")
        print(
            f"Ядра с проблеми: {self.overall_stats['cores_tested'] - self.overall_stats['cores_passed']}"
        )
        print()

        print(f"Общо тестове: {self.overall_stats['total_tests']}")
        print(f"Успешни: {self.overall_stats['total_passed']}")
        print(f"Неуспешни: {self.overall_stats['total_failed']}")

        if self.overall_stats['total_tests'] > 0:
            success_rate = (
                self.overall_stats['total_passed'] / self.overall_stats['total_tests']
            ) * 100
            print(f"Процент успех: {success_rate:.1f}%")

        print("\n" + "=" * 70)
        print("ДЕТАЙЛИ ПО ЯДРА")
        print("=" * 70)

        for core_name, suite in self.suites.items():
            summary = suite.summary()
            status = "✅" if summary["failed"] == 0 else "⚠️"
            print(f"\n{status} {core_name}")
            print(
                f"  Тестове: {summary['passed']}/{summary['total']} passed ({summary['success_rate']:.1f}%)"
            )

            # Показване на неуспешни тестове
            failed_tests = [t for t in suite.tests if not t.success]
            if failed_tests:
                print("  Неуспешни тестове:")
                for test in failed_tests:
                    print(f"    - {test.name}: {test.error}")

        print("\n" + "=" * 70)


def main():
    """Главна функция"""
    tester = SystemTester()
    tester.run_all_tests()
    tester.print_summary()

    # Exit code според резултатите
    if tester.overall_stats['total_failed'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
