"""ЖАР 1.8 - Стабилизирана bridge система
Унифициран интерфейс и error handling за всички bridges.
"""

import logging
import re
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Protocol

from ..exceptions import ZharBridgeError, ZharSecurityError, ZharTimeoutError


@dataclass
class BridgeConfig:
    """Конфигурация за bridge."""

    timeout: float = 5.0
    safe_mode: bool = True
    max_memory_mb: int = 128
    max_calls_per_second: int = 100
    allowed_modules: list[str] | None = None
    denied_modules: list[str] | None = None
    sandbox_enabled: bool = True

    def __post_init__(self):
        if self.allowed_modules is None:
            self.allowed_modules = []
        if self.denied_modules is None:
            self.denied_modules = []


class BridgeProtocol(Protocol):
    """Протокол за всички bridges."""

    def call(self, name: str, args: list[Any]) -> Any:
        """Извиква функция/метод в външния език."""
        ...

    def import_module(self, module_name: str) -> Any:
        """Импортира модул."""
        ...

    def eval_code(self, code: str) -> Any:
        """Изпълнява код."""
        ...

    def is_available(self) -> bool:
        """Проверява дали bridge-а е наличен."""
        ...

    def cleanup(self):
        """Почиства ресурсите."""
        ...


class BaseBridge(ABC):
    """Базов клас за всички bridges."""

    def __init__(self, config: BridgeConfig | None = None):
        self.config = config or BridgeConfig()
        self.logger = logging.getLogger(f"zhar.bridge.{self.name}")
        self.is_initialized = False
        self.call_count = 0
        self.last_call_time = 0.0
        self.imported_modules: dict[str, Any] = {}
        self._lock = threading.Lock()

    @property
    @abstractmethod
    def name(self) -> str:
        """Име на bridge-а."""
        pass

    @abstractmethod
    def _initialize(self) -> bool:
        """Инициализира bridge-а."""
        pass

    @abstractmethod
    def _call_impl(self, name: str, args: list[Any]) -> Any:
        """Имплементация на извикването."""
        pass

    @abstractmethod
    def _import_impl(self, module_name: str) -> Any:
        """Имплементация на импортирането."""
        pass

    def initialize(self) -> bool:
        """Публичен метод за инициализация."""
        if self.is_initialized:
            return True

        try:
            with self._lock:
                if not self.is_initialized:
                    result = self._initialize()
                    self.is_initialized = result
                    if result:
                        self.logger.info(f"Bridge {self.name} initialized successfully")
                    else:
                        self.logger.error(f"Failed to initialize bridge {self.name}")
                    return result
                return True
        except Exception as e:
            self.logger.error(f"Error initializing bridge {self.name}: {e}")
            raise ZharBridgeError(
                f"Неуспешна инициализация на {self.name} bridge", bridge_type=self.name
            )

    def _check_rate_limit(self):
        """Проверява rate limiting."""
        current_time = time.time()

        if current_time - self.last_call_time < 1.0:
            if self.call_count >= self.config.max_calls_per_second:
                raise ZharBridgeError(
                    f"Твърде много извиквания за {self.name} bridge: {self.call_count}/s",
                    bridge_type=self.name,
                )
        else:
            self.call_count = 0
            self.last_call_time = current_time

        self.call_count += 1

    def _check_security(self, module_name: str | None = None, function_name: str | None = None):
        """Проверява сигурносни ограничения."""
        if not self.config.safe_mode:
            return

        if module_name:
            # Проверка за забранени модули
            if self.config.denied_modules and module_name in self.config.denied_modules:
                raise ZharSecurityError(
                    f"Модулът '{module_name}' е забранен за {self.name} bridge"
                )

            # Проверка за позволени модули (ако има white list)
            if (
                self.config.allowed_modules
                and module_name not in self.config.allowed_modules
            ):
                raise ZharSecurityError(
                    f"Модулът '{module_name}' не е в позволените за {self.name} bridge"
                )

        if function_name:
            # Проверка за опасни функции
            dangerous_patterns = [
                r"eval",
                r"exec",
                r"compile",
                r"open",
                r"file",
                r"input",
                r"__import__",
                r"getattr",
                r"setattr",
                r"delattr",
            ]
            for pattern in dangerous_patterns:
                if re.search(pattern, function_name, re.IGNORECASE):
                    raise ZharSecurityError(
                        f"Функцията '{function_name}' е потенциално опасна"
                    )

    def call(self, name: str, args: list[Any] | None = None) -> Any:
        """Извиква функция с timeout и error handling."""
        if not self.initialize():
            raise ZharBridgeError(
                f"Bridge {self.name} не е инициализиран", bridge_type=self.name
            )

        args = args or []

        try:
            self._check_rate_limit()
            self._check_security(function_name=name)

            # Изпълнява с timeout
            result = self._execute_with_timeout(
                lambda: self._call_impl(name, args), self.config.timeout
            )

            self.logger.debug(
                f"Called {name} with {len(args)} args, result: {type(result)}"
            )
            return result

        except ZharBridgeError:
            raise
        except ZharSecurityError:
            raise
        except Exception as e:
            self.logger.error(f"Error in {self.name} call '{name}': {e}")
            raise ZharBridgeError(
                f"Грешка при извикване на '{name}' в {self.name}: {e}",
                bridge_type=self.name,
            )

    def import_module(self, module_name: str) -> Any:
        """Импортира модул с проверки."""
        if not self.initialize():
            raise ZharBridgeError(
                f"Bridge {self.name} не е инициализиран", bridge_type=self.name
            )

        # Провери кеша
        if module_name in self.imported_modules:
            return self.imported_modules[module_name]

        try:
            self._check_rate_limit()
            self._check_security(module_name=module_name)

            module = self._execute_with_timeout(
                lambda: self._import_impl(module_name), self.config.timeout
            )

            # Кеширай модула
            self.imported_modules[module_name] = module
            self.logger.debug(f"Imported module {module_name}")
            return module

        except ZharBridgeError:
            raise
        except ZharSecurityError:
            raise
        except Exception as e:
            self.logger.error(f"Error importing {module_name} in {self.name}: {e}")
            raise ZharBridgeError(
                f"Неуспешен импорт на '{module_name}' в {self.name}: {e}",
                bridge_type=self.name,
            )

    def _execute_with_timeout(self, func, timeout: float) -> Any:
        """Изпълнява функция с timeout."""
        result = [None]
        exception: list[Exception | None] = [None]

        def target():
            try:
                result[0] = func()
            except Exception as e:
                exception[0] = e

        thread = threading.Thread(target=target, daemon=True)
        thread.start()
        thread.join(timeout)

        if thread.is_alive():
            # Timeout - не можем да убием thread-а, но можем да се откажем от резултата
            raise ZharTimeoutError(
                f"Timeout при извикване в {self.name} bridge ({timeout}s)",
                timeout=timeout,
            )

        # Проверка за exception и raise само ако не е None
        if exception[0] is not None:
            exc = exception[0]
            # Type annotation вече гарантира че exc не е None
            raise exc

        return result[0]

    def is_available(self) -> bool:
        """Проверява наличността на bridge-а."""
        try:
            return self.initialize()
        except Exception:
            return False

    def cleanup(self):
        """Почиства ресурсите."""
        with self._lock:
            self.imported_modules.clear()
            self.is_initialized = False
            self.logger.debug(f"Bridge {self.name} cleaned up")

    def get_stats(self) -> dict[str, Any]:
        """Връща статистики за bridge-а."""
        return {
            "name": self.name,
            "initialized": self.is_initialized,
            "call_count": self.call_count,
            "imported_modules": list(self.imported_modules.keys()),
            "config": {
                "timeout": self.config.timeout,
                "safe_mode": self.config.safe_mode,
                "max_calls_per_second": self.config.max_calls_per_second,
            },
        }


class BridgeManager:
    """Управлява всички bridges."""

    def __init__(self):
        self.bridges: dict[str, BaseBridge] = {}
        self.default_config = BridgeConfig()
        self.logger = logging.getLogger("zhar.bridge.manager")

    def register_bridge(self, bridge: BaseBridge):
        """Регистрира нов bridge."""
        self.bridges[bridge.name] = bridge
        self.logger.info(f"Registered bridge: {bridge.name}")

    def get_bridge(self, name: str) -> BaseBridge | None:
        """Връща bridge по име."""
        return self.bridges.get(name)

    def list_available_bridges(self) -> list[str]:
        """Списък с налични bridges."""
        return [name for name, bridge in self.bridges.items() if bridge.is_available()]

    def call_bridge(
        self, bridge_name: str, function_name: str, args: list[Any] | None = None
    ) -> Any:
        """Извиква функция в определен bridge."""
        bridge = self.get_bridge(bridge_name)
        if not bridge:
            raise ZharBridgeError(
                f"Bridge '{bridge_name}' не е намерен", bridge_type=bridge_name
            )

        return bridge.call(function_name, args or [])

    def cleanup_all(self):
        """Почиства всички bridges."""
        for bridge in self.bridges.values():
            try:
                bridge.cleanup()
            except Exception as e:
                self.logger.error(f"Error cleaning up bridge {bridge.name}: {e}")

    def get_all_stats(self) -> dict[str, dict[str, Any]]:
        """Връща статистики за всички bridges."""
        return {name: bridge.get_stats() for name, bridge in self.bridges.items()}


# Глобален мениджър на bridges
bridge_manager = BridgeManager()
