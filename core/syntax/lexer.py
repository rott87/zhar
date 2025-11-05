from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Tok:
    kind: str
    value: str
    line: int
    col: int


class LexError(SyntaxError):
    pass


WHITESPACE = " \t\r"
DIGITS = "0123456789"
IDENT_START_EXTRA = "_"
IDENT_CONT_EXTRA = "_0123456789"
# Python re \w покрива Unicode букви, но тук ще работим ръчно през .isalpha()
# позволяваме кирилица/латиница: str.isalpha() == True


def tokenize(src: str):
    i = 0
    line = 1
    col = 1
    n = len(src)
    lines = src.split("\n")

    def get_line_context(line_no, col_no):
        if 1 <= line_no <= len(lines):
            src_line = lines[line_no - 1]
            pointer = " " * (col_no - 1) + "^"
            return f"{src_line}\n{pointer}"
        return ""

    def peek(k=0):
        j = i + k
        return src[j] if j < n else ""

    def adv():
        nonlocal i, col
        ch = src[i]
        i += 1
        col += 1
        return ch

    def newline():
        nonlocal line, col
        line += 1
        col = 1

    while i < n:
        ch = peek()
        if ch == "\n":
            adv()
            newline()
            continue
        if ch in WHITESPACE:
            adv()
            continue
        # коментари: #... (само ако не е в контекст на bridge call) или //...
        if ch == "#":
            # Проверяваме дали е коментар (# в началото на ред или след space)
            # или bridge operator (след идентификатор)
            start_col = col
            if col == 1 or (col > 1 and src[i - 1] in " \t"):
                # Коментар - четем до край на реда
                while i < n and peek() != "\n":
                    adv()
                continue
            else:
                # Bridge instance method separator
                adv()
                yield Tok("HASH", "#", line, start_col)
                continue
        if ch == "/" and (i + 1 < n) and src[i + 1] == "/":
            while i < n and peek() != "\n":
                adv()
            continue
        # разделители и специални оператори
        if ch in "()[]{}:,;":
            start_col = col
            op = adv()
            # Проверяваме за :: (bridge namespace separator)
            if op == ":" and peek() == ":":
                op += adv()
                yield Tok("DOUBLE_COLON", op, line, start_col)
            else:
                yield Tok(ch, ch, line, start_col)
            continue
        # Точка като оператор за достъп до атрибути (не част от число)
        if ch == "." and (not peek().isdigit()):
            start_col = col
            adv()
            yield Tok("DOT", ".", line, start_col)
            continue
        # оператори
        if ch in "+-*/%<>=!":
            start_col = col
            op = adv()
            if peek() == "=" and op in "<>!=":
                op += adv()
            elif peek() == "=" and op in "+-*/%=":
                # позволяваме +=, -= и т.н. (зарезервирано)
                op += adv()
            yield Tok("OP", op, line, start_col)
            continue
        # низове
        if ch in "\"'":
            quote = adv()
            start_col = col - 1
            buf = []
            while True:
                if i >= n:
                    raise LexError(f"Незатворен низ @ {line}:{start_col}")
                c = adv()
                if c == quote:
                    break
                if c == "\\":
                    if i >= n:
                        raise LexError(f"Незаконен escape @ {line}:{col}")
                    e = adv()
                    buf.append(
                        {
                            "n": "\n",
                            "t": "\t",
                            "r": "\r",
                            '"': '"',
                            "'": "'",
                            "\\": "\\",
                        }.get(e, e)
                    )
                else:
                    buf.append(c)
            yield Tok("STRING", "".join(buf), line, start_col)
            continue
        # числа
        if ch.isdigit():
            start_col = col
            num = []
            dot_seen = False
            while i < n and (peek().isdigit() or (peek() == "." and not dot_seen)):
                if peek() == ".":
                    dot_seen = True
                num.append(adv())
            yield Tok("NUMBER", "".join(num), line, start_col)
            continue
        # идентификатор (Unicode букви/подчертаване; не започва с цифра)
        if ch.isalpha() or ch in IDENT_START_EXTRA:
            start_col = col
            ident = [adv()]
            while i < n and (peek().isalpha() or peek() in IDENT_CONT_EXTRA):
                ident.append(adv())
            ident_str = "".join(ident)
            # Ключови думи
            keywords = {
                "ако": "IF",
                "иначе": "ELSE",
                "докато": "WHILE",
                "за": "FOR",
                "в": "IN",
                "функция": "FUNC",
                "връщай": "RETURN",
                "опитай": "TRY",
                "хвани": "CATCH",
                "накрая": "FINALLY",
                "хвърли": "THROW",
                "и": "AND",
                "или": "OR",
                "не": "NOT",
            }
            if ident_str in keywords:
                yield Tok(keywords[ident_str], ident_str, line, start_col)
            else:
                yield Tok("IDENT", ident_str, line, start_col)
            continue
        raise LexError(f"Непознат символ: {ch!r} @ {line}:{col}")
    yield Tok("EOF", "", line, col)
