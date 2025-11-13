"""Профилиране и трасиране за VM."""

import logging
import time
from typing import Any
from dataclasses import dataclass, field

from ..optimizer import ProfileData

vm_logger = logging.getLogger("zhar.vm.profiler")


@dataclass
class VMProfiler:
    """Профилиране и трасиране на VM изпълнение.
    
    Предоставя:
    - Профилиране на инструкции
    - Трасиране на изпълнение
    - Статистики за производителност
    """
    profiling_enabled: bool = False
    trace_enabled: bool = False
    profile_data: ProfileData | None = None
    trace_instructions: int = 0
    start_time: float | None = None
    
    def enable_profiling(self) -> None:
        """Включва профилиране на изпълнението."""
        self.profiling_enabled = True
        self.profile_data = ProfileData()
    
    def disable_profiling(self) -> None:
        """Изключва профилирането."""
        self.profiling_enabled = False
        self.profile_data = None
    
    def start_profiling(self) -> None:
        """Започва профилиране сесия."""
        if self.profiling_enabled:
            self.start_time = time.time()
    
    def stop_profiling(self) -> None:
        """Завършва профилиране сесия."""
        if self.profiling_enabled and self.profile_data and self.start_time is not None:
            self.profile_data.execution_time = time.time() - self.start_time
    
    def record_instruction(self, op: str) -> None:
        """Записва изпълнена инструкция."""
        if self.profiling_enabled and self.profile_data:
            self.profile_data.record_instruction(op)
    
    def get_report(self) -> str | None:
        """Връща профилиращ доклад."""
        if self.profile_data:
            return self.profile_data.get_report()
        return None
    
    def set_trace(self, enabled: bool) -> None:
        """Включва/изключва VM трасинг."""
        self.trace_enabled = enabled
        if enabled:
            self.trace_instructions = 0
            vm_logger.info("VM трасинг включен")
        else:
            vm_logger.info("VM трасинг изключен")
    
    def trace(self, message: str) -> None:
        """Принтира трасинг съобщение ако е включен."""
        if self.trace_enabled:
            self.trace_instructions += 1
            vm_logger.debug("[TRACE #%04d] %s", self.trace_instructions, message)

