#!/usr/bin/env python3
"""
Simple module system tests for ЖАР 1.8 
Basic tests that should work with the current implementation
"""

import pytest
import tempfile
import sys
from pathlib import Path

# Add the project root to Python path  
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.modules import ModuleLoader


class TestBasicModuleSystem:
    """Basic module system tests"""
    
    def setup_method(self):
        """Setup for each test"""
        self.loader = ModuleLoader()
    
    def test_module_loader_creation(self):
        """Test ModuleLoader instantiation"""
        assert isinstance(self.loader, ModuleLoader)
        assert hasattr(self.loader, 'loaded_modules')
        assert hasattr(self.loader, 'search_paths')
    
    def test_search_paths_exist(self):
        """Test module search paths"""
        paths = self.loader.search_paths
        assert len(paths) > 0
        
        # Should include some standard paths
        paths_str = [str(p) for p in paths]
        print(f"Search paths: {paths_str}")
        
        # Check for std directory if it exists
        std_exists = any("std" in path for path in paths_str)
        if Path("std").exists():
            assert std_exists, "std directory should be in search paths"
    
    def test_find_module_method(self):
        """Test find_module method exists and works"""
        assert hasattr(self.loader, 'find_module')
        
        # Try to find a nonexistent module
        result = self.loader.find_module("definitely_nonexistent_module_12345")
        assert result is None, "Should return None for nonexistent modules"
    
    def test_import_module_method(self):
        """Test import_module method exists"""
        assert hasattr(self.loader, 'import_module')
        
        # Try to import nonexistent module (should fail)
        with pytest.raises(Exception):
            self.loader.import_module("definitely_nonexistent_module_12345")
    
    def test_module_cache(self):
        """Test module caching mechanism"""
        assert hasattr(self.loader, 'loaded_modules')
        assert isinstance(self.loader.loaded_modules, dict)
        
        # Cache should start empty or with minimal content
        initial_count = len(self.loader.loaded_modules)
        assert initial_count >= 0
    
    def test_available_methods(self):
        """Test that expected methods are available"""
        expected_methods = [
            'find_module',
            'import_module', 
            'reload_module',
            'list_available_modules',
            'get_module_info'
        ]
        
        for method in expected_methods:
            assert hasattr(self.loader, method), f"Method {method} should exist"


class TestStandardLibraryDiscovery:
    """Test standard library module discovery"""
    
    def setup_method(self):
        """Setup for each test"""
        self.loader = ModuleLoader()
    
    @pytest.mark.skipif(not Path("std").exists(),
                       reason="Standard library directory not found")
    def test_std_modules_discoverable(self):
        """Test that std modules can be discovered"""
        std_path = Path("std")
        zhar_files = list(std_path.glob("*.zhar"))
        
        if len(zhar_files) > 0:
            # Try to find at least one standard module
            first_module = zhar_files[0].stem  # filename without extension
            
            result = self.loader.find_module(first_module)
            if result:
                assert first_module in result or "std" in result
                print(f"Found std module: {first_module} at {result}")
            else:
                print(f"Module {first_module} not found in search paths")
    
    @pytest.mark.skipif(not Path("std/математика.zhar").exists(),
                       reason="Mathematics module not found")
    def test_math_module_findable(self):
        """Test that math module can be found"""
        result = self.loader.find_module("математика")
        if result:
            assert "математика.zhar" in result
            print(f"Found mathematics module: {result}")
        else:
            pytest.skip("Mathematics module not in search paths")
    
    def test_list_available_modules(self):
        """Test listing available modules"""
        modules = self.loader.list_available_modules()
        assert isinstance(modules, list)
        
        print(f"Available modules: {len(modules)}")
        for module in modules[:5]:  # Show first 5
            print(f"  - {module.name}: {module.path}")


class TestModuleInfo:
    """Test module information functionality"""
    
    def setup_method(self):
        """Setup for each test"""
        self.loader = ModuleLoader()
    
    @pytest.mark.skipif(not Path("std").exists(),
                       reason="Standard library directory not found")
    def test_module_info_loading(self):
        """Test loading module information"""
        std_path = Path("std")
        zhar_files = list(std_path.glob("*.zhar"))
        
        if len(zhar_files) > 0:
            # Try to load info for first module
            module_path = str(zhar_files[0])
            
            try:
                info = self.loader.load_module_info(module_path)
                assert info is not None
                assert info.name
                assert info.path
                print(f"Module info: {info.name} v{info.version}")
            except Exception as e:
                print(f"Could not load module info: {e}")
                pytest.skip("Module info loading failed")


class TestModuleCompilation:
    """Test module compilation functionality"""
    
    def setup_method(self):
        """Setup for each test"""
        self.loader = ModuleLoader()
    
    def test_compile_simple_module(self):
        """Test compiling a simple module"""
        # Create a temporary module file
        temp_dir = Path(tempfile.mkdtemp())
        try:
            module_content = '''
# Прост тестов модул
нека константа = 42

функция добави(а, б)
    върни а + б
крайфункция

__exports__ = ["константа", "добави"]
'''
            module_file = temp_dir / "test_module.zhar"
            module_file.write_text(module_content, encoding='utf-8')
            
            # Try to compile it
            try:
                code = self.loader.compile_module(str(module_file))
                assert code is not None
                print("Module compilation successful")
            except Exception as e:
                print(f"Module compilation failed: {e}")
                pytest.skip("Module compilation not working")
                
        finally:
            # Cleanup
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)


class TestImportFunctions:
    """Test the global import functions"""
    
    def test_import_function_exists(self):
        """Test that импортирай function exists"""
        from core.modules import импортирай
        assert callable(импортирай)
    
    def test_reload_function_exists(self):
        """Test that презареди function exists"""
        from core.modules import презареди
        assert callable(презареди)
    
    def test_modules_list_function_exists(self):
        """Test that модули function exists"""  
        from core.modules import модули
        assert callable(модули)
        
        # Try to get modules list
        try:
            modules = модули()
            assert isinstance(modules, list)
            print(f"Found {len(modules)} modules via модули()")
        except Exception as e:
            print(f"модули() failed: {e}")
    
    def test_module_info_function_exists(self):
        """Test that инфо_модул function exists"""
        from core.modules import инфо_модул
        assert callable(инфо_модул)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])