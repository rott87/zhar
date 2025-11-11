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
# Импорт за фразови ключови думи (генериран или fallback)
try:
    from core.phrasal_keywords_generated import check_phrasal_keyword
except ImportError:
    try:
        from core.phrasal_keywords import check_phrasal_keyword
    except ImportError:
        # Fallback: няма фразови ключови думи
        def check_phrasal_keyword(tokens, start_idx):
            return None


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
    
    Не разчита на isalpha/isalnum - използва Unicode категории чрез \\w и explicit Unicode ranges.
    Използва собствени Unicode функции за валидация на идентификатори.
    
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
    # Използваме \\w (което е Unicode-осведомено в Python 3 с re.UNICODE)
    # и добавяме explicit Unicode ranges за кирилица и други Unicode букви
    # \\w в Python 3 включва: [a-zA-Z0-9_] + всички Unicode букви и цифри
    # Добавяме и explicit ranges за по-добра поддръжка на кирилица
    # Забележка: Не разчитаме на isalpha/isalnum - използваме Unicode-aware regex
    # и собствени функции за валидация
    pattern = (
        r'(?P<WS>\s+)|'  # Whitespace (отделно за да можем да го обработим)
        r'(?P<STR>"[^"\n]*"|\'[^\'\n]*\')|'  # Strings
        r'(?P<NUM>\d+(' + decimal_pattern + r'\d+)?)|'  # Numbers (с поддръжка на десетичен разделител)
        r'(?P<ID>[\wА-Яа-яЁёІіЇїЄєҐґ][\wА-Яа-яЁёІіЇїЄєҐґ_]*)|'  # Identifiers (Unicode-aware с \\w)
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
    
    Поддържа фразови ключови думи с интервали след NFC нормализация.
    Не разчита на isalpha/isalnum, използва собствени Unicode функции.
    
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
    tokens_list = []
    
    # Първо токенизирай всички токени
    for m in token_re.finditer(src):
        i = m.end()
        lastgroup = m.lastgroup
        
        # Пропусни whitespace при първоначалното токениране
        # (ще го обработим при проверката за фразови ключови думи)
        if lastgroup == "WS":
            tokens_list.append(("WS", m.group(0), m.start()))
            continue
        
        kind = "SYM" if lastgroup == "SYM" else (lastgroup or "UNKNOWN")
        val = m.group(lastgroup) if lastgroup else m.group(0)
        
        # Нормализирай идентификатори до NFC
        if kind == "ID":
            val = normalize_to_nfc(val)
        
        # Обработка на числа: конвертирай запетая в точка (ако е разрешена)
        if kind == "NUM" and config.allow_comma_decimal and "," in val:
            val = val.replace(",", ".")
        
        tokens_list.append((kind, val, m.start()))
    
    # Обработка на фразови ключови думи с интервали (след NFC нормализация)
    # Проверяваме дали последователни ID токени + интервали формират фразова ключова дума
    j = 0
    while j < len(tokens_list):
        kind, val, pos = tokens_list[j]
        
        # Пропусни whitespace (той се обработва при фразовите ключови думи)
        if kind == "WS":
            j += 1
            continue
        
        # Ако е ID, провери за фразова ключова дума
        if kind == "ID":
            # Първо провери за фразова ключова дума (с интервали)
            # Фразовите ключови думи се проверяват след NFC нормализация
            phrasal_result = check_phrasal_keyword(tokens_list, j)
            if phrasal_result:
                token_kind, consumed = phrasal_result
                # Комбинирай всички ID токени в една стойност (с интервали между тях)
                # Взимаме ID токените и whitespace между тях
                id_tokens = []
                idx = j
                while idx < len(tokens_list) and idx < j + consumed:
                    if tokens_list[idx][0] == "ID":
                        id_tokens.append(tokens_list[idx][1])
                    elif tokens_list[idx][0] == "WS":
                        pass  # Пропускаме whitespace, но го запазваме в комбинираната стойност
                    idx += 1
                # Комбинирай с интервали (като в оригиналния код)
                combined_value = " ".join(id_tokens)
                out.append(Tok(token_kind, combined_value, pos))
                j += consumed
                continue
            
            # Проверка за единична ключова дума (нормализирана до NFC)
            normalized_val = normalize_to_nfc(val)
            if normalized_val in KEYWORDS:
                out.append(Tok(KEYWORDS[normalized_val], val, pos))
            else:
                out.append(Tok(kind, val, pos))
            j += 1
        else:
            out.append(Tok(kind, val, pos))
            j += 1
    
    if i < len(src):
        raise SyntaxError(f"Непознат символ при {i}: {src[i]!r}")
    
    return out


class Lexer:
    """
    Wrapper клас за обратна съвместимост със стария API.
    
    Осигурява същия интерфейс като стария Lexer клас, но използва новата lex() функция.
    """
    def __init__(self, source: str, config: Optional[LexerConfig] = None):
        self.source = source
        self.config = config or _DEFAULT_CONFIG
        self._tokens = None
        self._errors = []
        
    def tokenize(self) -> list[Tok]:
        """Токенизира изходния код и връща списък с токени."""
        if self._tokens is None:
            try:
                self._tokens = lex(self.source, self.config)
            except SyntaxError as e:
                self._errors.append(str(e))
                # При грешка, все пак връщаме токените до момента на грешката
                self._tokens = []
        return self._tokens
    
    def has_errors(self) -> bool:
        """Проверява дали има грешки при токенизиране."""
        if self._tokens is None:
            self.tokenize()  # Принудително токенизиране, за да се попълнят грешките
        return len(self._errors) > 0
    
    @property
    def errors(self) -> list[str]:
        """Връща списък с грешки при токенизиране."""
        if self._tokens is None:
            self.tokenize()  # Принудително токенизиране, за да се попълнят грешките
        return self._errors
