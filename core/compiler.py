from __future__ import annotations
from .lexer import lex
from .parser import Parser
from .interp import eval_program

def compile_source(src: str, filename: str = "<src>"):
    def program():
        tokens = lex(src)
        ast = Parser(tokens).parse()
        eval_program(ast)
    return program

class Compiler:
    def __init__(self, filename: str = "<src>") -> None:
        self.filename = filename
    def compile(self, src: str):
        return compile_source(src, self.filename)
