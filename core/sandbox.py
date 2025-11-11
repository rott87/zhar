"""
Sandbox система за сигурност и капсулиране

Изолира опасни функции и поддържа --safe и --trusted режими.
"""

from enum import Enum
from typing import Set, Optional, Dict, Any
import sys

class ExecutionMode(Enum):
    """Режим на изпълнение"""
    SAFE = "safe"  # Safe режим - само безопасни операции
    TRUSTED = "trusted"  # Trusted режим - всички операции са разрешени
    SANDBOX = "sandbox"  # Sandbox режим - ограничени разрешения

class Permission(Enum):
    """Разрешение за операция"""
    ПАМЕТ = "памет"
    ИЗПЪЛНЕНИЕ = "изпълнение"
    ЗАПИСВАНЕ = "записване"
    ЧЕТЕНЕ = "четене"
    МРЕЖА = "мрежа"
    СИСТЕМА = "система"
    КРИПТОГРАФИЯ = "криптография"

class PermissionsContext:
    """Контекст за разрешения"""
    
    def __init__(self, mode: ExecutionMode):
        self.mode = mode
        self.allowed: Set[Permission] = set()
        self.denied: Set[Permission] = set()
        
        # Инициализация според режима
        if mode == ExecutionMode.TRUSTED:
            # Trusted режим - всички разрешения
            self.allowed = set(Permission)
        elif mode == ExecutionMode.SAFE:
            # Safe режим - само безопасни операции
            self.allowed = {Permission.ЧЕТЕНЕ}
        elif mode == ExecutionMode.SANDBOX:
            # Sandbox режим - ограничени разрешения
            self.allowed = {Permission.ЧЕТЕНЕ, Permission.ПАМЕТ}
    
    def има_разрешение(self, permission: Permission) -> bool:
        """Проверява дали има разрешение"""
        if permission in self.denied:
            return False
        
        if self.mode == ExecutionMode.TRUSTED:
            return True
        
        if self.mode == ExecutionMode.SAFE:
            # Safe режим - само безопасни операции
            return permission == Permission.ЧЕТЕНЕ
        
        # Sandbox режим
        return permission in self.allowed
    
    def има_разрешение_име(self, име: str) -> bool:
        """Проверява дали има разрешение по име"""
        try:
            permission = Permission(име)
            return self.има_разрешение(permission)
        except ValueError:
            return False
    
    def добави_разрешение(self, permission: Permission):
        """Добавя разрешение"""
        self.allowed.add(permission)
        self.denied.discard(permission)
    
    def премахни_разрешение(self, permission: Permission):
        """Премахва разрешение"""
        self.allowed.discard(permission)
        self.denied.add(permission)

class SandboxManager:
    """Мениджър за sandbox режим"""
    
    def __init__(self, mode: ExecutionMode = ExecutionMode.SAFE):
        self.context = PermissionsContext(mode)
        self.dangerous_functions: Dict[str, Permission] = {
            "system.exec": Permission.ИЗПЪЛНЕНИЕ,
            "system.изпълни": Permission.ИЗПЪЛНЕНИЕ,
            "fs.write": Permission.ЗАПИСВАНЕ,
            "fs.запиши": Permission.ЗАПИСВАНЕ,
            "fs.запиши_файл": Permission.ЗАПИСВАНЕ,
            "io.запиши_файл": Permission.ЗАПИСВАНЕ,
            "net.http_get": Permission.МРЕЖА,
            "net.http_post": Permission.МРЕЖА,
            "net.socket": Permission.МРЕЖА,
            "crypto.sign": Permission.КРИПТОГРАФИЯ,
            "crypto.verify": Permission.КРИПТОГРАФИЯ,
        }
    
    def провери_функция(self, function_name: str) -> bool:
        """Проверява дали функцията е разрешена"""
        if function_name in self.dangerous_functions:
            permission = self.dangerous_functions[function_name]
            return self.context.има_разрешение(permission)
        return True  # Неопасни функции са винаги разрешени
    
    def провери_разрешение(self, permission_name: str) -> bool:
        """Проверява дали има разрешение"""
        return self.context.има_разрешение_име(permission_name)
    
    def добави_разрешение(self, permission_name: str):
        """Добавя разрешение"""
        try:
            permission = Permission(permission_name)
            self.context.добави_разрешение(permission)
        except ValueError:
            pass
    
    def премахни_разрешение(self, permission_name: str):
        """Премахва разрешение"""
        try:
            permission = Permission(permission_name)
            self.context.премахни_разрешение(permission)
        except ValueError:
            pass
    
    def режим(self) -> ExecutionMode:
        """Връща текущия режим"""
        return self.context.mode

# Глобален sandbox мениджър
_global_sandbox: Optional[SandboxManager] = None

def инициализирай_sandbox(mode: ExecutionMode = ExecutionMode.SAFE):
    """Инициализира глобален sandbox мениджър"""
    global _global_sandbox
    _global_sandbox = SandboxManager(mode)

def провери_функция(function_name: str) -> bool:
    """Проверява дали функцията е разрешена"""
    global _global_sandbox
    if _global_sandbox is None:
        # По подразбиране safe режим
        инициализирай_sandbox(ExecutionMode.SAFE)
    return _global_sandbox.провери_функция(function_name)

def провери_разрешение(permission_name: str) -> bool:
    """Проверява дали има разрешение"""
    global _global_sandbox
    if _global_sandbox is None:
        инициализирай_sandbox(ExecutionMode.SAFE)
    return _global_sandbox.провери_разрешение(permission_name)

def парсирай_режим(аргументи: list) -> ExecutionMode:
    """Парсира режим от командни аргументи"""
    if "--trusted" in аргументи:
        return ExecutionMode.TRUSTED
    elif "--safe" in аргументи:
        return ExecutionMode.SAFE
    elif "--sandbox" in аргументи:
        return ExecutionMode.SANDBOX
    else:
        # По подразбиране safe режим
        return ExecutionMode.SAFE

