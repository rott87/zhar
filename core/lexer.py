from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Tok:
    kind: str
    value: str
    pos: int


TOKEN_RE = re.compile(
    r'\s+|(?P<STR>"[^"\n]*"|\'[^\'\n]*\')|(?P<NUM>\d+(\.\d+)?)|(?P<ID>[_A-Za-zА-Яа-я][\wА-Яа-я_]*)|(?P<OP>[+\-*/%=<>!]=?|&&|\|\|)|(?P<SYM>[(),;{}])',
    re.U,
)

KEYWORDS = {
    "Печат": "KW_PRINT",
    "Ако": "KW_IF",
    "Иначе": "KW_ELSE",
    "Докато": "KW_WHILE",
    "Край": "KW_END",
    "Функция": "KW_FUNC",
    "Върни": "KW_RETURN",
    "И": "KW_AND",
    "ИЛИ": "KW_OR",
    "НЕ": "KW_NOT",
}


def lex(src: str) -> list[Tok]:
    out: list[Tok] = []
    i = 0
    for m in TOKEN_RE.finditer(src):
        # винаги обновявай i (дори при whitespace)
        i = m.end()
        if m.group(0).isspace():
            continue
        kind = "SYM" if m.lastgroup == "SYM" else m.lastgroup
        val = m.group(m.lastgroup)
        if kind == "ID" and val in KEYWORDS:
            kind = KEYWORDS[val]
        out.append(Tok(kind, val, m.start()))
    if i < len(src):
        raise SyntaxError(f"Непознат символ при {i}: {src[i]!r}")
    return out
