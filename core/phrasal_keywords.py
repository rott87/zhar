"""
Поддръжка за фразови ключови думи с интервали
Фразовите ключови думи се нормализират до NFC преди проверка
"""

from core.unicode_utils import normalize_to_nfc
from typing import List, Tuple, Optional

# Фразови ключови думи с интервали (след NFC нормализация)
# Формат: списък от думи, които формират ключова дума
PHRASAL_KEYWORDS: List[Tuple[List[str], str]] = [
    # Пример: "иначе ако" → "KW_ELIF"
    (["иначе", "ако"], "KW_ELIF"),
    (["край", "функция"], "KW_ENDFUNC"),
    (["край", "ако"], "KW_ENDIF"),
    (["край", "докато"], "KW_ENDWHILE"),
    (["край", "модул"], "KW_ENDMODULE"),
    (["със", "стъпка"], "KW_STEP"),
    # Може да се добавят още фразови ключови думи тук
]

# Кеш за нормализирани фразови ключови думи
_normalized_phrasal_keywords: Optional[dict] = None


def get_phrasal_keywords() -> dict:
    """
    Връща нормализирани фразови ключови думи.
    
    Returns:
        Речник с ключ: tuple от думи (нормализирани до NFC), стойност: токен
    """
    global _normalized_phrasal_keywords
    
    if _normalized_phrasal_keywords is None:
        _normalized_phrasal_keywords = {}
        for words, token in PHRASAL_KEYWORDS:
            # Нормализирай всяка дума до NFC
            normalized_words = tuple(normalize_to_nfc(word) for word in words)
            _normalized_phrasal_keywords[normalized_words] = token
    
    return _normalized_phrasal_keywords


def check_phrasal_keyword(tokens: List[Tuple[str, str, int]], start_idx: int) -> Optional[Tuple[str, int]]:
    """
    Проверява дали последователност от токени формира фразова ключова дума.
    
    Фразовите ключови думи могат да съдържат интервали между думите.
    Всички думи се нормализират до NFC преди проверка.
    
    Args:
        tokens: Списък с токени (kind, value, position)
        start_idx: Индекс на първия токен за проверка
        
    Returns:
        Tuple с (токен, брой токени) ако е намерена фразова ключова дума, None иначе
    """
    phrasal_keywords = get_phrasal_keywords()
    
    # Събираме последователни ID токени, пропускайки whitespace
    words = []
    idx = start_idx
    
    # Пропусни начален whitespace
    while idx < len(tokens) and tokens[idx][0] == "WS":
        idx += 1
    
    # Събирай ID токени и whitespace
    while idx < len(tokens):
        kind, val, pos = tokens[idx]
        
        if kind == "ID":
            # Нормализирай до NFC
            normalized = normalize_to_nfc(val)
            words.append(normalized)
            idx += 1
            
            # Пропусни whitespace след ID
            while idx < len(tokens) and tokens[idx][0] == "WS":
                idx += 1
            
            # Проверка за фразова ключова дума след всяка дума
            words_tuple = tuple(words)
            if words_tuple in phrasal_keywords:
                # Върни общия брой токени (ID + whitespace)
                total_consumed = idx - start_idx
                return (phrasal_keywords[words_tuple], total_consumed)
        elif kind == "WS":
            # Пропусни whitespace между думите
            idx += 1
        else:
            # Не е ID или whitespace - спри проверката
            break
    
    return None
