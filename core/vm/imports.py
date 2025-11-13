"""Импорт система за VM."""

import logging
from typing import Any

vm_logger = logging.getLogger("zhar.vm.imports")


class VMImports:
    """Импорт система за VM.
    
    Управлява:
    - Регистрация на импорт функции
    - Модулна система интеграция
    """
    
    def __init__(self, vm: Any):
        """Инициализира импорт системата.
        
        Args:
            vm: Референция към VM инстанция
        """
        self.vm = vm
        self._register_imports()
    
    def _register_imports(self) -> None:
        """Регистрира импорт функции в VM."""
        try:
            from ..vm_import import register_import_in_vm
            register_import_in_vm(self.vm)
        except ImportError:
            # Fallback if vm_import not available
            vm_logger.debug("vm_import не е наличен - използва се fallback")
            pass
    
    def register_builtin_imports(self, builtins: dict[str, Any]) -> None:
        """Регистрира импорт builtin функции.
        
        Args:
            builtins: Речник с builtin функции
        """
        try:
            from ..modules import импортирай, инфо_модул, модули, презареди
            
            builtins.update(
                {
                    "импортирай": lambda name: импортирай(name, self.vm),
                    "презареди": lambda name: презареди(name, self.vm),
                    "модули": модули,
                    "инфо_модул": инфо_модул,
                }
            )
        except ImportError:
            vm_logger.debug("modules не е наличен - импорт функции не са регистрирани")

