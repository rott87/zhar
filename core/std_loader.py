"""
Standard library loader for ЖАР.

Integrated std loader with import functionality for better DX.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

from .modules import ModuleLoader
from .runtime.loader import StdLoader as RuntimeStdLoader


class StdLoader:
    """
    Enhanced standard library loader with import functionality.
    
    Integrates with VM and CLI for dynamic module loading.
    """
    
    def __init__(self, std_path: Optional[Path] = None):
        """Initialize std loader."""
        if std_path is None:
            # Find std path automatically
            std_path = self._find_std_path()
        
        self.std_path = Path(std_path).resolve() if std_path else None
        self.runtime_loader = RuntimeStdLoader(self.std_path) if self.std_path else None
        self.module_loader = ModuleLoader()
        self.cache: Dict[str, Any] = {}
    
    def _find_std_path(self) -> Optional[Path]:
        """Find standard library path."""
        # Try multiple locations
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
    
    def load_module(self, name: str) -> Dict[str, Any]:
        """
        Load module from standard library.
        
        Args:
            name: Module name (e.g., "math", "io", "async")
            
        Returns:
            Module exports dictionary
            
        Raises:
            FileNotFoundError: If module not found
        """
        # Check cache
        if name in self.cache:
            return self.cache[name]
        
        # Try runtime loader first
        if self.runtime_loader:
            try:
                source = self.runtime_loader.load_source(name)
                # Compile and execute module
                from .lexer import Lexer
                from .parser import Parser
                from .compiler import Compiler
                from .vm import VM
                
                lexer = Lexer(source)
                parser = Parser(lexer.tokenize())
                compiler = Compiler()
                vm = VM()
                
                code = compiler.compile(parser.parse())
                module_exports = vm.run_module(code)
                
                # Cache module
                self.cache[name] = module_exports
                return module_exports
            except FileNotFoundError:
                pass
        
        # Try module loader
        try:
            module_exports = self.module_loader.import_module(name)
            self.cache[name] = module_exports
            return module_exports
        except Exception as e:
            raise FileNotFoundError(
                f"Module '{name}' not found in standard library: {e}"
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
        List available modules in standard library.
        
        Returns:
            List of module names
        """
        if not self.std_path or not self.std_path.exists():
            return []
        
        modules = []
        
        # Find .zhar files
        for path in self.std_path.rglob("*.zhar"):
            # Get relative path
            rel_path = path.relative_to(self.std_path)
            # Remove extension
            module_name = str(rel_path.with_suffix("")).replace("/", ".")
            modules.append(module_name)
        
        return sorted(modules)
    
    def clear_cache(self):
        """Clear module cache."""
        self.cache.clear()


# Global std loader instance
_std_loader: Optional[StdLoader] = None


def get_std_loader() -> StdLoader:
    """Get global std loader instance."""
    global _std_loader
    if _std_loader is None:
        _std_loader = StdLoader()
    return _std_loader


def import_std_module(name: str) -> Dict[str, Any]:
    """
    Import standard library module.
    
    Args:
        name: Module name
        
    Returns:
        Module exports dictionary
    """
    return get_std_loader().import_module(name)

