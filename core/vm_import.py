"""
VM import integration for std loader.

Integrates std loader with VM for import statements.
"""
from __future__ import annotations

from typing import Any, Dict

try:
    from .std_loader_v1 import get_std_loader_v1 as get_std_loader
except ImportError:
    from .std_loader import get_std_loader
from .vm import VM


def vm_import(vm: VM, module_name: str) -> Dict[str, Any]:
    """
    Import module in VM context.
    
    Supports std/... paths without workarounds.
    
    Args:
        vm: VM instance
        module_name: Module name to import (e.g., "std/math", "std/io")
        
    Returns:
        Module exports dictionary
    """
    # Normalize module name (remove quotes if present)
    if module_name.startswith('"') and module_name.endswith('"'):
        module_name = module_name[1:-1]
    elif module_name.startswith("'") and module_name.endswith("'"):
        module_name = module_name[1:-1]
    
    # Get std loader
    loader = get_std_loader()
    
    # Load module using std loader (handles std/... paths)
    try:
        module_exports = loader.load_module(module_name)
    except FileNotFoundError:
        # If module not found, try to load from std/ prefix
        if module_name.startswith("std/"):
            # Remove std/ prefix and try again
            module_name_no_prefix = module_name[4:]
            try:
                module_exports = loader.load_module(module_name_no_prefix)
            except FileNotFoundError:
                # If still not found, raise original error
                raise FileNotFoundError(
                    f"Module '{module_name}' not found in std, zharlibs, or zpm vendor"
                )
        else:
            raise
    
    # Add to VM builtins (accessible globally)
    if not hasattr(vm, 'builtins'):
        vm.builtins = {}
    
    # Extract module base name (e.g., "math" from "std/math")
    module_base = module_name.split("/")[-1]
    
    # Add module to VM builtins
    vm.builtins[module_base] = module_exports
    
    # Also add individual exports to builtins
    for key, value in module_exports.items():
        if not key.startswith("_"):  # Only export public symbols
            vm.builtins[key] = value
    
    return module_exports


# Register import function in VM
def register_import_in_vm(vm: VM):
    """Register import function in VM builtins."""
    # Register in builtins (not globals) for global access
    if not hasattr(vm, 'builtins'):
        vm.builtins = {}
    vm.builtins['импортирай'] = lambda name: vm_import(vm, name)
    vm.builtins['import'] = lambda name: vm_import(vm, name)

