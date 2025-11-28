"""
Unicode утилити за ЖАР 3.0.2 – Cyrillic Core Hardening

- UTF-8 кодиране
- NFC нормализация (използва unicodedata.normalize('NFC', s))
- Unicode-осведомени операции
- Собствени функции за букви/цифри (не разчита на isalpha/isalnum)
- XID идентификатори (UAX #31)
- Confusable detection (UTS #39)

Всички функции използват стандартната unicodedata библиотека на Python
за правилна обработка на Unicode данни.

Версия: 3.0.2
"""

from unicodedata import normalize, category
from typing import Set, Tuple, Optional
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


# =============================================================================
# ЖАР 3.0.2 – Cyrillic Core Hardening: Confusable Detection (UTS #39)
# =============================================================================

# Confusable mappings: Cyrillic -> Latin (визуално идентични символи)
# Базирано на Unicode Security Mechanisms (UTS #39)
CYRILLIC_TO_LATIN_CONFUSABLES: dict[str, str] = {
    # Lowercase
    'а': 'a',  # U+0430 -> U+0061
    'с': 'c',  # U+0441 -> U+0063
    'е': 'e',  # U+0435 -> U+0065
    'і': 'i',  # U+0456 -> U+0069 (Ukrainian)
    'о': 'o',  # U+043E -> U+006F
    'р': 'p',  # U+0440 -> U+0070
    'х': 'x',  # U+0445 -> U+0078
    'у': 'y',  # U+0443 -> U+0079
    'ј': 'j',  # U+0458 -> U+006A (Serbian/Macedonian)
    'ѕ': 's',  # U+0455 -> U+0073 (Macedonian)
    
    # Uppercase
    'А': 'A',  # U+0410 -> U+0041
    'В': 'B',  # U+0412 -> U+0042
    'С': 'C',  # U+0421 -> U+0043
    'Е': 'E',  # U+0415 -> U+0045
    'Н': 'H',  # U+041D -> U+0048
    'І': 'I',  # U+0406 -> U+0049 (Ukrainian)
    'К': 'K',  # U+041A -> U+004B
    'М': 'M',  # U+041C -> U+004D
    'О': 'O',  # U+041E -> U+004F
    'Р': 'P',  # U+0420 -> U+0050
    'Т': 'T',  # U+0422 -> U+0054
    'Х': 'X',  # U+0425 -> U+0058
    'У': 'Y',  # U+0423 -> U+0059 (визуално подобен)
}

# Reverse mapping: Latin -> Cyrillic
LATIN_TO_CYRILLIC_CONFUSABLES: dict[str, str] = {
    v: k for k, v in CYRILLIC_TO_LATIN_CONFUSABLES.items()
}

# All confusable characters
ALL_CONFUSABLES: Set[str] = set(CYRILLIC_TO_LATIN_CONFUSABLES.keys()) | set(LATIN_TO_CYRILLIC_CONFUSABLES.keys())


def get_script(char: str) -> str:
    """
    Определя скрипта (азбуката) на символ.
    
    Args:
        char: Един символ
        
    Returns:
        Име на скрипта: 'Cyrillic', 'Latin', 'Common', 'Unknown'
        
    Example:
        >>> get_script('а')
        'Cyrillic'
        >>> get_script('a')
        'Latin'
    """
    if not char:
        return 'Unknown'
    
    code = ord(char)
    
    # Кирилица (основна)
    if 0x0400 <= code <= 0x04FF:
        return 'Cyrillic'
    # Кирилица (допълнителни блокове)
    if 0x0500 <= code <= 0x052F:  # Cyrillic Supplement
        return 'Cyrillic'
    if 0x2DE0 <= code <= 0x2DFF:  # Cyrillic Extended-A
        return 'Cyrillic'
    if 0xA640 <= code <= 0xA69F:  # Cyrillic Extended-B
        return 'Cyrillic'
    if 0x1C80 <= code <= 0x1C8F:  # Cyrillic Extended-C
        return 'Cyrillic'
    
    # Латиница
    if 0x0041 <= code <= 0x005A:  # A-Z
        return 'Latin'
    if 0x0061 <= code <= 0x007A:  # a-z
        return 'Latin'
    if 0x00C0 <= code <= 0x024F:  # Latin Extended
        return 'Latin'
    
    # Common (цифри, препинателни знаци, символи)
    if 0x0030 <= code <= 0x0039:  # 0-9
        return 'Common'
    if char in '_':
        return 'Common'
    
    # Други скриптове
    cat = category(char)
    if cat.startswith('L'):
        return 'Other_Letter'
    if cat.startswith('N'):
        return 'Common'
    if cat.startswith('P') or cat.startswith('S'):
        return 'Common'
    
    return 'Unknown'


def get_identifier_scripts(identifier: str) -> Set[str]:
    """
    Връща множеството от скриптове, използвани в идентификатор.
    
    Args:
        identifier: Идентификатор за анализ
        
    Returns:
        Множество от имена на скриптове
        
    Example:
        >>> get_identifier_scripts("българска")
        {'Cyrillic'}
        >>> get_identifier_scripts("mixed123")
        {'Latin', 'Common'}
        >>> get_identifier_scripts("myПроменлива")
        {'Latin', 'Cyrillic'}
    """
    scripts = set()
    for char in identifier:
        script = get_script(char)
        if script not in ('Common', 'Unknown'):
            scripts.add(script)
    return scripts


def is_mixed_script(identifier: str) -> bool:
    """
    Проверява дали идентификаторът смесва различни азбуки.
    
    Args:
        identifier: Идентификатор за проверка
        
    Returns:
        True ако има смесване на азбуки (напр. латиница + кирилица)
        
    Example:
        >>> is_mixed_script("myПроменлива")
        True
        >>> is_mixed_script("българска")
        False
    """
    scripts = get_identifier_scripts(identifier)
    # Игнорираме 'Common' (цифри, _)
    letter_scripts = scripts - {'Common', 'Unknown'}
    return len(letter_scripts) > 1


def has_confusable_chars(identifier: str) -> bool:
    """
    Проверява дали идентификаторът съдържа confusable символи.
    
    Confusable символи са подозрителни само когато текстът е със смесени азбуки
    или съдържа кирилски символи които приличат на латински в предимно латински контекст.
    
    Args:
        identifier: Идентификатор за проверка
        
    Returns:
        True ако съдържа confusable символи в подозрителен контекст
        
    Example:
        >>> has_confusable_chars("dаta")  # кирилско 'а' в латински контекст
        True
        >>> has_confusable_chars("data")  # само латиница
        False
        >>> has_confusable_chars("дата")  # само кирилица
        False
    """
    # Ако текстът не е със смесени азбуки, няма проблем с confusables
    if not is_mixed_script(identifier):
        return False
    
    # При смесени азбуки, проверяваме за кирилски confusables
    for char in identifier:
        if char in CYRILLIC_TO_LATIN_CONFUSABLES:
            return True
    return False


def find_confusables(identifier: str) -> list[Tuple[int, str, str, str]]:
    """
    Намира confusable символи в идентификатор.
    
    Args:
        identifier: Идентификатор за анализ
        
    Returns:
        Списък от tuple-и: (позиция, символ, скрипт, confusable_equivalent)
        
    Example:
        >>> find_confusables("dаta")  # кирилско 'а'
        [(1, 'а', 'Cyrillic', 'a')]
    """
    result = []
    for i, char in enumerate(identifier):
        if char in CYRILLIC_TO_LATIN_CONFUSABLES:
            result.append((i, char, 'Cyrillic', CYRILLIC_TO_LATIN_CONFUSABLES[char]))
        elif char in LATIN_TO_CYRILLIC_CONFUSABLES:
            result.append((i, char, 'Latin', LATIN_TO_CYRILLIC_CONFUSABLES[char]))
    return result


def detect_homoglyph_attack(identifier: str) -> Optional[str]:
    """
    Детектира потенциална homoglyph атака.
    
    Homoglyph атака е когато визуално идентичен символ от друга азбука
    се използва за да се маскира различен идентификатор.
    
    Args:
        identifier: Идентификатор за проверка
        
    Returns:
        Съобщение за грешка или None ако няма проблем
        
    Example:
        >>> detect_homoglyph_attack("dаta")  # кирилско 'а'
        "Внимание: идентификаторът 'dаta' съдържа кирилския символ 'а' (U+0430) на позиция 1, който изглежда като латинското 'a'"
    """
    scripts = get_identifier_scripts(identifier)
    
    # Ако е само един скрипт, няма проблем
    if len(scripts) <= 1:
        return None
    
    # Намери confusable символи
    confusables = find_confusables(identifier)
    if not confusables:
        return None
    
    # Генерирай предупреждение
    warnings = []
    for pos, char, script, equiv in confusables:
        code_point = f"U+{ord(char):04X}"
        script_bg = 'кирилския' if script == 'Cyrillic' else 'латинския'
        equiv_script = 'латинското' if script == 'Cyrillic' else 'кирилското'
        warnings.append(
            f"{script_bg} символ '{char}' ({code_point}) на позиция {pos}, "
            f"който изглежда като {equiv_script} '{equiv}'"
        )
    
    if warnings:
        return f"Внимание: идентификаторът '{identifier}' съдържа {'; '.join(warnings)}"
    
    return None


def normalize_confusables_to_ascii(identifier: str) -> str:
    """
    Нормализира confusable символи към техните ASCII еквиваленти.
    
    Полезно за сравнение на идентификатори за подобни имена.
    
    Args:
        identifier: Идентификатор за нормализиране
        
    Returns:
        Идентификатор с confusables заменени с ASCII
        
    Example:
        >>> normalize_confusables_to_ascii("dаta")  # кирилско 'а'
        'data'
    """
    result = []
    for char in identifier:
        if char in CYRILLIC_TO_LATIN_CONFUSABLES:
            result.append(CYRILLIC_TO_LATIN_CONFUSABLES[char])
        else:
            result.append(char)
    return ''.join(result)


def check_identifier_security(identifier: str, strict: bool = False) -> Tuple[bool, Optional[str]]:
    """
    Проверява идентификатор за сигурностни проблеми.
    
    Args:
        identifier: Идентификатор за проверка
        strict: Ако е True, смесване на скриптове е грешка
        
    Returns:
        Tuple (is_valid, error_message)
        
    Example:
        >>> check_identifier_security("българска")
        (True, None)
        >>> check_identifier_security("dаta", strict=True)
        (False, "Идентификаторът смесва различни азбуки")
    """
    # Първо провери за валиден идентификатор
    if not is_valid_identifier(identifier):
        return False, f"Невалиден идентификатор: '{identifier}'"
    
    # Провери за homoglyph атака
    attack = detect_homoglyph_attack(identifier)
    if attack:
        if strict:
            return False, attack.replace("Внимание:", "Грешка:")
        # В non-strict режим връщаме предупреждение но е валидно
        # (caller може да логне warning)
    
    # Провери за смесени скриптове
    if is_mixed_script(identifier):
        if strict:
            return False, f"Идентификаторът '{identifier}' смесва различни азбуки (Cyrillic + Latin)"
    
    return True, attack  # attack може да е None или warning


# =============================================================================
# XID Identifier Functions (UAX #31 compliance)
# =============================================================================

def is_xid_start(char: str) -> bool:
    """
    Проверява дали символът може да започва XID идентификатор (UAX #31).
    
    XID_Start включва:
    - Lu (Uppercase Letter)
    - Ll (Lowercase Letter)  
    - Lt (Titlecase Letter)
    - Lm (Modifier Letter)
    - Lo (Other Letter)
    - Nl (Letter Number)
    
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
    return cat in {'Lu', 'Ll', 'Lt', 'Lm', 'Lo', 'Nl'}


def is_xid_continue(char: str) -> bool:
    """
    Проверява дали символът може да продължава XID идентификатор (UAX #31).
    
    XID_Continue включва:
    - Всички от XID_Start
    - Nd (Decimal Number)
    - Mn (Nonspacing Mark)
    - Mc (Spacing Combining Mark)
    - Pc (Connector Punctuation)
    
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
    return cat in {'Lu', 'Ll', 'Lt', 'Lm', 'Lo', 'Nl', 'Nd', 'Mn', 'Mc', 'Pc'}


# Aliases за съвместимост
is_identifier_start = is_xid_start
is_identifier_continue = is_xid_continue
is_identifier_part = is_xid_continue  # Alias
