#!/usr/bin/env python3
"""
Скрипт за поправка на синтактични проблеми:
1. Заменя `край` с `}` на края на блокове
2. Заменя ключови думи като имена на променливи с алтернативни имена
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple

# Мапинг на ключови думи към алтернативни имена
KEYWORD_VARIABLE_REPLACEMENTS = {
    'списък': 'списък_данни',
    'обект': 'обект_данни',
    'речник': 'речник_данни',
    'низ': 'низ_данни',  # Ако се използва като променлива
}

def fix_keyword_variables(content: str) -> Tuple[str, List[str]]:
    """
    Заменя ключови думи, използвани като имена на променливи.
    """
    changes = []
    new_content = content
    
    # Заменяме декларации на променливи
    for keyword, replacement in KEYWORD_VARIABLE_REPLACEMENTS.items():
        # Патърн за декларация: нека ключова_дума = ...
        pattern1 = rf'\bнека\s+{keyword}\s*='
        if re.search(pattern1, new_content):
            new_content = re.sub(pattern1, f'нека {replacement} =', new_content)
            changes.append(f"  - нека {keyword} → нека {replacement}")
        
        # Патърн за използване: ключова_дума[...] или ключова_дума.метод()
        # Но само ако не е в декларация
        pattern2 = rf'\b{keyword}\s*\['
        if re.search(pattern2, new_content):
            # Заменяме само ако не е в декларация
            new_content = re.sub(
                rf'(?<!нека\s)(?<!променлива\s)\b{keyword}\b(?=\s*\[)',
                replacement,
                new_content
            )
            if keyword in new_content.split():
                changes.append(f"  - {keyword}[...] → {replacement}[...]")
        
        # Заменяме всички използвания на ключовата дума като променлива
        # Но внимаваме да не заменим в коментари или низове
        lines = new_content.split('\n')
        modified_lines = []
        for line in lines:
            # Пропускаме коментари и низове
            if line.strip().startswith('#') or '"' in line or "'" in line:
                modified_lines.append(line)
                continue
            
            # Заменяме само ако не е в декларация
            if re.search(rf'\bнека\s+{keyword}\s*=', line):
                # Вече е заменено по-горе
                modified_lines.append(line)
            elif re.search(rf'\b{keyword}\b', line) and keyword in KEYWORD_VARIABLE_REPLACEMENTS:
                # Заменяме използванията
                new_line = re.sub(
                    rf'\b{keyword}\b(?=\s*[\[\.\)\,])',
                    replacement,
                    line
                )
                if new_line != line:
                    changes.append(f"  - {keyword} → {replacement} (в използване)")
                modified_lines.append(new_line)
            else:
                modified_lines.append(line)
        
        new_content = '\n'.join(modified_lines)
    
    return new_content, changes

def fix_end_keyword(content: str) -> Tuple[str, List[str]]:
    """
    Заменя `край` с `}` на края на блокове.
    """
    changes = []
    lines = content.split('\n')
    new_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        # Проверяваме дали редът е само `край` или `край` с whitespace
        if re.match(r'^\s*край\s*$', line):
            # Заменяме с `}` с правилната индентация
            indent = len(line) - len(line.lstrip())
            new_lines.append(' ' * indent + '}')
            changes.append(f"  - 'край' → '}}' на ред {i+1}")
        else:
            new_lines.append(line)
        
        i += 1
    
    return '\n'.join(new_lines), changes

def fix_file(filepath: Path) -> Tuple[bool, List[str]]:
    """
    Поправя файл.
    """
    try:
        content = filepath.read_text(encoding='utf-8')
        original_content = content
        all_changes = []
        
        # Поправяме ключови думи като променливи
        content, changes1 = fix_keyword_variables(content)
        all_changes.extend(changes1)
        
        # Поправяме `край` → `}`
        content, changes2 = fix_end_keyword(content)
        all_changes.extend(changes2)
        
        # Записваме само ако има промени
        if content != original_content:
            filepath.write_text(content, encoding='utf-8')
            return True, all_changes
        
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
    
    print("🔍 Търсене на .zhar файлове с синтактични проблеми...")
    
    # Намиране на всички .zhar файлове
    zhar_files = []
    for root, dirs, files in os.walk(examples_dir):
        dirs[:] = [d for d in dirs if 'backup' not in d.lower() and 'build' not in d.lower()]
        for file in files:
            if file.endswith('.zhar') and 'backup' not in file.lower() and 'legacy' not in file.lower():
                zhar_files.append(Path(root) / file)
    
    print(f"📋 Намерени {len(zhar_files)} .zhar файла\n")
    print("=" * 80)
    print("Поправка на синтактични проблеми...")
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
            if len(changes) <= 3:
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

