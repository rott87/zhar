"""Frame управление за VM execution stack."""

from typing import Any
from dataclasses import dataclass

from ..bytecode import Code
from ..exceptions import ZharSourceLocation, ZharStackFrame


@dataclass
class Frame:
    """Execution frame за VM stack.
    
    Съдържа:
    - code: Bytecode за изпълнение
    - ip: Instruction pointer
    - stack: Execution stack
    - globals: Глобални променливи
    - locals: Локални променливи
    - source_file: Име на изходния файл
    - current_line: Текущ ред
    """
    code: Code
    vm_globals: dict[str, Any]
    vm_locals: dict[str, Any] | None = None
    
    def __post_init__(self):
        """Инициализира frame след създаване."""
        self.ip = 0
        self.stack: list[Any] = []
        self.globals = self.vm_globals  # Алиас за съвместимост
        self.locals = self.vm_locals if self.vm_locals is not None else {}
        self.source_file = getattr(self.code, "filename", "<unknown>")
        self.current_line = 1

    def get_location(self) -> ZharSourceLocation:
        """Връща текущата позиция в кода."""
        function_name = getattr(self.code, "name", "<module>")
        return ZharSourceLocation(
            file=self.source_file,
            line=self.current_line,
            column=0,
            function=function_name,
        )

    def create_stack_frame(self) -> ZharStackFrame:
        """Създава stack frame за error reporting."""
        location = self.get_location()
        # Опит за извличане на код
        code_snippet = ""
        if hasattr(self.code, "source_lines") and self.current_line > 0:
            lines = getattr(self.code, "source_lines", [])
            if 0 <= self.current_line - 1 < len(lines):
                code_snippet = lines[self.current_line - 1].strip()

        return ZharStackFrame(
            location=location, locals=dict(self.locals), code_snippet=code_snippet
        )

