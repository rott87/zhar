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
    # Основни ключови думи
    "ако": "KW_IF",
    "иначе": "KW_ELSE",
    "докато": "KW_WHILE",
    "за": "KW_FOR",
    "в": "KW_IN",
    "функция": "KW_FUNC",
    "връщай": "KW_RETURN",
    "край": "KW_END",
    
    # Логически оператори
    "и": "KW_AND",
    "или": "KW_OR",
    "не": "KW_NOT",
    
    # Условни конструкции
    "когато": "KW_IF",
    "щом": "KW_IF",
    "тогава": "KW_THEN",
    "иначе_ако": "KW_ELIF",
    "инак": "KW_ELSE",
    "другояче": "KW_ELSE",
    
    # Цикли
    "повтаряй": "KW_WHILE",
    "цикъл": "KW_LOOP",
    "от": "KW_FROM",
    "до": "KW_TO",
    "със_стъпка": "KW_STEP",
    "всеки": "KW_EACH",
    "във": "KW_IN",
    
    # Функции и класове
    "процедура": "KW_FUNC",
    "подпрограма": "KW_FUNC",
    "метод": "KW_METHOD",
    "клас": "KW_CLASS",
    "класа": "KW_CLASS",
    "видимост": "KW_VISIBILITY",
    "наследи": "KW_INHERIT",
    
    # Променливи и типове
    "нека": "KW_LET",
    "стойност": "KW_VAL",
    "константа": "KW_CONST",
    "статична": "KW_STATIC",
    "публичен": "KW_PUBLIC",
    "частен": "KW_PRIVATE",
    "защитен": "KW_PROTECTED",
    
    # Булеви стойности
    "истина": "KW_TRUE",
    "лъжа": "KW_FALSE",
    "неопределено": "KW_NULL",
    "нищо": "KW_NONE",
    "празно": "KW_EMPTY",
    
    # Контролни структури
    "прекъсни": "KW_BREAK",
    "продължи": "KW_CONTINUE",
    "излез": "KW_EXIT",
    "спри": "KW_STOP",
    "опитай": "KW_TRY",
    "хвани": "KW_CATCH",
    "накрая": "KW_FINALLY",
    "хвърли": "KW_THROW",
    
    # Модули
    "модул": "KW_MODULE",
    "импортирай": "KW_IMPORT",
    "като": "KW_AS",
    "всички": "KW_ALL",
    "експортирай": "KW_EXPORT",
    
    # Типове данни
    "цяло": "KW_INT",
    "реално": "KW_FLOAT",
    "низ": "KW_STRING",
    "булев": "KW_BOOL",
    "списък": "KW_LIST",
    "речник": "KW_DICT",
    "множество": "KW_SET",
    "кортеж": "KW_TUPLE",
    "обект": "KW_OBJECT",
    
    # I/O операции
    "печат": "KW_PRINT",
    "Печат": "KW_PRINT",
    "покажи": "KW_SHOW",
    "изпиши": "KW_PRINT",
    "прочети": "KW_READ",
    "запиши": "KW_WRITE",
    
    # Специални
    "кажи": "KW_ASSERT",
    "провери": "KW_TEST",
    "валидирай": "KW_VALIDATE",
    
    # Завършващи думи
    "крайфункция": "KW_ENDFUNC",
    "крайако": "KW_ENDIF",
    "крайдокато": "KW_ENDWHILE",
    "краймодул": "KW_ENDMODULE",
}


def lex(src: str) -> list[Tok]:
    out: list[Tok] = []
    i = 0
    for m in TOKEN_RE.finditer(src):
        # винаги обновявай i (дори при whitespace)
        i = m.end()
        if m.group(0).isspace():
            continue
        kind = "SYM" if m.lastgroup == "SYM" else (m.lastgroup or "UNKNOWN")
        val = m.group(m.lastgroup) if m.lastgroup else m.group(0)
        if kind == "ID" and val in KEYWORDS:
            kind = KEYWORDS[val]
        out.append(Tok(kind, val, m.start()))
    if i < len(src):
        raise SyntaxError(f"Непознат символ при {i}: {src[i]!r}")
    return out
