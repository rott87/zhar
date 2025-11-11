"""
Unicode утилити за ЖАР
- UTF-8 кодиране
- NFC нормализация (използва unicodedata.normalize('NFC', s))
- Unicode-осведомени операции
- Собствени функции за букви/цифри (не разчита на isalpha/isalnum)

Всички функции използват стандартната unicodedata библиотека на Python
за правилна обработка на Unicode данни.
"""

from unicodedata import normalize, category
import re

# Собствена таблица за Unicode букви и цифри
# Базирана на Unicode категории, не на isalpha/isalnum
_UNICODE_LETTER_CATEGORIES = {
    'Lu',  # Uppercase Letter
    'Ll',  # Lowercase Letter
    'Lt',  # Titlecase Letter
    'Lm',  # Modifier Letter
    'Lo',  # Other Letter
    'Nl',  # Letter Number
}

_UNICODE_NUMBER_CATEGORIES = {
    'Nd',  # Decimal Number
    'Nl',  # Letter Number
    'No',  # Other Number
}

_UNICODE_IDENTIFIER_START_CATEGORIES = _UNICODE_LETTER_CATEGORIES | {'Nl'}

_UNICODE_IDENTIFIER_CONTINUE_CATEGORIES = (
    _UNICODE_LETTER_CATEGORIES |
    _UNICODE_NUMBER_CATEGORIES |
    {'Mn',  # Nonspacing Mark
     'Mc',  # Spacing Mark
     'Pc'}  # Connector Punctuation
)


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
    
    Не разчита на isalpha(), използва собствени Unicode категории.
    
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
    return cat in _UNICODE_LETTER_CATEGORIES


def is_unicode_digit(char: str) -> bool:
    """
    Проверява дали символът е Unicode цифра.
    
    Не разчита на isdigit(), използва собствени Unicode категории.
    
    Включва:
    - Nd (Decimal Number)
    - Nl (Letter Number)
    - No (Other Number)
    
    Args:
        char: Един символ (дължина 1)
        
    Returns:
        True ако е цифра, False иначе
    """
    if not char:
        return False
    cat = category(char)
    return cat in _UNICODE_NUMBER_CATEGORIES


def is_unicode_alnum(char: str) -> bool:
    """
    Проверява дали символът е Unicode буква или цифра.
    
    Не разчита на isalnum(), използва собствени Unicode категории.
    
    Args:
        char: Един символ (дължина 1)
        
    Returns:
        True ако е буква или цифра, False иначе
    """
    return is_unicode_letter(char) or is_unicode_digit(char)


def is_unicode_identifier_start(char: str) -> bool:
    """
    Проверява дали символът може да започва идентификатор.
    
    Не разчита на isalpha(), използва собствени Unicode категории.
    
    Включва букви, буквени числа и долна черта.
    
    Args:
        char: Един символ
        
    Returns:
        True ако може да започва идентификатор
    """
    if not char:
        return False
    if char == '_':
        return True
    cat = category(char)
    return cat in _UNICODE_IDENTIFIER_START_CATEGORIES


def is_unicode_identifier_continue(char: str) -> bool:
    """
    Проверява дали символът може да продължава идентификатор.
    
    Не разчита на isalnum(), използва собствени Unicode категории.
    
    Включва букви, цифри, долна черта и комбиниращи се знаци.
    
    Args:
        char: Един символ
        
    Returns:
        True ако може да продължава идентификатор
    """
    if not char:
        return False
    if char == '_':
        return True
    cat = category(char)
    return cat in _UNICODE_IDENTIFIER_CONTINUE_CATEGORIES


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


def is_valid_identifier(name: str) -> bool:
    """
    Проверява дали низът е валиден идентификатор.
    
    Не разчита на isalpha/isalnum, използва собствени функции базирани на Unicode категории.
    
    Args:
        name: Низ за проверка
        
    Returns:
        True ако е валиден идентификатор
    """
    if not name:
        return False
    # Нормализирай до NFC преди проверка
    normalized = normalize_to_nfc(name)
    # Проверка на първия символ (трябва да е буква, буквено число или долна черта)
    if not is_unicode_identifier_start(normalized[0]):
        return False
    # Проверка на останалите символи
    for char in normalized[1:]:
        if not is_unicode_identifier_continue(char):
            return False
    return True


def get_unicode_category(char: str) -> str:
    """
    Връща Unicode категорията на символ.
    
    Args:
        char: Един символ
        
    Returns:
        Unicode категория (например 'Lu', 'Ll', 'Nd')
    """
    if not char:
        return ''
    return category(char)


def case_fold(text: str) -> str:
    """
    Case-fold текст за безопасно сравнение без регистър.
    
    Case-fold е по-агресивно от tolower() и е предназначено за
    сравнения без регистър. Винаги използвай case-fold за сравнения
    на идентификатори, не tolower() или upper().
    
    Args:
        text: Текст за case-fold
        
    Returns:
        Case-folded текст
        
    Example:
        >>> case_fold("АКО") == case_fold("ако")
        True
        >>> case_fold("Straße") == case_fold("STRASSE")
        True
    """
    if not text:
        return text
    return text.casefold()


def case_fold_compare(a: str, b: str) -> bool:
    """
    Сравнява два низа case-insensitively използвайки case-fold.
    
    Винаги използвай case-fold за сравнения на идентификатори,
    не tolower() или upper().
    
    Args:
        a: Първи низ
        b: Втори низ
        
    Returns:
        True ако низовете са равни (case-insensitively)
        
    Example:
        >>> case_fold_compare("АКО", "ако")
        True
        >>> case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР")
        True
    """
    return case_fold(a) == case_fold(b)


def grapheme_clusters(text: str) -> list[str]:
    """
    Разделя текст на графемни клъстери.
    
    Графемните клъстери са визуални единици в Unicode,
    които могат да съдържат множество кодови точки.
    Използвай ги за курсор в IDE, рязане на низове и т.н.
    
    Args:
        text: Текст за разделяне
        
    Returns:
        Списък от графемни клъстери
        
    Example:
        >>> clusters = grapheme_clusters("е\u0301")  # e + combining acute
        >>> len(clusters)
        1
        >>> clusters[0] == "é"
        True
    """
    if not text:
        return []
    
    # Използвай regex за графемни клъстери
    # Python не има вградена поддръжка, използваме regex с \X pattern
    try:
        import regex
        # \X matches one grapheme cluster
        pattern = regex.compile(r'\X', regex.UNICODE)
        return pattern.findall(text)
    except ImportError:
        # Fallback: използвай простите Unicode символи (не е идеално)
        # За пълна поддръжка инсталирай regex: pip install regex
        return list(text)


def grapheme_length(text: str) -> int:
    """
    Връща дължината на текста в графемни клъстери.
    
    Args:
        text: Текст за измерване
        
    Returns:
        Брой графемни клъстери
        
    Example:
        >>> grapheme_length("е\u0301")  # e + combining acute
        1
        >>> grapheme_length("ако")
        3
    """
    return len(grapheme_clusters(text))


def grapheme_slice(text: str, start: int, end: int | None = None) -> str:
    """
    Взима срез от текст по графемни клъстери.
    
    Args:
        text: Текст за рязане
        start: Начален индекс (в графемни клъстери)
        end: Краен индекс (в графемни клъстери, опционално)
        
    Returns:
        Срез от текста
        
    Example:
        >>> grapheme_slice("ако", 0, 2)
        'ак'
        >>> grapheme_slice("е\u0301", 0, 1)  # e + combining acute
        'é'
    """
    clusters = grapheme_clusters(text)
    if end is None:
        return ''.join(clusters[start:])
    return ''.join(clusters[start:end])


def sort_bulgarian(texts: list[str]) -> list[str]:
    """
    Сортира списък от низове по българска азбучна подредба.
    
    Използва locale.strxfrm за българска подредба.
    Трябва да имаш инсталиран babel или настройка на locale.
    
    Args:
        texts: Списък от низове за сортиране
        
    Returns:
        Сортиран списък
        
    Example:
        >>> sort_bulgarian(["я", "а", "б"])
        ['а', 'б', 'я']
    """
    try:
        import locale
        # Опитай се да зададеш българска локализация
        try:
            locale.setlocale(locale.LC_ALL, 'bg_BG.UTF-8')
        except locale.Error:
            try:
                locale.setlocale(locale.LC_ALL, 'bg_BG')
            except locale.Error:
                # Fallback: използвай системната локализация
                pass
        
        # Сортирай използвайки strxfrm за правилна подредба
        return sorted(texts, key=locale.strxfrm)
    except ImportError:
        # Fallback: обикновено сортиране (не е идеално за българска подредба)
        return sorted(texts)
