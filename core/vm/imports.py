"""Импорт система за VM с capability-based imports."""

import logging
from typing import Any

vm_logger = logging.getLogger("zhar.vm.imports")


class VMImports:
    """Импорт система за VM с capability-based imports.
    
    Управлява:
    - Регистрация на импорт функции
    - Модулна система интеграция
    - Capability-based импорт проверки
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
    
    def _safe_import(self, module_name: str) -> Any:
        """Безопасен импорт с capability проверка.
        
        Args:
            module_name: Име на модула за импортиране
            
        Returns:
            Импортираният модул
            
        Raises:
            PermissionError: Ако няма capability за импортиране
        """
        from ..sandbox import провери_импорт
        
        # Проверка за capability
        if not провери_импорт(module_name):
            raise PermissionError(
                f"Няма capability за импортиране на модул '{module_name}'. "
                f"Добавете capability 'импорт' и/или специфични capabilities за модула."
            )
        
        # Импортирай модула
        try:
            from ..modules import импортирай
            return импортирай(module_name, self.vm)
        except Exception as e:
            vm_logger.error(f"Грешка при импортиране на '{module_name}': {e}")
            raise
    
    def register_builtin_imports(self, builtins: dict[str, Any]) -> None:
        """Регистрира импорт builtin функции с capability проверки.
        
        Args:
            builtins: Речник с builtin функции
        """
        try:
            from ..modules import инфо_модул, модули, презареди
            
            # Wrapper за импортирай с capability проверка
            def импортирай_с_проверка(name: str) -> Any:
                """Импортира модул с capability проверка."""
                return self._safe_import(name)
            
            builtins.update(
                {
                    "импортирай": импортирай_с_проверка,
                    "презареди": lambda name: презареди(name, self.vm),
                    "модули": модули,
                    "инфо_модул": инфо_модул,
                }
            )
        except ImportError:
            vm_logger.debug("modules не е наличен - импорт функции не са регистрирани")

