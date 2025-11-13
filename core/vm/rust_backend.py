"""Rust backend интеграция за VM."""

import logging
from typing import Any
from dataclasses import dataclass

vm_logger = logging.getLogger("zhar.vm.rust_backend")

# Rust integration
try:
    from ..rust_integration import (
        benchmark_rust_performance,
        create_rust_vm,
        get_optimization_status,
        is_rust_available,
    )
    RUST_ENABLED = is_rust_available()
except ImportError:
    RUST_ENABLED = False


@dataclass
class RustBackend:
    """Rust backend за VM ускорение.
    
    Предоставя интерфейс за:
    - Проверка на наличност
    - Създаване на Rust VM инстанция
    - Benchmark операции
    - Статус информация
    """
    enabled: bool = False
    vm_instance: Any = None
    
    def __init__(self):
        """Инициализира Rust backend."""
        self.enabled = RUST_ENABLED
        self.vm_instance = None
        
        if self.enabled:
            try:
                vm_logger.info("🦀 Инициализиране на Rust VM backend...")
                self.vm_instance = create_rust_vm()
                vm_logger.info("✅ Rust VM backend активиран успешно")
            except (ImportError, RuntimeError) as e:
                vm_logger.warning("⚠️ Грешка при инициализиране на Rust VM: %s", e)
                self.enabled = False
    
    def is_available(self) -> bool:
        """Проверява дали Rust backend е наличен."""
        return self.enabled and self.vm_instance is not None
    
    def get_status(self) -> dict[str, Any]:
        """Връща статус информация за Rust backend."""
        if not self.enabled:
            return {"error": "Rust не е наличен"}
        return get_optimization_status()
    
    def benchmark(self, iterations: int = 10000) -> dict[str, Any]:
        """Изпълнява benchmark тест."""
        if not self.enabled:
            return {"error": "Rust не е наличен"}
        return benchmark_rust_performance(int(iterations))

