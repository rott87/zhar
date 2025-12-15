#!/usr/bin/env python3
"""
Unicode валидатор за build/config файлове.

Проверява:
- NFC нормализация (всички файлове трябва да са в NFC форма)
- Забрана на confusables (визуално подобни символи от различни азбуки)
- Strict allowlist за разрешени символи (опционално)

Използва се за:
- pyproject.toml
- CI yaml файлове (.github/workflows/*.yml)
- Registry policies
- Други config файлове
"""

import argparse
import sys
from pathlib import Path
from typing import List, Tuple, Optional
from unicodedata import normalize, category
import re

# Confusables mapping (Cyrillic -> Latin)
CYRILLIC_TO_LATIN_CONFUSABLES = {
    'а': 'a',  # U+0430 -> U+0061
    'е': 'e',  # U+0435 -> U+0065
    'о': 'o',  # U+043E -> U+006F
    'р': 'p',  # U+0440 -> U+0070
    'с': 'c',  # U+0441 -> U+0063
    'у': 'y',  # U+0443 -> U+0079
    'х': 'x',  # U+0445 -> U+0078
    'А': 'A',  # U+0410 -> U+0041
    'В': 'B',  # U+0412 -> U+0042
    'Е': 'E',  # U+0415 -> U+0045
    'К': 'K',  # U+041A -> U+004B
    'М': 'M',  # U+041C -> U+004D
    'Н': 'H',  # U+041D -> U+0048
    'О': 'O',  # U+041E -> U+004F
    'Р': 'P',  # U+0420 -> U+0050
    'С': 'C',  # U+0421 -> U+0043
    'Т': 'T',  # U+0422 -> U+0054
    'Х': 'X',  # U+0425 -> U+0058
}

# Strict allowlist за config файлове (ASCII + разрешени Unicode символи)
# По подразбиране: ASCII + кирилица за коментари/описания
ALLOWED_UNICODE_CATEGORIES = {
    # ASCII контролни символи
    'Cc',  # Control
    # ASCII печатаеми
    'Lu', 'Ll', 'Lt', 'Lm', 'Lo',  # Letters
    'Nd', 'Nl', 'No',  # Numbers
    'Pc', 'Pd', 'Ps', 'Pe', 'Pi', 'Pf', 'Po',  # Punctuation
    'Sm', 'Sc', 'Sk', 'So',  # Symbols
    'Zs', 'Zl', 'Zp',  # Separators
    # Кирилица (за коментари и описания)
    # U+0400-U+04FF: Cyrillic
    # U+0500-U+052F: Cyrillic Supplement
}


class UnicodeValidationError(Exception):
    """Грешка при Unicode валидация."""
    pass


def is_nfc(text: str) -> bool:
    """Проверява дали текстът е в NFC форма."""
    return text == normalize('NFC', text)


def has_confusables(text: str) -> List[Tuple[int, str, str]]:
    """Намира confusables в текста.
    
    Returns:
        List of (position, cyrillic_char, latin_equivalent)
    """
    confusables = []
    for i, char in enumerate(text):
        if char in CYRILLIC_TO_LATIN_CONFUSABLES:
            # Проверяваме дали има латински еквивалент в същия контекст
            latin_eq = CYRILLIC_TO_LATIN_CONFUSABLES[char]
            # Проверяваме дали има смесване на азбуки в близък контекст
            context_start = max(0, i - 5)
            context_end = min(len(text), i + 5)
            context = text[context_start:context_end]
            
            # Ако има латински букви в контекста, това е confusable
            if any(c.isalpha() and ord(c) < 0x80 for c in context):
                confusables.append((i, char, latin_eq))
    
    return confusables


def validate_file_unicode(
    filepath: Path,
    strict_allowlist: bool = False,
    fail_on_confusables: bool = True
) -> Tuple[bool, List[str]]:
    """Валидира Unicode в файл.
    
    Args:
        filepath: Път към файла
        strict_allowlist: Дали да използва strict allowlist
        fail_on_confusables: Дали да fail-ва при confusables
        
    Returns:
        (is_valid, list_of_errors)
    """
    errors = []
    
    try:
        content = filepath.read_text(encoding='utf-8')
    except UnicodeDecodeError as e:
        errors.append(f"Файлът не е валиден UTF-8: {e}")
        return False, errors
    except Exception as e:
        errors.append(f"Грешка при четене на файла: {e}")
        return False, errors
    
    # Проверка 1: NFC нормализация
    if not is_nfc(content):
        nfc_content = normalize('NFC', content)
        if content != nfc_content:
            errors.append(
                f"Файлът не е в NFC форма. "
                f"Използвайте: unicodedata.normalize('NFC', text)"
            )
    
    # Проверка 2: Confusables
    if fail_on_confusables:
        confusables = has_confusables(content)
        if confusables:
            for pos, cyr_char, lat_eq in confusables:
                line_num = content[:pos].count('\n') + 1
                col_num = pos - content[:pos].rfind('\n')
                errors.append(
                    f"Confusable намерен на ред {line_num}, колона {col_num}: "
                    f"'{cyr_char}' (U+{ord(cyr_char):04X}, кирилица) може да се обърка с "
                    f"'{lat_eq}' (U+{ord(lat_eq):04X}, латиница). "
                    f"Използвайте само една азбука в config файлове."
                )
    
    # Проверка 3: Strict allowlist (опционално)
    if strict_allowlist:
        for i, char in enumerate(content):
            # Пропускаме whitespace и контролни символи
            if char.isspace() or category(char) == 'Cc':
                continue
            
            # Проверяваме дали е в allowlist
            char_cat = category(char)
            code_point = ord(char)
            
            # ASCII е винаги разрешен
            if code_point < 0x80:
                continue
            
            # Проверяваме дали е в разрешените категории
            if char_cat not in ALLOWED_UNICODE_CATEGORIES:
                line_num = content[:i].count('\n') + 1
                col_num = i - content[:i].rfind('\n')
                errors.append(
                    f"Неразрешен Unicode символ на ред {line_num}, колона {col_num}: "
                    f"'{char}' (U+{code_point:04X}, категория {char_cat}). "
                    f"Config файлове трябва да използват само ASCII + разрешена кирилица."
                )
    
    return len(errors) == 0, errors


def main():
    parser = argparse.ArgumentParser(
        description="Валидира Unicode в build/config файлове"
    )
    parser.add_argument(
        "files",
        nargs="+",
        type=Path,
        help="Файлове за валидация"
    )
    parser.add_argument(
        "--strict-allowlist",
        action="store_true",
        help="Използвай strict allowlist за Unicode символи"
    )
    parser.add_argument(
        "--allow-confusables",
        action="store_true",
        help="Позволи confusables (по подразбиране: забранени)"
    )
    parser.add_argument(
        "--fix-nfc",
        action="store_true",
        help="Автоматично поправи NFC нормализация (overwrite файла)"
    )
    
    args = parser.parse_args()
    
    all_valid = True
    all_errors = []
    
    for filepath in args.files:
        if not filepath.exists():
            print(f"⚠️  Файлът не съществува: {filepath}", file=sys.stderr)
            all_valid = False
            continue
        
        is_valid, errors = validate_file_unicode(
            filepath,
            strict_allowlist=args.strict_allowlist,
            fail_on_confusables=not args.allow_confusables
        )
        
        if not is_valid:
            all_valid = False
            print(f"❌ {filepath}:", file=sys.stderr)
            for error in errors:
                print(f"   {error}", file=sys.stderr)
            all_errors.extend([(filepath, e) for e in errors])
            
            # Автоматично поправяне на NFC
            if args.fix_nfc:
                try:
                    content = filepath.read_text(encoding='utf-8')
                    nfc_content = normalize('NFC', content)
                    if content != nfc_content:
                        filepath.write_text(nfc_content, encoding='utf-8')
                        print(f"   ✅ Поправен NFC: {filepath}", file=sys.stderr)
                except Exception as e:
                    print(f"   ⚠️  Грешка при поправяне: {e}", file=sys.stderr)
        else:
            print(f"✅ {filepath}: Валиден Unicode")
    
    if not all_valid:
        print(f"\n❌ Намерени {len(all_errors)} Unicode проблеми", file=sys.stderr)
        sys.exit(1)
    else:
        print(f"\n✅ Всички файлове са валидни")
        sys.exit(0)


if __name__ == "__main__":
    main()

