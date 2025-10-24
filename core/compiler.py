# core/compiler.py
from __future__ import annotations
import re
from typing import Callable

# Минимален регекс: Печат("текст") или Печат('текст')
PRINT_RE = re.compile(r'Печат\(\s*(?P<q>"|\')(?P<txt>.*?)\1\s*\)\s*', re.S)

def compile_source(src: str, filename: str = "<src>") -> Callable[[], None]:
    """
    Минимален "компилатор": връща Python-функция, която изпълнява
    само конструкции от вида Печат("...")/Печат('...').
    """
    def program() -> None:
        for m in PRINT_RE.finditer(src):
            print(m.group("txt"))
    return program

class Compiler:
    """ОО обвивка, ако искаш да използваш обектен интерфейс."""
    def __init__(self, filename: str = "<src>") -> None:
        self.filename = filename

    def compile(self, src: str) -> Callable[[], None]:
        return compile_source(src, self.filename)
