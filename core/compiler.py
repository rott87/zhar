from __future__ import annotations
import re
from typing import Callable

PRINT_RE = re.compile(r'Печат\(\s*(?P<q>"|\')(?P<txt>.*?)\1\s*\)\s*', re.S)

def compile_source(src: str, filename: str = "<src>") -> Callable[[], None]:
    """Минимален компилатор: изпълнява само Печат("...")."""
    def program() -> None:
        for m in PRINT_RE.finditer(src):
            print(m.group("txt"))
    return program

class Compiler:
    def __init__(self, filename: str = "<src>") -> None:
        self.filename = filename
    def compile(self, src: str) -> Callable[[], None]:
        return compile_source(src, self.filename)
