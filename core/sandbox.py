"""
Sandbox система за сигурност и капсулиране

Изолира опасни функции и поддържа capability-based imports.
По подразбиране е в строг sandbox режим (без файлов достъп/мрежа).
Capabilities се подават експлицитно.
"""

from enum import Enum
from typing import Set, Optional, Dict, Any, List
import sys
import os


class ExecutionMode(Enum):
    """Режим на изпълнение"""

    SAFE = "safe"  # Safe режим - само безопасни операции
    TRUSTED = "trusted"  # Trusted режим - всички операции са разрешени
    SANDBOX = "sandbox"  # Sandbox режим - ограничени разрешения (по подразбиране)


class Permission(Enum):
    """Разрешение за операция (capability)"""

    ПАМЕТ = "памет"
    ИЗПЪЛНЕНИЕ = "изпълнение"
    ЗАПИСВАНЕ = "записване"
    ЧЕТЕНЕ = "четене"
    МРЕЖА = "мрежа"
    СИСТЕМА = "система"
    КРИПТОГРАФИЯ = "криптография"
    ИМПОРТ = "импорт"  # Capability за импортиране на модули


class PermissionsContext:
    """Контекст за разрешения (capabilities)"""

    def __init__(
        self,
        mode: ExecutionMode,
        explicit_capabilities: Optional[List[Permission]] = None,
    ):
        self.mode = mode
        self.allowed: Set[Permission] = set()
        self.denied: Set[Permission] = set()
        self.explicit_capabilities: List[Permission] = explicit_capabilities or []

        # Инициализация според режима
        if mode == ExecutionMode.TRUSTED:
            # Trusted режим - всички разрешения
            self.allowed = set(Permission)
        elif mode == ExecutionMode.SAFE:
            # Safe режим - само безопасни операции (без файлове/мрежа)
            self.allowed = {Permission.ПАМЕТ}  # Само памет
        elif mode == ExecutionMode.SANDBOX:
            # Sandbox режим - по подразбиране БЕЗ файлов достъп/мрежа
            # Само памет и основни операции
            self.allowed = {Permission.ПАМЕТ}

        # Добави експлицитни capabilities
        if explicit_capabilities:
            for cap in explicit_capabilities:
                self.allowed.add(cap)
                self.denied.discard(cap)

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
    """Мениджър за sandbox режим - строг gate за VM init"""

    def __init__(
        self,
        mode: ExecutionMode = ExecutionMode.SANDBOX,
        explicit_capabilities: Optional[List[Permission]] = None,
    ):
        """
        Инициализира sandbox мениджър.

        Args:
            mode: Режим на изпълнение (по подразбиране SANDBOX)
            explicit_capabilities: Експлицитни capabilities за разрешаване
        """
        self.context = PermissionsContext(mode, explicit_capabilities)
        self.dangerous_functions: Dict[str, Permission] = {
            # System operations
            "system.exec": Permission.ИЗПЪЛНЕНИЕ,
            "system.изпълни": Permission.ИЗПЪЛНЕНИЕ,
            "os.system": Permission.СИСТЕМА,
            "os.exec": Permission.СИСТЕМА,
            "subprocess": Permission.СИСТЕМА,
            # File operations
            "fs.write": Permission.ЗАПИСВАНЕ,
            "fs.запиши": Permission.ЗАПИСВАНЕ,
            "fs.запиши_файл": Permission.ЗАПИСВАНЕ,
            "fs.read": Permission.ЧЕТЕНЕ,
            "fs.прочети": Permission.ЧЕТЕНЕ,
            "io.запиши_файл": Permission.ЗАПИСВАНЕ,
            "io.прочети_файл": Permission.ЧЕТЕНЕ,
            "open": Permission.ЧЕТЕНЕ,  # Може да бъде и записване
            # Network operations
            "net.http_get": Permission.МРЕЖА,
            "net.http_post": Permission.МРЕЖА,
            "net.socket": Permission.МРЕЖА,
            "urllib": Permission.МРЕЖА,
            "requests": Permission.МРЕЖА,
            "socket": Permission.МРЕЖА,
            # Crypto operations
            "crypto.sign": Permission.КРИПТОГРАФИЯ,
            "crypto.verify": Permission.КРИПТОГРАФИЯ,
            # Import operations
            "импортирай": Permission.ИМПОРТ,
            "__import__": Permission.ИМПОРТ,
        }

        # Модули, които изискват специфични capabilities
        self.module_capabilities: Dict[str, List[Permission]] = {
            "os": [Permission.СИСТЕМА],
            "sys": [Permission.СИСТЕМА],
            "subprocess": [Permission.СИСТЕМА],
            "socket": [Permission.МРЕЖА],
            "urllib": [Permission.МРЕЖА],
            "requests": [Permission.МРЕЖА],
            "http": [Permission.МРЕЖА],
            "crypto": [Permission.КРИПТОГРАФИЯ],
            "hashlib": [Permission.КРИПТОГРАФИЯ],
        }

    def провери_функция(self, function_name: str) -> bool:
        """Проверява дали функцията е разрешена (строга проверка)"""
        if function_name in self.dangerous_functions:
            permission = self.dangerous_functions[function_name]
            if not self.context.има_разрешение(permission):
                return False
        return True  # Неопасни функции са винаги разрешени

    def провери_импорт(self, module_name: str) -> bool:
        """Проверява дали модулът може да бъде импортиран (capability-based)"""
        # Проверка за capability за импортиране
        if not self.context.има_разрешение(Permission.ИМПОРТ):
            return False

        # Проверка за специфични модулни capabilities
        if module_name in self.module_capabilities:
            required_caps = self.module_capabilities[module_name]
            for cap in required_caps:
                if not self.context.има_разрешение(cap):
                    return False

        return True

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


def инициализирай_sandbox(
    mode: ExecutionMode = ExecutionMode.SANDBOX,
    explicit_capabilities: Optional[List[Permission]] = None,
):
    """
    Инициализира глобален sandbox мениджър.

    По подразбиране е в SANDBOX режим (без файлов достъп/мрежа).
    Capabilities се подават експлицитно.

    Args:
        mode: Режим на изпълнение (по подразбиране SANDBOX)
        explicit_capabilities: Експлицитни capabilities
    """
    global _global_sandbox
    _global_sandbox = SandboxManager(mode, explicit_capabilities)


def провери_импорт(module_name: str) -> bool:
    """Проверява дали модулът може да бъде импортиран (capability-based)"""
    global _global_sandbox
    if _global_sandbox is None:
        # По подразбиране sandbox режим
        инициализирай_sandbox(ExecutionMode.SANDBOX)
    assert _global_sandbox is not None  # След инициализация винаги е non-None
    return _global_sandbox.провери_импорт(module_name)


def провери_функция(function_name: str) -> bool:
    """Проверява дали функцията е разрешена"""
    global _global_sandbox
    if _global_sandbox is None:
        # По подразбиране sandbox режим
        инициализирай_sandbox(ExecutionMode.SANDBOX)
    assert _global_sandbox is not None  # След инициализация винаги е non-None
    return _global_sandbox.провери_функция(function_name)


def провери_разрешение(permission_name: str) -> bool:
    """Проверява дали има разрешение"""
    global _global_sandbox
    if _global_sandbox is None:
        инициализирай_sandbox(ExecutionMode.SAFE)
    assert _global_sandbox is not None  # След инициализация винаги е non-None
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
        # По подразбиране sandbox режим (строг)
        return ExecutionMode.SANDBOX


def парсирай_capabilities(аргументи: list) -> List[Permission]:
    """Парсира explicit capabilities от командни аргументи"""
    capabilities = []
    i = 0
    while i < len(аргументи):
        if аргументи[i] == "--capability" or аргументи[i] == "--cap":
            if i + 1 < len(аргументи):
                try:
                    cap = Permission(аргументи[i + 1])
                    capabilities.append(cap)
                    i += 2
                    continue
                except ValueError:
                    pass
        i += 1
    return capabilities
