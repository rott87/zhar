# Auto-generated from keywords.yaml
# DO NOT EDIT MANUALLY

from core.unicode_utils import normalize_to_nfc
from typing import List, Tuple, Optional

# Фразови ключови думи с интервали (след NFC нормализация)
PHRASAL_KEYWORDS: List[Tuple[List[str], str]] = [
    (["иначе", "ако"], "KW_ELIF"),  # иначе_ако
    (["със", "стъпка"], "KW_STEP"),  # със_стъпка
    (["край", "функция"], "KW_ENDFUNC"),  # крайфункция
    (["край", "ако"], "KW_ENDIF"),  # крайако
    (["край", "докато"], "KW_ENDWHILE"),  # крайдокато
    (["край", "модул"], "KW_ENDMODULE"),  # краймодул
]

# Кеш за нормализирани фразови ключови думи
_normalized_phrasal_keywords: Optional[dict] = None


def get_phrasal_keywords() -> dict:
    """Връща нормализирани фразови ключови думи."""
    global _normalized_phrasal_keywords
    
    if _normalized_phrasal_keywords is None:
        _normalized_phrasal_keywords = {}
        for words, token in PHRASAL_KEYWORDS:
            normalized_words = tuple(normalize_to_nfc(word) for word in words)
            _normalized_phrasal_keywords[normalized_words] = token
    
    return _normalized_phrasal_keywords


def check_phrasal_keyword(tokens: List[Tuple[str, str, int]], start_idx: int) -> Optional[Tuple[str, int]]:
    """Проверява дали последователност от токени формира фразова ключова дума."""
    phrasal_keywords = get_phrasal_keywords()
    
    words = []
    idx = start_idx
    
    # Пропусни начален whitespace
    while idx < len(tokens) and tokens[idx][0] == "WS":
        idx += 1
    
    # Събирай ID токени и whitespace
    while idx < len(tokens):
        kind, val, pos = tokens[idx]
        
        if kind == "ID":
            normalized = normalize_to_nfc(val)
            words.append(normalized)
            idx += 1
            
            # Пропусни whitespace след ID
            while idx < len(tokens) and tokens[idx][0] == "WS":
                idx += 1
            
            # Проверка за фразова ключова дума
            words_tuple = tuple(words)
            if words_tuple in phrasal_keywords:
                total_consumed = idx - start_idx
                return (phrasal_keywords[words_tuple], total_consumed)
        elif kind == "WS":
            idx += 1
        else:
            break
    
    return None
