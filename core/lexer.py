from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# Импорт на генерираните ключови думи (източник на истина)
try:
    from core.keywords_generated import KEYWORDS
except ImportError:
    # Fallback ако генерираният файл не съществува
    KEYWORDS = {}

# Импорт на Unicode утилити
from core.unicode_utils import normalize_to_nfc, is_unicode_identifier_start, is_unicode_identifier_continue


@dataclass
class LexerConfig:
    """Конфигурация на лексера."""
    # Десетичен разделител: "." (по подразбиране) или "," (опционално)
    decimal_separator: str = "."
    allow_comma_decimal: bool = False
    # NFC нормализация (винаги активна)
    normalize_nfc: bool = True


@dataclass
class Tok:
    kind: str
    value: str
    pos: int


def create_token_regex(config: LexerConfig) -> re.Pattern:
    """
    Създава regex pattern за токениране с поддръжка на десетичен разделител.
    
    Args:
        config: Конфигурация на лексера
        
    Returns:
        Компилиран regex pattern
    """
    # Десетичен разделител: точка или запетая (ако е разрешена)
    if config.allow_comma_decimal:
        decimal_pattern = r"[.,]"
    else:
        decimal_pattern = r"\."
    
    # Unicode-осведомен pattern за идентификатори
    # Python's re.UNICODE flag прави \w Unicode-осведомен (букви, цифри, долна черта)
    # Добавяме и български кирилица явно за по-добра поддръжка
    # \w в Python 3 с re.UNICODE включва всички Unicode букви и цифри
    pattern = (
        r'\s+|'  # Whitespace
        r'(?P<STR>"[^"\n]*"|\'[^\'\n]*\')|'  # Strings
        r'(?P<NUM>\d+(' + decimal_pattern + r'\d+)?)|'  # Numbers (с поддръжка на десетичен разделител)
        r'(?P<ID>[\wА-Яа-яЁёІіЇїЄєҐґ][\wА-Яа-яЁёІіЇїЄєҐґ_]*)|'  # Identifiers (Unicode-aware с \w)
        r'(?P<OP>[+\-*/%=<>!]=?|&&|\|\|)|'  # Operators
        r'(?P<SYM>[(),;{}])'  # Symbols
    )
    
    return re.compile(pattern, re.UNICODE)


# Глобална конфигурация по подразбиране
_DEFAULT_CONFIG = LexerConfig()

# Глобален regex pattern (ще се преизползва)
_TOKEN_RE = create_token_regex(_DEFAULT_CONFIG)


def lex(src: str, config: Optional[LexerConfig] = None) -> list[Tok]:
    """
    Токенизира изходен код на ЖАР.
    
    Args:
        src: Изходен код (UTF-8, ще се нормализира до NFC)
        config: Конфигурация на лексера (опционално)
        
    Returns:
        Списък с токени
        
    Raises:
        SyntaxError: Ако има непознат символ
    """
    if config is None:
        config = _DEFAULT_CONFIG
    
    # Нормализирай входния текст до NFC
    if config.normalize_nfc:
        src = normalize_to_nfc(src)
    
    # Създай regex pattern според конфигурацията
    token_re = create_token_regex(config)
    
    out: list[Tok] = []
    i = 0
    
    for m in token_re.finditer(src):
        # винаги обновявай i (дори при whitespace)
        i = m.end()
        if m.group(0).isspace():
            continue
        
        kind = "SYM" if m.lastgroup == "SYM" else (m.lastgroup or "UNKNOWN")
        val = m.group(m.lastgroup) if m.lastgroup else m.group(0)
        
        # Нормализирай идентификатори и ключови думи до NFC
        if kind == "ID":
            val = normalize_to_nfc(val)
            if val in KEYWORDS:
                kind = KEYWORDS[val]
        
        # Обработка на числа: конвертирай запетая в точка (ако е разрешена)
        if kind == "NUM" and config.allow_comma_decimal and "," in val:
            val = val.replace(",", ".")
        
        out.append(Tok(kind, val, m.start()))
    
    if i < len(src):
        raise SyntaxError(f"Непознат символ при {i}: {src[i]!r}")
    
    return out
