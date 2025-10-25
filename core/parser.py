from __future__ import annotations
from .lexer import Tok, lex
from .zhar_ast import Program, Print, String, Number, Name

class Parser:
    def __init__(self, tokens: list[Tok]):
        self.toks = tokens
        self.i = 0

    def _at(self, k): 
        return self.i < len(self.toks) and self.toks[self.i].kind == k

    def _sym(self, ch: str):
        if not (self._at('SYM') and self.toks[self.i].value == ch):
            raise SyntaxError(f"Очаквах символ {ch!r} при токен {self.i}")
        t = self.toks[self.i]; self.i += 1; return t

    def _take(self, k):
        if not self._at(k):
            raise SyntaxError(f"Очаквах {k} при токен {self.i}")
        t = self.toks[self.i]; self.i += 1; return t

    def parse(self) -> Program:
        stmts = []
        while self.i < len(self.toks):
            stmts.append(self.print_stmt())
            if self._at('SYM') and self.toks[self.i].value == ';':
                self.i += 1
        return Program(stmts)

    def print_stmt(self) -> Print:
        self._take('KW_PRINT')
        self._sym('(')
        expr = self.expr()
        self._sym(')')
        return Print(expr)

    def expr(self):
        if self._at('STR'):
            t = self._take('STR'); return String(t.value[1:-1])
        if self._at('NUM'):
            t = self._take('NUM'); return Number(int(t.value))
        if self._at('ID'):
            t = self._take('ID');  return Name(t.value)
        raise SyntaxError("Невалиден израз")
