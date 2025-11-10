"""
Smoke tests for std loader v1.

Tests deterministic loader order, path caching, and module loading.
"""
import pytest
from pathlib import Path
from core.std_loader_v1 import StdLoaderV1, get_std_loader_v1


@pytest.mark.smoke
class TestStdLoaderV1:
    """Smoke tests for std loader v1."""
    
    def test_loader_initialization(self):
        """Test loader initialization."""
        loader = StdLoaderV1()
        assert loader is not None
        assert loader.cwd_path == Path.cwd()
    
    def test_loader_order(self):
        """Test deterministic loader order."""
        loader = StdLoaderV1()
        order = loader.get_loader_order()
        
        # Should have at least cwd
        assert len(order) > 0
        assert "cwd:" in order[0]
        
        # Order should be: cwd → std → zharlibs
        if len(order) > 1:
            assert "std:" in order[1] or "zharlibs:" in order[1]
    
    def test_path_caching(self):
        """Test path caching."""
        loader = StdLoaderV1()
        
        # Clear cache
        loader.clear_cache()
        
        # Resolve path (should cache)
        path1 = loader._resolve_module_path("nonexistent")
        assert path1 is None
        
        # Resolve again (should use cache)
        path2 = loader._resolve_module_path("nonexistent")
        assert path2 is None
        
        # Cache should contain the result
        assert "nonexistent" in loader._path_cache
    
    def test_module_listing(self):
        """Test module listing."""
        loader = StdLoaderV1()
        modules = loader.list_modules()
        
        # Should return a list
        assert isinstance(modules, list)
    
    def test_cache_clearing(self):
        """Test cache clearing."""
        loader = StdLoaderV1()
        
        # Add something to cache
        loader._path_cache["test"] = None
        loader.cache["test"] = {}
        
        # Clear cache
        loader.clear_cache()
        
        # Cache should be empty
        assert len(loader._path_cache) == 0
        assert len(loader.cache) == 0
    
    def test_global_loader(self):
        """Test global loader instance."""
        loader1 = get_std_loader_v1()
        loader2 = get_std_loader_v1()
        
        # Should be the same instance
        assert loader1 is loader2


@pytest.mark.smoke
class TestStdLoaderV1Integration:
    """Integration tests for std loader v1."""
    
    def test_import_nonexistent_module(self):
        """Test importing nonexistent module."""
        loader = StdLoaderV1()
        
        with pytest.raises(FileNotFoundError):
            loader.import_module("nonexistent_module_xyz")
    
    def test_loader_order_consistency(self):
        """Test loader order is consistent."""
        loader = StdLoaderV1()
        order1 = loader.get_loader_order()
        order2 = loader.get_loader_order()
        
        # Order should be consistent
        assert order1 == order2

