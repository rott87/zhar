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
    
    Args:
        vm: VM instance
        module_name: Module name to import
        
    Returns:
        Module exports dictionary
    """
    # Get std loader
    loader = get_std_loader()
    
    # Load module
    module_exports = loader.load_module(module_name)
    
    # Add to VM globals
    if not hasattr(vm, 'globals'):
        vm.globals = {}
    
    # Add module to VM globals
    vm.globals[module_name] = module_exports
    
    # Also add individual exports
    for key, value in module_exports.items():
        vm.globals[key] = value
    
    return module_exports


# Register import function in VM
def register_import_in_vm(vm: VM):
    """Register import function in VM."""
    vm.globals['импортирай'] = lambda name: vm_import(vm, name)
    vm.globals['import'] = lambda name: vm_import(vm, name)

