#!/usr/bin/env python3
"""
Скрипт за поправка на английски ключови думи в примерите.
Заменя всички английски ключови думи с български еквиваленти.
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple

# Мапинг от английски към български ключови думи
KEYWORD_MAPPING = {
    # Основни ключови думи
    r'\bprint\b': 'печат',
    r'\bPrint\b': 'печат',
    r'\bPRINT\b': 'печат',
    r'\bПечат\b': 'печат',  # Поправка на главна буква
    r'\bПечати\b': 'печат',  # Поправка на стара форма
    # Функции - заменяме с малки букви
    r'\bКъмНиз\b': 'към_низ',
    r'\bДължина\b': 'дължина',
    r'\bЕлемент\b': 'елемент',
    r'\bЗакръгли\b': 'закръгли',
    r'\bfunction\b': 'функция',
    r'\bFunction\b': 'функция',
    r'\bFUNCTION\b': 'функция',
    r'\breturn\b': 'върни',
    r'\bReturn\b': 'върни',
    r'\bRETURN\b': 'върни',
    r'\bif\b': 'ако',
    r'\bIf\b': 'ако',
    r'\bIF\b': 'ако',
    r'\belse\b': 'иначе',
    r'\bElse\b': 'иначе',
    r'\bELSE\b': 'иначе',
    r'\bwhile\b': 'докато',
    r'\bWhile\b': 'докато',
    r'\bWHILE\b': 'докато',
    r'\bfor\b': 'за',
    r'\bFor\b': 'за',
    r'\bFOR\b': 'за',
    r'\blet\b': 'нека',
    r'\bLet\b': 'нека',
    r'\bLET\b': 'нека',
    r'\bvar\b': 'нека',
    r'\bVar\b': 'нека',
    r'\bVAR\b': 'нека',
    r'\bconst\b': 'константа',
    r'\bConst\b': 'константа',
    r'\bCONST\b': 'константа',
    r'\bend\b': 'край',
    r'\bEnd\b': 'край',
    r'\bEND\b': 'край',
    r'\btry\b': 'опитай',
    r'\bTry\b': 'опитай',
    r'\bTRY\b': 'опитай',
    r'\bcatch\b': 'хвани',
    r'\bCatch\b': 'хвани',
    r'\bCATCH\b': 'хвани',
    r'\bthrow\b': 'хвърли',
    r'\bThrow\b': 'хвърли',
    r'\bTHROW\b': 'хвърли',
    r'\bimport\b': 'импортирай',
    r'\bImport\b': 'импортирай',
    r'\bIMPORT\b': 'импортирай',
    r'\bfrom\b': 'от',
    r'\bFrom\b': 'от',
    r'\bFROM\b': 'от',
    r'\bclass\b': 'клас',
    r'\bClass\b': 'клас',
    r'\bCLASS\b': 'клас',
    r'\bdef\b': 'функция',
    r'\bDef\b': 'функция',
    r'\bDEF\b': 'функция',
    # Логически оператори
    r'\band\b': 'и',
    r'\bAnd\b': 'и',
    r'\bAND\b': 'и',
    r'\bor\b': 'или',
    r'\bOr\b': 'или',
    r'\bOR\b': 'или',
    r'\bnot\b': 'не',
    r'\bNot\b': 'не',
    r'\bNOT\b': 'не',
    # Булеви стойности
    r'\btrue\b': 'истина',
    r'\bTrue\b': 'истина',
    r'\bTRUE\b': 'истина',
    r'\bfalse\b': 'лъжа',
    r'\bFalse\b': 'лъжа',
    r'\bFALSE\b': 'лъжа',
    r'\bNone\b': 'нищо',
    r'\bNONE\b': 'нищо',
    r'\bnull\b': 'неопределено',
    r'\bNull\b': 'неопределено',
    r'\bNULL\b': 'неопределено',
    # Контролни структури
    r'\bbreak\b': 'прекъсни',
    r'\bBreak\b': 'прекъсни',
    r'\bBREAK\b': 'прекъсни',
    r'\bcontinue\b': 'продължи',
    r'\bContinue\b': 'продължи',
    r'\bCONTINUE\b': 'продължи',
    # Други
    r'\bin\b': 'в',
    r'\bIn\b': 'в',
    r'\bIN\b': 'в',
    r'\bthen\b': 'тогава',
    r'\bThen\b': 'тогава',
    r'\bTHEN\b': 'тогава',
    r'\bto\b': 'до',
    r'\bTo\b': 'до',
    r'\bTO\b': 'до',
}

# Специални случаи - фразови ключови думи
PHRASAL_REPLACEMENTS = [
    (r'\bfunction\s*\(', 'функция('),
    (r'\bend\s+function\b', 'край функция'),
    (r'\bend\s+if\b', 'край ако'),
    (r'\bend\s+while\b', 'край докато'),
    (r'\bend\s+for\b', 'край за'),
    (r'\bend\s+try\b', 'край опитай'),
    (r'\belse\s+if\b', 'иначе ако'),
    (r'\breturn\s+', 'върни '),
]

def fix_file(filepath: Path) -> Tuple[bool, List[str]]:
    """
    Поправя файл, заменяйки английски ключови думи с български.
    Връща (modified, changes_made)
    """
    try:
        content = filepath.read_text(encoding='utf-8')
        original_content = content
        changes = []
        
        # Прилагаме фразовите заменки първо
        for pattern, replacement in PHRASAL_REPLACEMENTS:
            if re.search(pattern, content, re.IGNORECASE):
                new_content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
                if new_content != content:
                    changes.append(f"  - {pattern} -> {replacement}")
                    content = new_content
        
        # Прилагаме обикновените заменки
        for pattern, replacement in KEYWORD_MAPPING.items():
            if re.search(pattern, content):
                new_content = re.sub(pattern, replacement, content)
                if new_content != content:
                    changes.append(f"  - {pattern} -> {replacement}")
                    content = new_content
        
        # Записваме само ако има промени
        if content != original_content:
            filepath.write_text(content, encoding='utf-8')
            return True, changes
        
        return False, []
    except Exception as e:
        return False, [f"ERROR: {e}"]

def main():
    """Главна функция."""
    project_root = Path(__file__).parent.parent
    examples_dir = project_root / "examples"
    
    if not examples_dir.exists():
        print(f"❌ Директорията {examples_dir} не съществува!")
        return 1
    
    print("🔍 Търсене на .zhar файлове с английски ключови думи...")
    
    # Намиране на всички .zhar файлове
    zhar_files = []
    for root, dirs, files in os.walk(examples_dir):
        dirs[:] = [d for d in dirs if 'backup' not in d.lower() and 'build' not in d.lower()]
        for file in files:
            if file.endswith('.zhar') and 'backup' not in file.lower():
                zhar_files.append(Path(root) / file)
    
    print(f"📋 Намерени {len(zhar_files)} .zhar файла\n")
    print("=" * 80)
    print("Поправка на английски ключови думи...")
    print("=" * 80)
    
    fixed_count = 0
    total_changes = 0
    
    for zhar_file in sorted(zhar_files):
        modified, changes = fix_file(zhar_file)
        if modified:
            fixed_count += 1
            total_changes += len(changes)
            rel_path = zhar_file.relative_to(examples_dir)
            print(f"✅ {rel_path} ({len(changes)} промени)")
            if len(changes) <= 5:
                for change in changes:
                    print(change)
    
    print("\n" + "=" * 80)
    print("РЕЗУЛТАТИ")
    print("=" * 80)
    print(f"✅ Поправени файлове: {fixed_count}/{len(zhar_files)}")
    print(f"📝 Общо промени: {total_changes}")
    
    return 0

if __name__ == "__main__":
    import os
    import sys
    sys.exit(main())

