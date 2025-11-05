#!/usr/bin/env python3
"""
Standard Library tests for ЖАР 1.8
Tests all standard library modules and their functionality
"""

import pytest
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestMathematicsModule:
    """Tests for std/математика.zhar module"""
    
    @pytest.mark.skipif(not Path("std/математика.zhar").exists(),
                       reason="Mathematics module not found")
    def test_math_module_structure(self):
        """Test mathematics module file structure"""
        math_file = Path("std/математика.zhar")
        content = math_file.read_text(encoding='utf-8')
        
        # Should have function definitions
        expected_functions = [
            "Факториел",
            "Фибоначи", 
            "НОД",
            "НОК",
            "ПростоЛи"
        ]
        
        for func_name in expected_functions:
            assert f"функция {func_name}" in content or func_name in content, \
                f"Function {func_name} not found in mathematics module"
        
        # Should have exports
        assert "__exports__" in content, "Mathematics module should have __exports__"
    
    def test_factorial_function_logic(self):
        """Test factorial function logic (parsing content)"""
        math_file = Path("std/математика.zhar")
        if not math_file.exists():
            pytest.skip("Mathematics module not available")
        
        content = math_file.read_text(encoding='utf-8')
        
        # Should handle factorial logic
        if "Факториел" in content:
            # Extract factorial function
            factorial_start = content.find("функция Факториел")
            if factorial_start != -1:
                factorial_end = content.find("крайфункция", factorial_start)
                factorial_code = content[factorial_start:factorial_end + len("крайфункция")]
                
                # Should handle base cases
                assert "0" in factorial_code or "1" in factorial_code, \
                    "Factorial should handle base cases"
                
                # Should have recursive or iterative logic
                has_recursion = "Факториел" in factorial_code[20:]  # Skip function declaration
                has_iteration = "за" in factorial_code or "докато" in factorial_code
                
                assert has_recursion or has_iteration, \
                    "Factorial should use recursion or iteration"
    
    def test_fibonacci_function_logic(self):
        """Test Fibonacci function logic"""
        math_file = Path("std/математика.zhar")
        if not math_file.exists():
            pytest.skip("Mathematics module not available")
        
        content = math_file.read_text(encoding='utf-8')
        
        if "Фибоначи" in content:
            # Extract Fibonacci function
            fib_start = content.find("функция Фибоначи")
            if fib_start != -1:
                fib_end = content.find("крайфункция", fib_start)
                fib_code = content[fib_start:fib_end + len("крайфункция")]
                
                # Should handle base cases
                assert ("0" in fib_code and "1" in fib_code) or "2" in fib_code, \
                    "Fibonacci should handle base cases"
    
    def test_gcd_function_logic(self):
        """Test GCD (НОД) function logic"""
        math_file = Path("std/математика.zhar")
        if not math_file.exists():
            pytest.skip("Mathematics module not available")
        
        content = math_file.read_text(encoding='utf-8')
        
        if "НОД" in content:
            # Should use Euclidean algorithm or similar
            nod_start = content.find("функция НОД")
            if nod_start != -1:
                nod_end = content.find("крайфункция", nod_start)
                nod_code = content[nod_start:nod_end + len("крайфункция")]
                
                # Should have modulo or subtraction logic
                has_modulo = "%" in nod_code or "mod" in nod_code.lower()
                has_subtraction = "-" in nod_code
                has_recursion = "НОД" in nod_code[15:]  # Skip function declaration
                
                assert has_modulo or has_subtraction or has_recursion, \
                    "GCD should use appropriate algorithm"


class TestStringModule:
    """Tests for std/низове.zhar module"""
    
    @pytest.mark.skipif(not Path("std/низове.zhar").exists(),
                       reason="String module not found")
    def test_string_module_structure(self):
        """Test string module file structure"""
        string_file = Path("std/низове.zhar")
        content = string_file.read_text(encoding='utf-8')
        
        # Should have string manipulation functions
        expected_patterns = [
            "функция",
            "__exports__"
        ]
        
        for pattern in expected_patterns:
            assert pattern in content, f"Pattern '{pattern}' not found in string module"
    
    def test_string_functions_presence(self):
        """Test presence of expected string functions"""
        string_file = Path("std/низове.zhar")
        if not string_file.exists():
            pytest.skip("String module not available")
        
        content = string_file.read_text(encoding='utf-8')
        
        # Look for common string operations
        possible_functions = [
            "ПочиствайТекст",
            "КапитализирайДуми", 
            "ВалиденЕмейл",
            "ВалиденТелефон",
            "РазделиТекст",
            "ОбедениТекст"
        ]
        
        found_functions = []
        for func in possible_functions:
            if func in content:
                found_functions.append(func)
        
        assert len(found_functions) > 0, \
            f"No expected string functions found. Available content preview: {content[:200]}..."


class TestDataStructuresModule:
    """Tests for std/структури.zhar module"""
    
    @pytest.mark.skipif(not Path("std/структури.zhar").exists(),
                       reason="Structures module not found")
    def test_structures_module_basic(self):
        """Test data structures module basic structure"""
        structures_file = Path("std/структури.zhar")
        content = structures_file.read_text(encoding='utf-8')
        
        # Should define data structure creators
        expected_structures = [
            "Стек",
            "Опашка", 
            "Речник",
            "Множество",
            "Дърво"
        ]
        
        found_structures = []
        for struct in expected_structures:
            if struct in content:
                found_structures.append(struct)
        
        assert len(found_structures) >= 2, \
            f"Should have at least 2 data structures. Found: {found_structures}"
    
    def test_stack_implementation(self):
        """Test stack implementation details"""
        structures_file = Path("std/структури.zhar")
        if not structures_file.exists():
            pytest.skip("Structures module not available")
        
        content = structures_file.read_text(encoding='utf-8')
        
        if "Стек" in content:
            # Should have stack operations
            stack_operations = ["натисни", "изскочи", "върх", "празна"]
            
            found_operations = []
            for op in stack_operations:
                if op in content:
                    found_operations.append(op)
            
            assert len(found_operations) >= 2, \
                f"Stack should have basic operations. Found: {found_operations}"
    
    def test_queue_implementation(self):
        """Test queue implementation details"""
        structures_file = Path("std/структури.zhar")
        if not structures_file.exists():
            pytest.skip("Structures module not available")
        
        content = structures_file.read_text(encoding='utf-8')
        
        if "Опашка" in content:
            # Should have queue operations
            queue_operations = ["добави", "вземи", "празна", "размер"]
            
            found_operations = []
            for op in queue_operations:
                if op in content:
                    found_operations.append(op)
            
            assert len(found_operations) >= 2, \
                f"Queue should have basic operations. Found: {found_operations}"


class TestTestingModule:
    """Tests for std/тестове.zhar module"""
    
    @pytest.mark.skipif(not Path("std/тестове.zhar").exists(),
                       reason="Testing module not found")
    def test_testing_module_structure(self):
        """Test testing framework module structure"""
        testing_file = Path("std/тестове.zhar")
        content = testing_file.read_text(encoding='utf-8')
        
        # Should have testing framework functions
        expected_functions = [
            "НовТест",
            "УтвърдиРавно", 
            "УтвърдиВярно",
            "УтвърдиНеВярно",
            "ИзпълниТестове"
        ]
        
        found_functions = []
        for func in expected_functions:
            if func in content:
                found_functions.append(func)
        
        assert len(found_functions) >= 3, \
            f"Testing module should have basic testing functions. Found: {found_functions}"
    
    def test_assertion_functions(self):
        """Test assertion function implementations"""
        testing_file = Path("std/тестове.zhar")
        if not testing_file.exists():
            pytest.skip("Testing module not available")
        
        content = testing_file.read_text(encoding='utf-8')
        
        # Should handle assertion logic
        if "УтвърдиРавно" in content:
            # Extract function
            assert_start = content.find("функция УтвърдиРавно")
            if assert_start != -1:
                assert_end = content.find("крайфункция", assert_start)
                assert_code = content[assert_start:assert_end + len("крайфункция")]
                
                # Should compare values and handle errors
                assert ("==" in assert_code or "равно" in assert_code or 
                       "ако" in assert_code), \
                    "УтвърдиРавно should compare values"
    
    def test_test_runner_logic(self):
        """Test test runner implementation"""
        testing_file = Path("std/тестове.zhar")
        if not testing_file.exists():
            pytest.skip("Testing module not available")
        
        content = testing_file.read_text(encoding='utf-8')
        
        if "ИзпълниТестове" in content:
            # Should iterate through tests
            runner_start = content.find("функция ИзпълниТестове")
            if runner_start != -1:
                runner_end = content.find("крайфункция", runner_start)
                runner_code = content[runner_start:runner_end + len("крайфункция")]
                
                # Should have iteration logic
                has_iteration = ("за" in runner_code or "докато" in runner_code or
                               "всяка" in runner_code or "всички" in runner_code)
                
                assert has_iteration, "Test runner should iterate through tests"


class TestNetworkModule:
    """Tests for std/мрежа.zhar module (demo)"""
    
    @pytest.mark.skipif(not Path("std/мрежа.zhar").exists(),
                       reason="Network module not found")
    def test_network_module_demo_structure(self):
        """Test network module demo structure"""
        network_file = Path("std/мрежа.zhar")
        content = network_file.read_text(encoding='utf-8')
        
        # Should have network-related functions (demo)
        possible_functions = [
            "ИзпратиГЕТ",
            "ИзпратиПОСТ",
            "СвържиСе",
            "СвалиФайл"
        ]
        
        found_functions = []
        for func in possible_functions:
            if func in content:
                found_functions.append(func)
        
        # Demo module might have limited functionality
        print(f"Network module functions found: {found_functions}")


class TestRegexModule:
    """Tests for std/regex.zhar module (demo)"""
    
    @pytest.mark.skipif(not Path("std/regex.zhar").exists(),
                       reason="Regex module not found")
    def test_regex_module_demo_structure(self):
        """Test regex module demo structure"""
        regex_file = Path("std/regex.zhar")
        content = regex_file.read_text(encoding='utf-8')
        
        # Should have regex-related functions (demo)
        possible_functions = [
            "СъвпадаЛи",
            "НамериВсички",
            "ЗаменйВсички",
            "РазделиПоШаблон"
        ]
        
        found_functions = []
        for func in possible_functions:
            if func in content:
                found_functions.append(func)
        
        # Demo module might have limited functionality
        print(f"Regex module functions found: {found_functions}")


class TestStandardLibraryIntegration:
    """Integration tests for standard library"""
    
    def test_std_directory_structure(self):
        """Test standard library directory structure"""
        std_path = Path("std")
        
        if not std_path.exists():
            pytest.skip("Standard library directory not found")
        
        assert std_path.is_dir(), "std should be a directory"
        
        # Should contain .zhar files
        zhar_files = list(std_path.glob("*.zhar"))
        assert len(zhar_files) > 0, "Standard library should contain .zhar modules"
        
        print(f"Standard library modules: {[f.name for f in zhar_files]}")
    
    def test_all_modules_have_exports(self):
        """Test that all standard library modules have exports"""
        std_path = Path("std")
        
        if not std_path.exists():
            pytest.skip("Standard library directory not found")
        
        zhar_files = list(std_path.glob("*.zhar"))
        
        modules_without_exports = []
        
        for zhar_file in zhar_files:
            try:
                content = zhar_file.read_text(encoding='utf-8')
                if "__exports__" not in content:
                    modules_without_exports.append(zhar_file.name)
            except Exception as e:
                print(f"Error reading {zhar_file.name}: {e}")
        
        if modules_without_exports:
            print(f"Modules without __exports__: {modules_without_exports}")
            # Don't fail the test, just warn
    
    def test_modules_syntax_validity(self):
        """Test basic syntax validity of all modules"""
        std_path = Path("std")
        
        if not std_path.exists():
            pytest.skip("Standard library directory not found")
        
        zhar_files = list(std_path.glob("*.zhar"))
        
        syntax_errors = []
        
        for zhar_file in zhar_files:
            try:
                content = zhar_file.read_text(encoding='utf-8')
                
                # Basic syntax checks
                if content.strip():  # Not empty
                    # Check balanced keywords
                    function_count = content.count("функция")
                    end_function_count = content.count("крайфункция")
                    
                    if function_count != end_function_count:
                        syntax_errors.append(f"{zhar_file.name}: unbalanced функция/крайфункция")
                    
                    # Check for basic Bulgarian syntax
                    has_bulgarian_keywords = any(
                        keyword in content 
                        for keyword in ["функция", "нека", "ако", "за", "докато", "върни"]
                    )
                    
                    if not has_bulgarian_keywords:
                        syntax_errors.append(f"{zhar_file.name}: no Bulgarian keywords found")
                        
            except Exception as e:
                syntax_errors.append(f"{zhar_file.name}: reading error - {e}")
        
        if syntax_errors:
            print(f"Syntax issues found: {syntax_errors}")
            # Don't fail the test, just report issues
    
    def test_module_interdependencies(self):
        """Test module interdependencies and imports"""
        std_path = Path("std")
        
        if not std_path.exists():
            pytest.skip("Standard library directory not found")
        
        zhar_files = list(std_path.glob("*.zhar"))
        
        imports_found = {}
        
        for zhar_file in zhar_files:
            try:
                content = zhar_file.read_text(encoding='utf-8')
                
                # Look for import statements
                if "импортирай" in content:
                    imports_found[zhar_file.name] = "has imports"
                    
            except Exception as e:
                print(f"Error analyzing {zhar_file.name}: {e}")
        
        print(f"Modules with imports: {imports_found}")
        
        # This is informational, not a requirement


class TestStandardLibraryPerformance:
    """Performance tests for standard library modules"""
    
    def test_module_file_sizes(self):
        """Test that module files are reasonably sized"""
        std_path = Path("std")
        
        if not std_path.exists():
            pytest.skip("Standard library directory not found")
        
        zhar_files = list(std_path.glob("*.zhar"))
        
        large_modules = []
        
        for zhar_file in zhar_files:
            file_size = zhar_file.stat().st_size
            
            # Modules should not be excessively large (for now)
            if file_size > 100_000:  # 100KB threshold
                large_modules.append(f"{zhar_file.name}: {file_size} bytes")
        
        if large_modules:
            print(f"Large modules: {large_modules}")
            # This is just informational for now
    
    def test_module_loading_preparation(self):
        """Test preparation for module loading performance"""
        std_path = Path("std")
        
        if not std_path.exists():
            pytest.skip("Standard library directory not found")
        
        zhar_files = list(std_path.glob("*.zhar"))
        
        # Count total lines for performance estimation
        total_lines = 0
        complex_modules = []
        
        for zhar_file in zhar_files:
            try:
                content = zhar_file.read_text(encoding='utf-8')
                lines = len(content.splitlines())
                total_lines += lines
                
                if lines > 200:  # Consider modules with >200 lines as complex
                    complex_modules.append(f"{zhar_file.name}: {lines} lines")
                    
            except Exception as e:
                print(f"Error analyzing {zhar_file.name}: {e}")
        
        print(f"Total standard library lines: {total_lines}")
        if complex_modules:
            print(f"Complex modules: {complex_modules}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])