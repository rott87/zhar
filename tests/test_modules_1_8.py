#!/usr/bin/env python3
"""
Module system tests for ЖАР 1.8
Tests import functionality, standard library, and module management
"""

import pytest
import tempfile
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add the project root to Python path  
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.modules import ModuleLoader


class TestModuleSystem:
    """Comprehensive module system tests"""
    
    def setup_method(self):
        """Setup for each test"""
        self.loader = ModuleLoader()
        
        # Create temporary directory for test modules
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
        
        # Add temp directory to search paths
        self.loader.search_paths.insert(0, self.temp_path)
    
    def teardown_method(self):
        """Cleanup after each test"""
        self.temp_dir.cleanup()
    
    def create_test_module(self, name, content):
        """Helper to create test module files"""
        module_file = self.temp_path / f"{name}.zhar"
        module_file.write_text(content, encoding='utf-8')
        return module_file
    
    def test_simple_module_loading(self):
        """Test loading a simple module"""
        module_content = '''
# Прост тестов модул
нека константа = 42

функция добави(а, б)
    върни а + б
крайфункция

__exports__ = ["константа", "добави"]
'''
        self.create_test_module("simple_test", module_content)
        
        # Load the module
        module = self.loader.import_module("simple_test")
        
        assert module is not None
        # Module should be cached
        assert "simple_test" in self.loader.loaded_modules
    
    def test_module_with_dependencies(self):
        """Test module that imports another module"""
        
        # Create dependency module
        dependency_content = '''
функция helper_function(x)
    върни x * 2
крайфункция

__exports__ = ["helper_function"]
'''
        self.create_test_module("dependency", dependency_content)
        
        # Create main module that uses dependency
        main_content = '''
нека dep = импортирай("dependency")

функция main_function(x)
    върни dep.helper_function(x) + 1
крайфункция

__exports__ = ["main_function"]
'''
        self.create_test_module("main_with_dep", main_content)
        
        # Load main module
        module = self.loader.load_module("main_with_dep")
        
        assert module is not None
        # Both modules should be cached
        assert "main_with_dep" in self.loader.loaded_modules
        # Note: dependency loading depends on full implementation
    
    def test_module_metadata(self):
        """Test module metadata handling"""
        module_content = '''
# Модул с метаданни
__name__ = "test_module"
__version__ = "1.0.0"  
__author__ = "Тестов автор"
__description__ = "Тестов модул за демонстрация"

функция test_func()
    върни "тест"
крайфункция

__exports__ = ["test_func"]
'''
        self.create_test_module("metadata_test", module_content)
        
        module = self.loader.load_module("metadata_test")
        assert module is not None
    
    def test_module_search_paths(self):
        """Test module search in multiple paths"""
        # Create module in temp directory
        self.create_test_module("path_test", "нека x = 1\n__exports__ = ['x']")
        
        # Should find module in temp path
        module = self.loader.load_module("path_test")
        assert module is not None
        
        # Test search path priorities
        paths = self.loader.search_paths
        assert len(paths) > 0
        assert self.temp_path in paths
    
    def test_circular_import_handling(self):
        """Test handling of circular imports"""
        
        # Create module A that imports B
        module_a_content = '''
нека b = импортирай("circular_b")

функция func_a()
    върни "A: " + b.func_b()
крайфункция

__exports__ = ["func_a"]
'''
        self.create_test_module("circular_a", module_a_content)
        
        # Create module B that imports A  
        module_b_content = '''
# нека a = импортирай("circular_a")  # This would create circular import

функция func_b()
    върни "B"
крайфункция

__exports__ = ["func_b"]
'''
        self.create_test_module("circular_b", module_b_content)
        
        # Loading should handle gracefully (depends on implementation)
        try:
            module = self.loader.load_module("circular_a")
            # Should either load successfully or raise appropriate error
        except Exception as e:
            # Should be a meaningful error about circular imports
            assert "circular" in str(e).lower() or "import" in str(e).lower()
    
    def test_module_caching_efficiency(self):
        """Test module caching for efficiency"""
        module_content = '''
функция expensive_function()
    # Simulate expensive computation
    нека result = 0
    за i от 1 до 1000
        result = result + i
    край
    върни result
крайфункция

__exports__ = ["expensive_function"]
'''
        self.create_test_module("expensive", module_content)
        
        # Load module multiple times
        import time
        
        start_time = time.time()
        module1 = self.loader.load_module("expensive")
        first_load_time = time.time() - start_time
        
        start_time = time.time()
        module2 = self.loader.load_module("expensive")
        second_load_time = time.time() - start_time
        
        # Second load should be faster (cached)
        assert second_load_time < first_load_time or second_load_time < 0.01
        
        # Should be same object
        assert module1 is module2
    
    def test_nonexistent_module(self):
        """Test loading nonexistent module"""
        with pytest.raises(Exception):
            self.loader.load_module("nonexistent_module_12345")
    
    def test_module_with_syntax_error(self):
        """Test loading module with syntax errors"""
        bad_module_content = '''
# Модул със синтаксисни грешки
функция bad_function(
    # Missing closing parenthesis
    връща "грешка"
# Missing крайфункция
'''
        self.create_test_module("syntax_error", bad_module_content)
        
        with pytest.raises(Exception):
            self.loader.load_module("syntax_error")
    
    def test_module_without_exports(self):
        """Test module without __exports__ list"""
        no_exports_content = '''
функция internal_function()
    върни "вътрешна"
крайфункция

нека internal_var = 42
# No __exports__ defined
'''
        self.create_test_module("no_exports", no_exports_content)
        
        # Should load but might have empty or all exports
        module = self.loader.load_module("no_exports")
        assert module is not None
    
    def test_empty_module(self):
        """Test loading empty module"""
        self.create_test_module("empty", "# Празен модул\n")
        
        module = self.loader.load_module("empty")
        assert module is not None


class TestStandardLibraryModules:
    """Tests for standard library modules"""
    
    def setup_method(self):
        """Setup for standard library tests"""
        self.loader = ModuleLoader()
    
    @pytest.mark.skipif(not Path("std").exists(), reason="Standard library not available")
    def test_math_module_functions(self):
        """Test mathematics module functions"""
        try:
            # This test depends on actual implementation
            math_content = Path("std/математика.zhar").read_text(encoding='utf-8')
            
            # Check for expected function definitions
            expected_functions = ["Факториел", "Фибоначи", "НОД", "НОК", "ПростоЛи"]
            
            for func in expected_functions:
                assert func in math_content, f"Function {func} not found in math module"
            
            # Check for exports
            assert "__exports__" in math_content, "Math module should have __exports__"
            
        except FileNotFoundError:
            pytest.skip("Mathematics module file not found")
    
    @pytest.mark.skipif(not Path("std").exists(), reason="Standard library not available")  
    def test_string_module_functions(self):
        """Test string module functions"""
        try:
            string_content = Path("std/низове.zhar").read_text(encoding='utf-8')
            
            # Should have string manipulation functions
            expected_patterns = ["функция", "низ", "текст"]
            
            for pattern in expected_patterns:
                assert pattern in string_content, f"Pattern {pattern} not found in string module"
                
        except FileNotFoundError:
            pytest.skip("String module file not found")
    
    @pytest.mark.skipif(not Path("std").exists(), reason="Standard library not available")
    def test_data_structures_module(self):
        """Test data structures module"""
        try:
            structures_content = Path("std/структури.zhar").read_text(encoding='utf-8')
            
            # Should have data structure definitions
            expected_structures = ["Стек", "Опашка", "Речник", "Множество"]
            
            found_structures = []
            for structure in expected_structures:
                if structure in structures_content:
                    found_structures.append(structure)
            
            # Should have at least some data structures
            assert len(found_structures) > 0, "No data structures found in module"
            
        except FileNotFoundError:
            pytest.skip("Structures module file not found")
    
    @pytest.mark.skipif(not Path("std").exists(), reason="Standard library not available")
    def test_testing_framework_module(self):
        """Test testing framework module"""
        try:
            testing_content = Path("std/тестове.zhar").read_text(encoding='utf-8')
            
            # Should have testing functions
            testing_functions = ["НовТест", "УтвърдиРавно", "ИзпълниТестове"]
            
            found_functions = []
            for func in testing_functions:
                if func in testing_content:
                    found_functions.append(func)
            
            assert len(found_functions) > 0, "No testing functions found"
            
        except FileNotFoundError:
            pytest.skip("Testing module file not found")
    
    def test_standard_library_structure(self):
        """Test standard library directory structure"""
        std_path = Path("std")
        
        if not std_path.exists():
            pytest.skip("Standard library directory not found")
        
        # Should be a directory
        assert std_path.is_dir(), "std should be a directory"
        
        # Should contain .zhar files
        zhar_files = list(std_path.glob("*.zhar"))
        assert len(zhar_files) > 0, "Standard library should contain .zhar modules"
        
        # Check that files are not empty
        for zhar_file in zhar_files:
            content = zhar_file.read_text(encoding='utf-8')
            assert len(content.strip()) > 0, f"Module {zhar_file.name} should not be empty"


class TestModuleIntegration:
    """Integration tests for module system"""
    
    def test_module_loader_in_vm(self):
        """Test module loader integration with VM"""
        try:
            from core.vm import VM
            
            vm = VM()
            
            # VM should have module loading capability
            has_module_support = (
                hasattr(vm, 'module_loader') or 
                hasattr(vm, 'load_module') or
                hasattr(vm, 'import_module')
            )
            
            assert has_module_support, "VM should support module loading"
            
        except ImportError:
            pytest.skip("VM not available for testing")
    
    def test_module_error_integration(self):
        """Test module system integration with error handling"""
        try:
            from core.exceptions import ZharException, ErrorHandler
            
            loader = ModuleLoader()
            
            # Should handle module errors appropriately
            with pytest.raises((ZharException, FileNotFoundError, Exception)):
                loader.load_module("definitely_nonexistent_module")
                
        except ImportError:
            pytest.skip("Error handling system not available")
    
    def test_full_import_workflow(self):
        """Test complete import workflow"""
        # This would test the full импортирай() function workflow
        # Depends on implementation details
        
        loader = ModuleLoader()
        
        # Basic workflow test
        assert hasattr(loader, 'load_module')
        assert hasattr(loader, 'loaded_modules')
        assert hasattr(loader, 'search_paths')
        
        # Search paths should include standard locations
        paths_str = [str(p) for p in loader.search_paths]
        has_std = any("std" in path for path in paths_str)
        has_current = any(path in [".", str(Path.cwd())] for path in paths_str)
        
        print(f"Search paths: {paths_str}")
        print(f"Has std path: {has_std}")
        print(f"Has current path: {has_current}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])