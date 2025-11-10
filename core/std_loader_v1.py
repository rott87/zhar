"""
Standard library loader v1 with deterministic loader order.

Loader order: cwd → std → zharlibs
Caching of resolved paths and smoke tests.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .modules import ModuleLoader
from .runtime.loader import StdLoader as RuntimeStdLoader


class StdLoaderV1:
    """
    Enhanced standard library loader v1 with deterministic loader order.
    
    Loader order:
    1. cwd (current working directory)
    2. std (standard library)
    3. zharlibs (vendored dependencies)
    
    Features:
    - Deterministic loader order
    - Caching of resolved paths
    - Smoke tests
    """
    
    def __init__(self, std_path: Optional[Path] = None, zharlibs_path: Optional[Path] = None, root_path: Optional[Path] = None):
        """Initialize std loader v1."""
        # Find paths automatically if not provided
        if std_path is None:
            std_path = self._find_std_path()
        if zharlibs_path is None:
            zharlibs_path = self._find_zharlibs_path()
        if root_path is None:
            root_path = Path.cwd()
        
        self.std_path = std_path
        self.zharlibs_path = zharlibs_path
        self.root_path = root_path
        self.cwd_path = Path.cwd()
        
        # Cache for resolved paths
        self._path_cache: Dict[str, Optional[Path]] = {}
        
        # Initialize loaders
        self.runtime_loader = RuntimeStdLoader(self.std_path) if self.std_path else None
        self.module_loader = ModuleLoader()
        
        # Cache for loaded modules
        self.cache: Dict[str, Any] = {}
    
    def _find_std_path(self) -> Optional[Path]:
        """Find standard library path."""
        possible_paths = [
            Path(__file__).parent.parent / "std",
            Path.cwd() / "std",
            Path.home() / ".zhar" / "std",
            Path("/usr/local/lib/zhar/std"),
        ]
        
        for path in possible_paths:
            if path.exists() and path.is_dir():
                return path
        
        return None
    
    def _find_zharlibs_path(self) -> Optional[Path]:
        """Find zharlibs path."""
        possible_paths = [
            Path(__file__).parent.parent / "zharlibs",
            Path.cwd() / "zharlibs",
            Path.home() / ".zhar" / "zharlibs",
        ]
        
        for path in possible_paths:
            if path.exists() and path.is_dir():
                return path
        
        return None
    
    def _resolve_module_path(self, name: str) -> Optional[Path]:
        """
        Resolve module path using deterministic loader order.
        
        Order: cwd → std → zharlibs → zpm vendor
        
        Args:
            name: Module name
            
        Returns:
            Resolved path or None if not found
        """
        # Check cache
        if name in self._path_cache:
            return self._path_cache[name]
        
        # Try cwd first
        cwd_path = self._find_module_in_path(self.cwd_path, name)
        if cwd_path:
            self._path_cache[name] = cwd_path
            return cwd_path
        
        # Try std (standard library)
        if self.std_path:
            std_path = self._find_module_in_path(self.std_path, name)
            if std_path:
                self._path_cache[name] = std_path
                return std_path
        
        # Try zharlibs (vendor packages)
        if self.zharlibs_path:
            zharlibs_path = self._find_module_in_path(self.zharlibs_path, name)
            if zharlibs_path:
                self._path_cache[name] = zharlibs_path
                return zharlibs_path
        
        # Try zpm vendor cache
        zpm_vendor_path = self.root_path / ".zpm" / "vendor"
        if zpm_vendor_path.exists():
            zpm_vendor_module = self._find_module_in_path(zpm_vendor_path, name)
            if zpm_vendor_module:
                self._path_cache[name] = zpm_vendor_module
                return zpm_vendor_module
        
        # Not found
        self._path_cache[name] = None
        return None
    
    def _find_module_in_path(self, base_path: Path, name: str) -> Optional[Path]:
        """Find module in specific path."""
        # Try direct file
        direct = base_path / f"{name}.zhar"
        if direct.exists():
            return direct
        
        # Try nested module
        nested = base_path / name / "модул.zhar"
        if nested.exists():
            return nested
        
        # Try index.zhar
        idx = base_path / name / "index.zhar"
        if idx.exists():
            return idx
        
        return None
    
    def load_module(self, name: str) -> Dict[str, Any]:
        """
        Load module using deterministic loader order.
        
        Args:
            name: Module name
            
        Returns:
            Module exports dictionary
            
        Raises:
            FileNotFoundError: If module not found
        """
        # Check cache
        if name in self.cache:
            return self.cache[name]
        
        # Resolve path
        module_path = self._resolve_module_path(name)
        if not module_path:
            raise FileNotFoundError(
                f"Module '{name}' not found in cwd, std, or zharlibs"
            )
        
        # Load module
        try:
            source = module_path.read_text(encoding="utf-8")
            
            # Compile and execute module
            from .lexer import Lexer
            from .parser import Parser
            from .compiler import compile_to_vm
            from .convert import convert_to_vm_tuple
            from .vm import VM
            
            lexer = Lexer(source)
            parser = Parser(lexer.tokenize())
            prog = parser.parse()
            tuple_ast = convert_to_vm_tuple(prog)
            bytecode = compile_to_vm(tuple_ast)
            vm = VM()
            
            module_exports = vm.run_module(bytecode)
            
            # Cache module
            self.cache[name] = module_exports
            return module_exports
        except Exception as e:
            raise FileNotFoundError(
                f"Failed to load module '{name}': {e}"
            ) from e
    
    def import_module(self, name: str) -> Dict[str, Any]:
        """
        Import module (alias for load_module).
        
        Args:
            name: Module name
            
        Returns:
            Module exports dictionary
        """
        return self.load_module(name)
    
    def list_modules(self) -> list[str]:
        """
        List available modules in all search paths.
        
        Returns:
            List of module names
        """
        modules = set()
        
        # List from cwd
        if self.cwd_path.exists():
            modules.update(self._list_modules_in_path(self.cwd_path))
        
        # List from std
        if self.std_path and self.std_path.exists():
            modules.update(self._list_modules_in_path(self.std_path))
        
        # List from zharlibs
        if self.zharlibs_path and self.zharlibs_path.exists():
            modules.update(self._list_modules_in_path(self.zharlibs_path))
        
        return sorted(modules)
    
    def _list_modules_in_path(self, path: Path) -> list[str]:
        """List modules in specific path."""
        modules = []
        
        # Find .zhar files
        for file_path in path.rglob("*.zhar"):
            # Get relative path
            rel_path = file_path.relative_to(path)
            # Remove extension
            module_name = str(rel_path.with_suffix("")).replace("/", ".")
            modules.append(module_name)
        
        return modules
    
    def clear_cache(self):
        """Clear path and module cache."""
        self._path_cache.clear()
        self.cache.clear()
    
    def get_loader_order(self) -> list[str]:
        """
        Get loader order.
        
        Returns:
            List of loader paths in order
        """
        order = []
        if self.cwd_path:
            order.append(f"cwd: {self.cwd_path}")
        if self.std_path:
            order.append(f"std: {self.std_path}")
        if self.zharlibs_path:
            order.append(f"zharlibs: {self.zharlibs_path}")
        return order


# Global std loader v1 instance
_std_loader_v1: Optional[StdLoaderV1] = None


def get_std_loader_v1() -> StdLoaderV1:
    """Get global std loader v1 instance."""
    global _std_loader_v1
    if _std_loader_v1 is None:
        _std_loader_v1 = StdLoaderV1()
    return _std_loader_v1


def import_std_module_v1(name: str) -> Dict[str, Any]:
    """
    Import standard library module using v1 loader.
    
    Args:
        name: Module name
        
    Returns:
        Module exports dictionary
    """
    return get_std_loader_v1().import_module(name)

