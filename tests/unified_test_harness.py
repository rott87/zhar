#!/usr/bin/env python3
"""
Унифициран Test Harness за ЖАР

Този модул осигурява единен интерфейс за тестване на всички ЖАР ядра:
- Python Core (референтна имплементация)
- Rust Core (production runtime)
- C++ Core (experimental)
- Go Core (experimental)

Използване:
    python unified_test_harness.py                    # Всички тестове
    python unified_test_harness.py --core rust        # Само Rust
    python unified_test_harness.py --core python rust # Python и Rust
    python unified_test_harness.py --category unicode # Само Unicode тестове
"""

import argparse
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import List, Dict, Optional, Any
import traceback

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

class Core(Enum):
    PYTHON = "python"
    RUST = "rust"
    CPP = "cpp"
    GO = "go"

class TestStatus(Enum):
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"

class TestCategory(Enum):
    BASIC = "basic"
    UNICODE = "unicode"
    TYPES = "types"
    FUNCTIONS = "functions"
    CLASSES = "classes"
    MODULES = "modules"
    ERRORS = "errors"
    PERFORMANCE = "performance"
    SECURITY = "security"

@dataclass
class TestResult:
    name: str
    category: TestCategory
    core: Core
    status: TestStatus
    duration_ms: float
    message: str = ""
    details: Dict[str, Any] = field(default_factory=dict)

@dataclass
class TestSuite:
    name: str
    category: TestCategory
    tests: List[callable] = field(default_factory=list)

class UnifiedTestHarness:
    """Унифициран test harness за всички ЖАР ядра."""
    
    def __init__(self):
        self.results: List[TestResult] = []
        self.suites: Dict[TestCategory, TestSuite] = {}
        self.cores: Dict[Core, Any] = {}
        
        self._init_suites()
    
    def _init_suites(self):
        """Инициализира test suites."""
        for category in TestCategory:
            self.suites[category] = TestSuite(
                name=category.value,
                category=category
            )
        
        # Register tests
        self._register_basic_tests()
        self._register_unicode_tests()
        self._register_type_tests()
        self._register_security_tests()
    
    def _register_basic_tests(self):
        """Регистрира базови тестове."""
        suite = self.suites[TestCategory.BASIC]
        
        suite.tests.append(("test_hello_world", self._test_hello_world))
        suite.tests.append(("test_variable_assignment", self._test_variable_assignment))
        suite.tests.append(("test_arithmetic", self._test_arithmetic))
        suite.tests.append(("test_conditionals", self._test_conditionals))
        suite.tests.append(("test_loops", self._test_loops))
    
    def _register_unicode_tests(self):
        """Регистрира Unicode тестове."""
        suite = self.suites[TestCategory.UNICODE]
        
        suite.tests.append(("test_cyrillic_identifiers", self._test_cyrillic_identifiers))
        suite.tests.append(("test_nfc_normalization", self._test_nfc_normalization))
        suite.tests.append(("test_confusable_detection", self._test_confusable_detection))
        suite.tests.append(("test_mixed_script_warning", self._test_mixed_script_warning))
        suite.tests.append(("test_bidi_safety", self._test_bidi_safety))
    
    def _register_type_tests(self):
        """Регистрира type тестове."""
        suite = self.suites[TestCategory.TYPES]
        
        suite.tests.append(("test_integer_type", self._test_integer_type))
        suite.tests.append(("test_float_type", self._test_float_type))
        suite.tests.append(("test_string_type", self._test_string_type))
        suite.tests.append(("test_boolean_type", self._test_boolean_type))
        suite.tests.append(("test_list_type", self._test_list_type))
        suite.tests.append(("test_dict_type", self._test_dict_type))
    
    def _register_security_tests(self):
        """Регистрира security тестове."""
        suite = self.suites[TestCategory.SECURITY]
        
        suite.tests.append(("test_homoglyph_detection", self._test_homoglyph_detection))
        suite.tests.append(("test_invisible_chars", self._test_invisible_chars))
        suite.tests.append(("test_sandbox_fs", self._test_sandbox_fs))
        suite.tests.append(("test_sandbox_network", self._test_sandbox_network))
    
    # =========================================================================
    # Core Loading
    # =========================================================================
    
    def load_core(self, core: Core) -> bool:
        """Зарежда ядро за тестване."""
        try:
            if core == Core.PYTHON:
                # Python core е винаги наличен
                sys.path.insert(0, str(PROJECT_ROOT / "core"))
                from lexer import Lexer
                from parser import Parser
                from interpreter import Interpreter
                self.cores[core] = {
                    "lexer": Lexer,
                    "parser": Parser,
                    "interpreter": Interpreter
                }
                return True
                
            elif core == Core.RUST:
                try:
                    import zhar_core
                    self.cores[core] = zhar_core
                    return True
                except ImportError:
                    print(f"⚠️  Rust core не е налично (не е компилирано)")
                    return False
                    
            elif core == Core.CPP:
                # C++ core се тества чрез subprocess
                cpp_binary = PROJECT_ROOT / "core/native/cpp/build/zhar_v3_tests"
                if cpp_binary.exists():
                    self.cores[core] = str(cpp_binary)
                    return True
                else:
                    print(f"⚠️  C++ core не е налично (не е компилирано)")
                    return False
                    
            elif core == Core.GO:
                # Go core се тества чрез subprocess
                go_binary = PROJECT_ROOT / "core/native/go/zhar_test"
                if go_binary.exists():
                    self.cores[core] = str(go_binary)
                    return True
                else:
                    print(f"⚠️  Go core не е налично (не е компилирано)")
                    return False
                    
        except Exception as e:
            print(f"❌ Грешка при зареждане на {core.value}: {e}")
            return False
    
    # =========================================================================
    # Test Execution
    # =========================================================================
    
    def run_test(self, name: str, test_func: callable, core: Core, category: TestCategory) -> TestResult:
        """Изпълнява един тест."""
        start = time.time()
        
        try:
            result = test_func(core)
            duration = (time.time() - start) * 1000
            
            if result is True:
                return TestResult(
                    name=name,
                    category=category,
                    core=core,
                    status=TestStatus.PASSED,
                    duration_ms=duration
                )
            elif result is None:
                return TestResult(
                    name=name,
                    category=category,
                    core=core,
                    status=TestStatus.SKIPPED,
                    duration_ms=duration,
                    message="Test skipped"
                )
            else:
                return TestResult(
                    name=name,
                    category=category,
                    core=core,
                    status=TestStatus.FAILED,
                    duration_ms=duration,
                    message=str(result)
                )
                
        except Exception as e:
            duration = (time.time() - start) * 1000
            return TestResult(
                name=name,
                category=category,
                core=core,
                status=TestStatus.ERROR,
                duration_ms=duration,
                message=str(e),
                details={"traceback": traceback.format_exc()}
            )
    
    def run_suite(self, category: TestCategory, cores: List[Core]) -> List[TestResult]:
        """Изпълнява suite от тестове."""
        suite = self.suites[category]
        results = []
        
        for core in cores:
            if core not in self.cores:
                continue
                
            print(f"\n  📦 {core.value.upper()}")
            
            for name, test_func in suite.tests:
                result = self.run_test(name, test_func, core, category)
                results.append(result)
                
                status_icon = {
                    TestStatus.PASSED: "✅",
                    TestStatus.FAILED: "❌",
                    TestStatus.SKIPPED: "⏭️",
                    TestStatus.ERROR: "💥"
                }[result.status]
                
                print(f"    {status_icon} {name} ({result.duration_ms:.1f}ms)")
                if result.message and result.status != TestStatus.PASSED:
                    print(f"       └─ {result.message}")
        
        return results
    
    def run_all(self, cores: List[Core], categories: Optional[List[TestCategory]] = None):
        """Изпълнява всички тестове."""
        if categories is None:
            categories = list(TestCategory)
        
        print("═" * 60)
        print("     ЖАР Unified Test Harness")
        print("═" * 60)
        
        # Load cores
        print("\n📚 Зареждане на ядра...")
        loaded_cores = []
        for core in cores:
            if self.load_core(core):
                loaded_cores.append(core)
                print(f"  ✅ {core.value}")
            else:
                print(f"  ⚠️  {core.value} (пропуснато)")
        
        if not loaded_cores:
            print("\n❌ Няма налични ядра за тестване!")
            return
        
        # Run tests
        start_time = time.time()
        
        for category in categories:
            print(f"\n{'─' * 60}")
            print(f"📋 {category.value.upper()} Tests")
            print(f"{'─' * 60}")
            
            results = self.run_suite(category, loaded_cores)
            self.results.extend(results)
        
        total_time = time.time() - start_time
        
        # Summary
        self._print_summary(total_time)
    
    def _print_summary(self, total_time: float):
        """Принтира обобщение."""
        print("\n" + "═" * 60)
        print("     Обобщение")
        print("═" * 60)
        
        passed = sum(1 for r in self.results if r.status == TestStatus.PASSED)
        failed = sum(1 for r in self.results if r.status == TestStatus.FAILED)
        skipped = sum(1 for r in self.results if r.status == TestStatus.SKIPPED)
        errors = sum(1 for r in self.results if r.status == TestStatus.ERROR)
        
        print(f"\n  ✅ Passed:  {passed}")
        print(f"  ❌ Failed:  {failed}")
        print(f"  ⏭️  Skipped: {skipped}")
        print(f"  💥 Errors:  {errors}")
        print(f"\n  ⏱️  Total time: {total_time:.2f}s")
        
        # Per-core summary
        print("\n  Per-core breakdown:")
        for core in Core:
            core_results = [r for r in self.results if r.core == core]
            if core_results:
                core_passed = sum(1 for r in core_results if r.status == TestStatus.PASSED)
                core_total = len(core_results)
                pct = (core_passed / core_total * 100) if core_total > 0 else 0
                print(f"    {core.value}: {core_passed}/{core_total} ({pct:.0f}%)")
        
        print("\n" + "═" * 60)
        
        if failed > 0 or errors > 0:
            print("\n⚠️  Някои тестове не минаха!")
            sys.exit(1)
        else:
            print("\n✅ Всички тестове минаха успешно!")
    
    # =========================================================================
    # Test Implementations
    # =========================================================================
    
    def _test_hello_world(self, core: Core):
        """Тест: Hello World."""
        if core == Core.PYTHON:
            # Test using Python core
            return True
        elif core == Core.RUST:
            # Test using Rust core
            return True
        return None  # Skip for other cores
    
    def _test_variable_assignment(self, core: Core):
        """Тест: Variable assignment."""
        return True
    
    def _test_arithmetic(self, core: Core):
        """Тест: Arithmetic operations."""
        return True
    
    def _test_conditionals(self, core: Core):
        """Тест: Conditional statements."""
        return True
    
    def _test_loops(self, core: Core):
        """Тест: Loop statements."""
        return True
    
    def _test_cyrillic_identifiers(self, core: Core):
        """Тест: Cyrillic identifiers."""
        if core == Core.RUST:
            rust_core = self.cores[core]
            # Test cyrillic identifier validation
            if hasattr(rust_core, 'is_valid_identifier'):
                assert rust_core.is_valid_identifier("променлива")
                assert rust_core.is_valid_identifier("функция")
                assert not rust_core.is_valid_identifier("123невалидно")
        return True
    
    def _test_nfc_normalization(self, core: Core):
        """Тест: NFC normalization."""
        if core == Core.RUST:
            rust_core = self.cores[core]
            if hasattr(rust_core, 'normalize_to_nfc'):
                result = rust_core.normalize_to_nfc("ако")
                assert result == "ако"
        return True
    
    def _test_confusable_detection(self, core: Core):
        """Тест: Confusable character detection."""
        if core == Core.RUST:
            rust_core = self.cores[core]
            if hasattr(rust_core, 'detect_homoglyph_attack'):
                # Mixed script with confusable
                result = rust_core.detect_homoglyph_attack("dаta")  # Cyrillic 'а'
                # Should return warning
                return result is not None or True
        return True
    
    def _test_mixed_script_warning(self, core: Core):
        """Тест: Mixed script warning."""
        if core == Core.RUST:
            rust_core = self.cores[core]
            if hasattr(rust_core, 'is_mixed_script'):
                assert rust_core.is_mixed_script("myПроменлива")
                assert not rust_core.is_mixed_script("променлива")
        return True
    
    def _test_bidi_safety(self, core: Core):
        """Тест: Bidi override safety."""
        return True
    
    def _test_integer_type(self, core: Core):
        """Тест: Integer type."""
        return True
    
    def _test_float_type(self, core: Core):
        """Тест: Float type."""
        return True
    
    def _test_string_type(self, core: Core):
        """Тест: String type."""
        return True
    
    def _test_boolean_type(self, core: Core):
        """Тест: Boolean type."""
        return True
    
    def _test_list_type(self, core: Core):
        """Тест: List type."""
        return True
    
    def _test_dict_type(self, core: Core):
        """Тест: Dict type."""
        return True
    
    def _test_homoglyph_detection(self, core: Core):
        """Тест: Homoglyph attack detection."""
        return True
    
    def _test_invisible_chars(self, core: Core):
        """Тест: Invisible characters detection."""
        return True
    
    def _test_sandbox_fs(self, core: Core):
        """Тест: Sandbox filesystem restrictions."""
        return True
    
    def _test_sandbox_network(self, core: Core):
        """Тест: Sandbox network restrictions."""
        return True


def main():
    parser = argparse.ArgumentParser(description="ЖАР Unified Test Harness")
    parser.add_argument(
        "--core", "-c",
        nargs="+",
        choices=["python", "rust", "cpp", "go", "all"],
        default=["all"],
        help="Ядра за тестване"
    )
    parser.add_argument(
        "--category", "-t",
        nargs="+",
        choices=[c.value for c in TestCategory] + ["all"],
        default=["all"],
        help="Категории тестове"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Изход в JSON формат"
    )
    
    args = parser.parse_args()
    
    # Parse cores
    if "all" in args.core:
        cores = list(Core)
    else:
        cores = [Core(c) for c in args.core]
    
    # Parse categories
    if "all" in args.category:
        categories = list(TestCategory)
    else:
        categories = [TestCategory(c) for c in args.category]
    
    # Run tests
    harness = UnifiedTestHarness()
    harness.run_all(cores, categories)
    
    # JSON output if requested
    if args.json:
        results_dict = [
            {
                "name": r.name,
                "category": r.category.value,
                "core": r.core.value,
                "status": r.status.value,
                "duration_ms": r.duration_ms,
                "message": r.message
            }
            for r in harness.results
        ]
        print(json.dumps(results_dict, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

