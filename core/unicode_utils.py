"""
Unicode утилити за ЖАР
- UTF-8 кодиране
- NFC нормализация
- Unicode-осведомени операции
"""

from unicodedata import normalize, category
import re


def normalize_to_nfc(text: str) -> str:
    """
    Нормализира текст до NFC форма.
    
    NFC (Canonical Composition) е стандартната форма за Unicode текст,
    която комбинира комбиниращи се знаци с базовите им знаци.
    
    Args:
        text: Входен текст (може да е в NFD, NFKC, NFKD форма)
        
    Returns:
        Текст в NFC форма
        
    Example:
        >>> normalize_to_nfc("ако")  # Винаги в NFC
        'ако'
    """
    if not text:
        return text
    return normalize("NFC", text)


def is_unicode_letter(char: str) -> bool:
    """
    Проверява дали символът е Unicode буква.
    
    Включва:
    - Lu (Uppercase Letter)
    - Ll (Lowercase Letter)
    - Lt (Titlecase Letter)
    - Lm (Modifier Letter)
    - Lo (Other Letter)
    - Nl (Letter Number)
    
    Args:
        char: Един символ (дължина 1)
        
    Returns:
        True ако е буква, False иначе
    """
    if not char:
        return False
    cat = category(char)
    return cat.startswith("L") or cat == "Nl"


def is_unicode_alnum(char: str) -> bool:
    """
    Проверява дали символът е Unicode буква или цифра.
    
    Args:
        char: Един символ (дължина 1)
        
    Returns:
        True ако е буква или цифра, False иначе
    """
    if not char:
        return False
    cat = category(char)
    return cat.startswith("L") or cat.startswith("N")


def is_unicode_identifier_start(char: str) -> bool:
    """
    Проверява дали символът може да започва идентификатор.
    
    Включва букви и долна черта.
    
    Args:
        char: Един символ
        
    Returns:
        True ако може да започва идентификатор
    """
    return is_unicode_letter(char) or char == "_"


def is_unicode_identifier_continue(char: str) -> bool:
    """
    Проверява дали символът може да продължава идентификатор.
    
    Включва букви, цифри, долна черта и комбиниращи се знаци.
    
    Args:
        char: Един символ
        
    Returns:
        True ако може да продължава идентификатор
    """
    if not char:
        return False
    cat = category(char)
    # Букви, цифри, долна черта
    if is_unicode_alnum(char) or char == "_":
        return True
    # Комбиниращи се знаци (Mn, Mc)
    if cat in ("Mn", "Mc"):
        return True
    # Connector punctuation (Pc) - като долна черта
    if cat == "Pc":
        return True
    return False


def normalize_keyword(keyword: str) -> str:
    """
    Нормализира ключова дума до NFC форма.
    
    Това е критично за правилното разпознаване на ключовите думи,
    тъй като Unicode текст може да бъде представен в различни форми.
    
    Args:
        keyword: Ключова дума (може да е в различна Unicode форма)
        
    Returns:
        Ключова дума в NFC форма
    """
    return normalize_to_nfc(keyword)


def ensure_utf8(text: bytes) -> str:
    """
    Конвертира bytes до UTF-8 низ.
    
    Args:
        text: Bytes данни
        
    Returns:
        UTF-8 низ
        
    Raises:
        UnicodeDecodeError: Ако данните не са валиден UTF-8
    """
    if isinstance(text, str):
        return text
    return text.decode("utf-8")


def ensure_utf8_bytes(text: str) -> bytes:
    """
    Конвертира низ до UTF-8 bytes.
    
    Args:
        text: Unicode низ
        
    Returns:
        UTF-8 bytes
    """
    if isinstance(text, bytes):
        return text
    return text.encode("utf-8")


# Забележка: Python's re модул не поддържа \p{L} стил Unicode property escapes
# Вместо това използваме \w с re.UNICODE флаг, който е Unicode-осведомен в Python 3
# или проверяваме символите директно с unicodedata.category()


def is_valid_identifier(name: str) -> bool:
    """
    Проверява дали низът е валиден идентификатор.
    
    Args:
        name: Низ за проверка
        
    Returns:
        True ако е валиден идентификатор
    """
    if not name:
        return False
    # Нормализирай до NFC преди проверка
    normalized = normalize_to_nfc(name)
    # Проверка с regex (но по-проста версия за Python)
    if not normalized[0].isidentifier() if normalized else False:
        return False
    # Проверка на останалите символи
    for char in normalized[1:]:
        if not (char.isidentifier() or char == "_"):
            return False
    return True

