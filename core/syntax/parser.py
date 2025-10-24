#!/usr/bin/env python3
"""
core/syntax/parser.py – v0.7
-----------------------------------------
Поддръжка на:
• Латиница + кирилица в идентификатори
• Коментари с '#'
• Ключови думи: начало, край, ако/тогава/иначе, дай, въведи, променлива, върни

v0.7 ─ ново:
• Довършена конструкция  if‑else  (ако … тогава … иначе …)  в AST
"""

from __future__ import annotations
import re
from dataclasses import dataclass
from typing import List, Tuple, Optional, Any, Iterable

###############################################################################
#  Lexical analysis
###############################################################################

@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

    def __iter__(self):
        yield from (self.type, self.value, self.line, self.col)

    def __repr__(self) -> str:  # компактно
        return f"Token({self.type}, {self.value!r}, {self.line}:{self.col})"

# Регулярни правила (редът има значение!)
TOKEN_SPEC: List[Tuple[str, str]] = [
    ("NEWLINE",  r"\n"),
    ("SKIP",     r"[ \t\r\f\v]+"),
    ("COMMENT",  r"#.*"),
    ("NUMBER",   r"\d+(?:\.\d+)?"),
    ("STRING",   r'"(?:[^"\\]|\\.)*"'),
    ("IDENT",    r"[A-Za-zА-Яа-я_][A-Za-zА-Яа-я0-9_]*"),
    ("OP",       r"[+\-*/%=<>!]+"),
    ("PUNCT",    r"[(),:]")
]

KEYWORDS_BG = {
    "начало", "край", "ако", "тогава", "иначе", "дай",
    "въведи", "в", "променлива", "върни",
}
KEYWORDS_EN = {
    "begin", "end", "if", "then", "else", "print", "input",
    "var", "return",
}
KEYWORDS = KEYWORDS_BG | KEYWORDS_EN

_TOKEN_RE = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC),
    re.UNICODE,
)

def tokenize(text: str) -> List[Token]:
    """Лексически анализ – връща списък токени или хвърля SyntaxError."""
    tokens: List[Token] = []
    line = 1
    pos = 0
    while pos < len(text):
        m = _TOKEN_RE.match(text, pos)
        if not m:
            raise SyntaxError(f"Непознат символ: {text[pos]} (ред {line})")
        kind = m.lastgroup  # тип според рег‑експ групата
        value = m.group()
        if kind == "NEWLINE":
            line += 1
            pos = m.end()
            continue
        if kind in {"SKIP", "COMMENT"}:
            pos = m.end()
            continue
        if kind == "IDENT" and value in KEYWORDS:
            kind = "KEYWORD"
        col = m.start() - text.rfind("\n", 0, m.start())
        tokens.append(Token(kind, value, line, col))
        pos = m.end()
    tokens.append(Token("EOF", "", line, 0))
    return tokens

###############################################################################
#  Parser
###############################################################################

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    # ────────────── helpers ──────────────
    def current(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.current()
        self.pos += 1
        return tok

    def match(self, typ: str, val: str | None = None) -> bool:
        tok = self.current()
        if tok.type != typ:
            return False
        if val is not None and tok.value != val:
            return False
        self.advance()
        return True

    def expect(self, typ: str, val: str | None = None) -> Token:
        tok = self.current()
        if tok.type != typ or (val is not None and tok.value != val):
            raise SyntaxError(
                f"Очаква се {val or typ}, но е {tok.value!r} @ {tok.line}:{tok.col}")
        return self.advance()

    # ────────────── grammar ──────────────

    def parse(self) -> List[Any]:
        program = []
        while not self.match("EOF"):
            program.append(self.parse_stmt())
        return program

    def parse_stmt(self):
        tok = self.current()
        if tok.type == "KEYWORD":
            if tok.value in {"променлива", "var"}:
                return self.parse_var_decl()
            if tok.value in {"ако", "if"}:
                return self.parse_if()
            if tok.value in {"дай", "print"}:
                return self.parse_print()
            if tok.value in {"върни", "return"}:
                return self.parse_return()
            if tok.value in {"начало", "begin"}:
                return self.parse_block()
        return self.parse_expr()

    def parse_var_decl(self):
        self.advance()
        ident = self.expect("IDENT")
        self.expect("OP", "=")
        expr = self.parse_expr()
        return ("VAR", ident.value, expr)

    def parse_if(self):
        self.advance()
        cond = self.parse_expr()
        if not self.match("KEYWORD", "тогава") and not self.match("KEYWORD", "then"):
            raise SyntaxError(f"Липсва 'тогава' след условието @ {self.current().line}:{self.current().col}")
        then_branch = self.parse_expr()
        else_branch = None
        if self.match("KEYWORD", "иначе") or self.match("KEYWORD", "else"):
            else_branch = self.parse_expr()
        return ("IF", cond, then_branch, else_branch)

    def parse_print(self):
        self.advance()
        expr = self.parse_expr()
        return ("PRINT", expr)

    def parse_return(self):
        self.advance()
        expr = self.parse_expr()
        return ("RETURN", expr)

    def parse_block(self):
        self.advance()
        stmts = []
        while not (self.match("KEYWORD", "край") or self.match("KEYWORD", "end")):
            stmts.append(self.parse_stmt())
        return ("BLOCK", stmts)

    def parse_expr(self):
        return self.parse_expression()

    def parse_expression(self) -> Any:
        return self.parse_binary_op(self.parse_term, {"+", "-"})

    def parse_term(self) -> Any:
        return self.parse_binary_op(self.parse_factor, {"*", "/"})

    def parse_factor(self) -> Any:
        tok = self.current()
        if tok.type == "NUMBER":
            self.advance()
            return ("NUM", float(tok.value) if "." in tok.value else int(tok.value))
        if tok.type == "STRING":
            self.advance()
            return ("STR", tok.value[1:-1])
        if tok.type == "IDENT":
            self.advance()
            return ("VAR_REF", tok.value)
        if tok.type == "PUNCT" and tok.value == "(":
            self.advance()
            expr = self.parse_expr()
            self.expect("PUNCT", ")")
            return expr
        raise SyntaxError(f"Непозната конструкция: {tok.value!r} @ {tok.line}:{tok.col}")

    def parse_binary_op(self, subparser, ops: set) -> Any:
        left = subparser()
        while self.current().type == "OP" and self.current().value in ops:
            op = self.advance().value
            right = subparser()
            left = ("BIN_OP", op, left, right)
        return left

###############################################################################
#  CLI тест
###############################################################################

def _demo():
    program = """
начало
    въведи "Въведи число:" в n
    променлива m = n * 2
    ако m > 10 тогава дай "Числото е голямо" иначе дай "Числото е малко"
край
"""
    toks = tokenize(program)
    print("\nТокени")
    for t in toks:
        print(t)
    ast = Parser(toks).parse()
    print("\nAST")
    from pprint import pprint
    pprint(ast)

if __name__ == "__main__":
    _demo()
