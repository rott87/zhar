"""Интеграция на Rust Core с ЖАР VM.
===============================

Този модул предоставя интеграционен слой между Python ЖАР VM
и бъдещия високопроизводителен Rust backend.
"""

import logging
import time
from typing import Any, Optional

logger = logging.getLogger(__name__)

# Try to import Rust core
try:
    import zhar_core
    RUST_AVAILABLE = True
except ImportError:
    RUST_AVAILABLE = False


class RustIntegrationStub:
    """Stub клас за Rust интеграция - готов за бъдещо развитие."""

    def __init__(self):
        # Try to import Rust core
        try:
            import zhar_core
            self.rust_available = True
            self._rust_info = {
                "backend": "rust",
                "version": getattr(zhar_core, "__version__", "3.0.0"),
                "optimization": "release",
                "simd": "available" if hasattr(zhar_core, "simd_enabled") else "unknown",
                "status": "Rust core активен",
            }
            logger.info("🦀 ЖАР работи с Rust backend")
        except ImportError:
            self.rust_available = False
            self._rust_info = {
                "backend": "python_fallback",
                "version": "2.1.0",
                "optimization": "development",
                "simd": "none",
                "status": "Rust core не е наличен - използва се Python fallback",
            }
            logger.info("ℹ️ ЖАР работи с Python backend (Rust не е наличен)")
    @property
    def is_available(self) -> bool:
        """Проверява дали Rust backend е наличен."""
        return self.rust_available

    @property
    def rust_info(self) -> dict[str, str]:
        """Връща информация за Rust backend."""
        return self._rust_info

    def benchmark_performance(self, iterations: int = 10000) -> dict[str, float | int | bool | str]:
        """Python benchmark (Rust не е наличен)."""
        start_time = time.time()
        python_sum = 0
        for i in range(iterations):
            python_sum += i * i
            python_sum %= 1000000
        python_time = time.time() - start_time

        return {
            'python_time': python_time,
            'rust_time': 0.0,
            'speedup': 1.0,
            'iterations': iterations,
            'rust_faster': False,
            'note': 'Rust backend не е наличен - само Python benchmark',
        }

    def create_optimized_vm(self, config: dict | None = None) -> dict | None:
        """Fallback към Python VM."""
        logger.warning("⚠️ Rust VM не е наличен, използва се Python fallback")
        return {
            "status": "Python VM (fallback)",
            "backend": "python",
            "rust_available": False,
            "note": "Rust интеграция в процес на разработка",
        }

    def get_memory_usage(self) -> dict[str, Any]:
        """Връща информация за използването на памет."""
        return {
            "backend": "python",
            "status": "active",
            "rust_optimized": False,
            "note": "Python memory management",
        }

    def get_optimization_info(self) -> dict[str, Any]:
        """Връща информация за наличните оптимизации."""
        return {
            "optimizations": [
                "Python bytecode optimization",
                "Instruction caching",
                "Profile-guided optimization",
                "Native kernels (Go/Python)",
            ],
            "status": "python_only",
            "backend": "python",
            "rust_status": "Планиран за v2.2.0",
            "info": self._rust_info,
        }


# Global инстанция - ще се създаде при първо използване
rust_integration: Optional[RustIntegrationStub] = None

def _get_rust_integration() -> RustIntegrationStub:
    """Get or create Rust integration instance."""
    global rust_integration
    if rust_integration is None:
        rust_integration = RustIntegrationStub()
    return rust_integration


def is_rust_available() -> bool:
    """Проверява дали Rust backend е наличен."""
    return _get_rust_integration().is_available


def get_rust_info() -> dict[str, str]:
    """Връща информация за Rust backend."""
    return _get_rust_integration().rust_info


def benchmark_rust_performance(iterations: int = 10000) -> dict[str, float | int | bool | str]:
    """Прави benchmark на Python производителност."""
    return _get_rust_integration().benchmark_performance(iterations)


def create_rust_vm(config: dict | None = None) -> dict | None:
    """Създава Python-базирана VM (fallback)."""
    return _get_rust_integration().create_optimized_vm(config)


def get_optimization_status() -> dict[str, Any]:
    """Връща статус на оптимизациите."""
    return _get_rust_integration().get_optimization_info()


def compile_aot(
    ir_data: bytes,
    target: str = "native",
    optimize: bool = True,
    output_path: str | None = None,
) -> bytes | None:
    """
    Компилира типизиран IR до native код (AOT).

    ЗАБЕЛЕЖКА: Това е legacy API. За нови проекти използвайте compile_aot_v2().

    Args:
        ir_data: Сериализиран IR (JSON bytes)
        target: Целева платформа ("exe", "so", "dll", "dylib", "native")
        optimize: Оптимизации включени
        output_path: Път за изходния файл

    Returns:
        Native код като bytes или None при грешка
    """
    try:
        # Опитвай се да използваш Rust AOT компилатор
        import zhar_core

        if hasattr(zhar_core, 'compile_aot'):
            result: bytes | None = zhar_core.compile_aot(
                ir_data,
                target=target,
                optimize=optimize,
                output_path=output_path,
            )
            # Проверявай дали резултатът е празен
            if result and len(result) > 0:
                return result
            else:
                logger.debug(
                    "Rust AOT компилация върна празен резултат (вероятно Rust модулът не е компилиран)"
                )
                return None
    except ImportError:
        logger.debug(
            "zhar_core модулът не е наличен (Rust не е компилиран като Python extension)"
        )
    except Exception as e:
        logger.warning(f"Rust AOT компилация не успее: {e}")
        import traceback

        logger.debug(traceback.format_exc())

    # Fallback: връщаме None (не е наличен)
    return None


class CompileError(Exception):
    """Грешка при компилация."""

    def __init__(self, message: str, code: str = "unknown"):
        super().__init__(message)
        self.message = message
        self.code = code


def compile_aot_v2(
    ir_data: bytes,
    target: str = "native",
    optimize: bool = True,
    output_path: str | None = None,
) -> bytes:
    """
    Компилира типизиран IR до native код (AOT) - v2 API.

    Това е новият API с по-строга проверка на грешки.
    Валидира IR версията и връща ясни грешки.

    Args:
        ir_data: Сериализиран IR (JSON bytes) с ir_version поле
        target: Целева платформа ("exe", "so", "dll", "dylib", "native")
        optimize: Оптимизации включени
        output_path: Път за изходния файл

    Returns:
        Native код като bytes

    Raises:
        CompileError: При грешка в компилацията
        ValueError: При невалидни аргументи
    """
    import json

    # Валидирай IR версията
    try:
        ir_dict = json.loads(ir_data.decode("utf-8"))
        ir_version = ir_dict.get("ir_version", "0")

        if ir_version == "0":
            logger.warning("IR без версия - приемам legacy формат")
        elif ir_version != "1":
            raise CompileError(
                f"Неподдържана IR версия: {ir_version}. Очаквана: 1",
                code="ir_version_mismatch",
            )
    except json.JSONDecodeError as e:
        raise ValueError(f"Невалиден JSON формат на IR: {e}") from e

    # Валидирай target
    valid_targets = {"exe", "so", "dll", "dylib", "native"}
    if target not in valid_targets:
        raise ValueError(f"Невалиден target: {target}. Валидни: {valid_targets}")

    try:
        # Опитвай се да използваш Rust AOT компилатор v2
        import zhar_core

        # Първо пробвай v2 API
        if hasattr(zhar_core, 'compile_aot_v2'):
            result = zhar_core.compile_aot_v2(
                ir_data,
                target=target,
                optimize=optimize,
                output_path=output_path,
            )
        elif hasattr(zhar_core, 'compile_aot'):
            # Fallback към v1 API
            result = zhar_core.compile_aot(
                ir_data,
                target=target,
                optimize=optimize,
                output_path=output_path,
            )
        else:
            raise CompileError(
                "Rust AOT компилатор не е наличен в zhar_core модула",
                code="rust_backend_unavailable",
            )

        # Провери резултата
        if result is None:
            raise CompileError(
                "AOT компилацията върна None", code="aot_compilation_failed"
            )

        if len(result) == 0:
            raise CompileError(
                "AOT компилацията върна празен резултат", code="aot_compilation_failed"
            )

        return bytes(result) if not isinstance(result, bytes) else result

    except ImportError:
        raise CompileError(
            "zhar_core модулът не е наличен. Инсталирайте Rust backend: "
            "cd rust_core && maturin develop",
            code="rust_backend_unavailable",
        )
    except CompileError:
        raise
    except Exception as e:
        logger.error(f"Rust AOT v2 компилация не успее: {e}")
        import traceback

        logger.debug(traceback.format_exc())
        raise CompileError(
            f"Грешка при AOT компилация: {e}", code="internal_error"
        ) from e


def is_aot_v2_available() -> bool:
    """
    Проверява дали v2 AOT API е наличен.

    Returns:
        True ако compile_aot_v2 може да се използва
    """
    try:
        import zhar_core

        return hasattr(zhar_core, 'compile_aot_v2') or hasattr(zhar_core, 'compile_aot')
    except ImportError:
        return False


# Utility функции за логиране на производителност
def log_performance_info():
    """Логва информация за производителността."""
    integration = _get_rust_integration()
    info = integration.rust_info
    logger.info("🐍 ЖАР Performance Status:")
    logger.info(f"   Backend: {info.get('backend', 'unknown')}")
    logger.info(f"   Version: {info.get('version', 'unknown')}")
    logger.info(f"   Status: {info.get('status', 'unknown')}")

    # Quick Python benchmark
    bench = integration.benchmark_performance(1000)
    if 'python_time' in bench:
        logger.info(
            f"   Python performance: {bench['python_time']:.6f}s за 1000 итерации"
        )


# Инициализиране при импортиране
if __name__ != "__main__":
    log_performance_info()
