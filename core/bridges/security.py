"""ЖАР Bridge Security Profiles v2.1.0.
===================================

Унифицирани security профили за bridge система с preset конфигурации
и детайлна документация за всеки профил.

Security Profile Model:
- strict: Максимална сигурност, минимална функционалност
- sandboxed: Балансирани ограничения със sandboxing
- open: Минимални ограничения за development

Използване:
    from core.bridges.security import SecurityProfile, get_profile, apply_profile

    config = get_profile("strict")
    bridge = PythonBridge(config)
"""

import logging
import os
from dataclasses import dataclass
from enum import Enum
from typing import Any

from .base import BridgeConfig

logger = logging.getLogger("zhar.bridges.security")


class SecurityLevel(Enum):
    """Нива на сигурност за bridges."""

    STRICT = "strict"
    SANDBOXED = "sandboxed"
    OPEN = "open"
    CUSTOM = "custom"


@dataclass
class SecurityProfile:
    """Security профил за bridges с всички настройки."""

    name: str
    level: SecurityLevel
    description: str

    # Timing и resource limits
    timeout: float
    max_memory_mb: int
    max_calls_per_second: int
    max_execution_time: float

    # Module access control
    allowed_modules: list[str]
    denied_modules: list[str]
    allow_stdlib_only: bool

    # Sandboxing options
    sandbox_enabled: bool
    filesystem_access: bool
    network_access: bool
    system_calls_allowed: bool

    # Code execution limits
    eval_allowed: bool
    import_allowed: bool
    exec_allowed: bool
    file_operations_allowed: bool

    # Logging and monitoring
    log_all_calls: bool
    log_denied_operations: bool
    rate_limiting: bool

    def to_bridge_config(self) -> BridgeConfig:
        """Преобразува към BridgeConfig."""
        return BridgeConfig(
            timeout=self.timeout,
            safe_mode=self.level != SecurityLevel.OPEN,
            max_memory_mb=self.max_memory_mb,
            max_calls_per_second=self.max_calls_per_second,
            allowed_modules=self.allowed_modules.copy(),
            denied_modules=self.denied_modules.copy(),
            sandbox_enabled=self.sandbox_enabled,
        )


# =============================================================================
# Предефинирани Security Профили
# =============================================================================

STRICT_PROFILE = SecurityProfile(
    name="strict",
    level=SecurityLevel.STRICT,
    description="Максимална сигурност - само основни математически операции",
    # Минимални timeouts и ресурси
    timeout=2.0,
    max_memory_mb=32,
    max_calls_per_second=10,
    max_execution_time=1.0,
    # Много ограничени модули
    allowed_modules=[
        "math",
        "random",
        "datetime",
        "decimal",
        "fractions",
        "statistics",
        "collections",
        "itertools",
        "operator",
    ],
    denied_modules=[
        "os",
        "sys",
        "subprocess",
        "socket",
        "urllib",
        "requests",
        "pickle",
        "marshal",
        "eval",
        "exec",
        "compile",
        "__import__",
        "open",
        "file",
        "input",
        "raw_input",
        "execfile",
    ],
    allow_stdlib_only=True,
    # Максимален sandboxing
    sandbox_enabled=True,
    filesystem_access=False,
    network_access=False,
    system_calls_allowed=False,
    # Минимални code execution права
    eval_allowed=False,
    import_allowed=False,  # Само predetermined модули
    exec_allowed=False,
    file_operations_allowed=False,
    # Пълно logging за audit
    log_all_calls=True,
    log_denied_operations=True,
    rate_limiting=True,
)

SANDBOXED_PROFILE = SecurityProfile(
    name="sandboxed",
    level=SecurityLevel.SANDBOXED,
    description="Балансиран режим със sandbox - подходящ за production",
    # Умерени ограничения
    timeout=5.0,
    max_memory_mb=128,
    max_calls_per_second=50,
    max_execution_time=3.0,
    # Разширени модули със ограничения
    allowed_modules=[
        "math",
        "random",
        "datetime",
        "decimal",
        "fractions",
        "statistics",
        "collections",
        "itertools",
        "operator",
        "json",
        "csv",
        "base64",
        "hashlib",
        "hmac",
        "numpy",
        "pandas",
        "scipy",
        "matplotlib",
        "sklearn",
    ],
    denied_modules=[
        "os.system",
        "subprocess",
        "socket",
        "urllib.request",
        "pickle",
        "marshal",
        "eval",
        "exec",
        "compile",
        "open",
        "__import__",
        "input",
        "raw_input",
    ],
    allow_stdlib_only=False,
    # Контролиран sandboxing
    sandbox_enabled=True,
    filesystem_access=False,  # Само временни файлове
    network_access=False,  # Блокиран за сигурност
    system_calls_allowed=False,
    # Ограничени code execution права
    eval_allowed=False,
    import_allowed=True,  # Само allowed модули
    exec_allowed=False,
    file_operations_allowed=False,
    # Moderate logging
    log_all_calls=False,
    log_denied_operations=True,
    rate_limiting=True,
)

OPEN_PROFILE = SecurityProfile(
    name="open",
    level=SecurityLevel.OPEN,
    description="Development режим - минимални ограничения (НЕ за production!)",
    # Generous limits за development
    timeout=30.0,
    max_memory_mb=512,
    max_calls_per_second=1000,
    max_execution_time=15.0,
    # Всички модули позволени освен explicit denied
    allowed_modules=[],  # Empty = allow all
    denied_modules=[
        "subprocess.Popen",
        "os.system",  # Само най-опасните
    ],
    allow_stdlib_only=False,
    # Minimal sandboxing
    sandbox_enabled=False,
    filesystem_access=True,
    network_access=True,
    system_calls_allowed=True,
    # Full code execution права
    eval_allowed=True,
    import_allowed=True,
    exec_allowed=True,
    file_operations_allowed=True,
    # Minimal logging за performance
    log_all_calls=False,
    log_denied_operations=False,
    rate_limiting=False,
)

# Registry на всички профили
SECURITY_PROFILES: dict[str, SecurityProfile] = {
    "strict": STRICT_PROFILE,
    "sandboxed": SANDBOXED_PROFILE,
    "open": OPEN_PROFILE,
}


# =============================================================================
# Profile Management Functions
# =============================================================================


def get_profile(name: str) -> SecurityProfile:
    """Получава security профил по име.

    Args:
        name: Име на профила ("strict", "sandboxed", "open")

    Returns:
        SecurityProfile instance

    Raises:
        KeyError: Ако профилът не съществува
    """
    if name not in SECURITY_PROFILES:
        available = list(SECURITY_PROFILES.keys())
        raise KeyError(f"Неизвестен security профил '{name}'. Налични: {available}")

    return SECURITY_PROFILES[name]


def get_default_profile() -> SecurityProfile:
    """Получава default security профил от environment или връща 'strict'.

    Environment Variables:
        ZHAR_SECURITY_PROFILE: strict|sandboxed|open (default: strict)

    Returns:
        SecurityProfile instance
    """
    default_name = os.getenv("ZHAR_SECURITY_PROFILE", "strict").lower()

    try:
        profile = get_profile(default_name)
        logger.info("Използван security профил: %s", default_name)
        return profile
    except KeyError:
        logger.warning(
            "Невалиден ZHAR_SECURITY_PROFILE='%s', използва се 'strict'", default_name
        )
        return get_profile("strict")


def create_custom_profile(
    base_profile: str = "sandboxed", **overrides
) -> SecurityProfile:
    """Създава custom security профил базиран на съществуващ.

    Args:
        base_profile: Базов профил за наследяване
        **overrides: Полета за препокриване

    Returns:
        Нов SecurityProfile с custom настройки
    """
    base = get_profile(base_profile)

    # Копираме всички полета от базовия профил
    custom_data = {
        "name": overrides.get("name", f"custom_{base_profile}"),
        "level": SecurityLevel.CUSTOM,
        "description": overrides.get(
            "description", f"Custom profile based on {base_profile}"
        ),
        "timeout": overrides.get("timeout", base.timeout),
        "max_memory_mb": overrides.get("max_memory_mb", base.max_memory_mb),
        "max_calls_per_second": overrides.get(
            "max_calls_per_second", base.max_calls_per_second
        ),
        "max_execution_time": overrides.get(
            "max_execution_time", base.max_execution_time
        ),
        "allowed_modules": overrides.get(
            "allowed_modules", base.allowed_modules.copy()
        ),
        "denied_modules": overrides.get("denied_modules", base.denied_modules.copy()),
        "allow_stdlib_only": overrides.get("allow_stdlib_only", base.allow_stdlib_only),
        "sandbox_enabled": overrides.get("sandbox_enabled", base.sandbox_enabled),
        "filesystem_access": overrides.get("filesystem_access", base.filesystem_access),
        "network_access": overrides.get("network_access", base.network_access),
        "system_calls_allowed": overrides.get(
            "system_calls_allowed", base.system_calls_allowed
        ),
        "eval_allowed": overrides.get("eval_allowed", base.eval_allowed),
        "import_allowed": overrides.get("import_allowed", base.import_allowed),
        "exec_allowed": overrides.get("exec_allowed", base.exec_allowed),
        "file_operations_allowed": overrides.get(
            "file_operations_allowed", base.file_operations_allowed
        ),
        "log_all_calls": overrides.get("log_all_calls", base.log_all_calls),
        "log_denied_operations": overrides.get(
            "log_denied_operations", base.log_denied_operations
        ),
        "rate_limiting": overrides.get("rate_limiting", base.rate_limiting),
    }

    return SecurityProfile(**custom_data)


def validate_profile(profile: SecurityProfile) -> list[str]:
    """Валидира security профил и връща списък с предупреждения.

    Args:
        profile: SecurityProfile за валидация

    Returns:
        Списък с предупреждения/препоръки
    """
    warnings = []

    # Проверка за production готвност
    if profile.level == SecurityLevel.OPEN:
        warnings.append("⚠️  OPEN профил НЕ е подходящ за production среди!")

    # Проверка за опасни комбинации
    if profile.eval_allowed and profile.sandbox_enabled is False:
        warnings.append("⚠️  eval_allowed=True без sandbox е опасно")

    if profile.network_access and profile.level == SecurityLevel.STRICT:
        warnings.append("⚠️  network_access=True не е съвместим със STRICT профил")

    # Resource limits проверки
    if profile.max_memory_mb > 1024:
        warnings.append(f"⚠️  Много висок memory limit: {profile.max_memory_mb}MB")

    if profile.timeout > 30:
        warnings.append(f"⚠️  Много висок timeout: {profile.timeout}s")

    # Модулни конфликти
    for denied in profile.denied_modules:
        if denied in profile.allowed_modules:
            warnings.append(f"⚠️  Конфликт: '{denied}' е в allowed И denied модули")

    return warnings


def get_profile_documentation() -> dict[str, dict[str, Any]]:
    """Връща пълна документация за всички профили.

    Returns:
        Dict с документация за всеки профил
    """
    docs = {}

    for name, profile in SECURITY_PROFILES.items():
        docs[name] = {
            "description": profile.description,
            "level": profile.level.value,
            "use_cases": _get_use_cases(profile),
            "security_features": _get_security_features(profile),
            "limitations": _get_limitations(profile),
            "warnings": validate_profile(profile),
        }

    return docs


def _get_use_cases(profile: SecurityProfile) -> list[str]:
    """Получава use cases за профил."""
    if profile.level == SecurityLevel.STRICT:
        return [
            "Production системи с максимална сигурност",
            "Public API endpoints",
            "Обработка на недоверени данни",
            "Educational sandboxes",
        ]
    elif profile.level == SecurityLevel.SANDBOXED:
        return [
            "Standard production deployment",
            "ML inference в sandboxed среда",
            "Обработка на semi-trusted код",
            "Automated data processing",
        ]
    elif profile.level == SecurityLevel.OPEN:
        return [
            "Development и testing",
            "Internal tools и scripts",
            "Trusted environments",
            "Debugging и prototyping",
        ]
    else:
        return ["Custom use case"]


def _get_security_features(profile: SecurityProfile) -> list[str]:
    """Получава security features за профил."""
    features = []

    if profile.sandbox_enabled:
        features.append("Process sandboxing активен")
    if not profile.filesystem_access:
        features.append("Filesystem access блокиран")
    if not profile.network_access:
        features.append("Network access блокиран")
    if profile.rate_limiting:
        features.append("Rate limiting активен")
    if profile.log_denied_operations:
        features.append("Security logging активен")

    return features


def _get_limitations(profile: SecurityProfile) -> list[str]:
    """Получава ограничения за профил."""
    limitations = []

    if not profile.eval_allowed:
        limitations.append("Dynamic code execution блокиран")
    if not profile.import_allowed:
        limitations.append("Dynamic imports блокирани")
    if profile.allowed_modules:
        limitations.append(f"Само {len(profile.allowed_modules)} позволени модула")

    limitations.append(f"Memory limit: {profile.max_memory_mb}MB")
    limitations.append(f"Timeout: {profile.timeout}s")
    limitations.append(f"Rate limit: {profile.max_calls_per_second} calls/sec")

    return limitations


# =============================================================================
# Convenience Functions
# =============================================================================


def apply_security_profile(
    bridge_class, profile_name: str | None = None, **custom_overrides
):
    """Decorator за прилагане на security профил върху bridge класове.

    Args:
        bridge_class: Bridge клас за конфигуриране
        profile_name: Име на профил (default: от environment)
        **custom_overrides: Custom настройки

    Returns:
        Конфигуриран bridge клас
    """

    def wrapper(*args, **kwargs):
        profile = get_profile(profile_name) if profile_name else get_default_profile()

        # Apply custom overrides ако има
        if custom_overrides:
            profile = create_custom_profile(profile.name, **custom_overrides)

        # Apply профила като BridgeConfig
        bridge_config = profile.to_bridge_config()
        kwargs['config'] = bridge_config

        logger.info(
            "Bridge %s конфигуриран с %s профил", bridge_class.__name__, profile.name
        )
        return bridge_class(*args, **kwargs)

    return wrapper


# Експорти
__all__ = [
    'OPEN_PROFILE',
    'SANDBOXED_PROFILE',
    'STRICT_PROFILE',
    'SecurityLevel',
    'SecurityProfile',
    'apply_security_profile',
    'create_custom_profile',
    'get_default_profile',
    'get_profile',
    'get_profile_documentation',
    'validate_profile',
]
