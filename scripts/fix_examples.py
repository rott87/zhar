#!/usr/bin/env python3
"""
Скрипт за автоматично поправяне на примерите
"""
import os
import re
import glob

def fix_imports(content):
    """Поправя импортиране от функция към statement"""
    # Заменя нека X = импортирай("Y") с импортирай "Y"
    pattern = r'нека\s+\w+\s*=\s*импортирай\("([^"]+)"\)'
    replacement = r'импортирай "\1"'
    content = re.sub(pattern, replacement, content)
    return content

def fix_ternary_operator(content):
    """Поправя ternary operator ? : към ако-тогава-иначе"""
    # Заменя X ? Y : Z с ако X тогава Y иначе Z
    pattern = r'([^?]+)\s*\?\s*([^:]+)\s*:\s*([^\n]+)'
    def replace_ternary(match):
        condition = match.group(1).strip()
        true_val = match.group(2).strip()
        false_val = match.group(3).strip()
        return f'ако {condition} тогава {true_val} иначе {false_val}'
    
    # Трябва да правим това по-внимателно за да не счупим неща
    # Първо заменяме в Печат() извиквания
    content = re.sub(
        r'Печат\(([^)]+)\s*\?\s*([^:]+)\s*:\s*([^)]+)\)',
        lambda m: f'Печат(ако {m.group(1).strip()} тогава {m.group(2).strip()} иначе {m.group(3).strip()})',
        content
    )
    
    # После заменяме в нека X = Y ? Z : W
    content = re.sub(
        r'нека\s+(\w+)\s*=\s*([^?]+)\s*\?\s*([^:]+)\s*:\s*([^\n]+)',
        lambda m: f'нека {m.group(1)} = ако {m.group(2).strip()} тогава {m.group(3).strip()} иначе {m.group(4).strip()}',
        content
    )
    
    return content

def fix_file(filepath):
    """Поправя един файл"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        content = fix_imports(content)
        content = fix_ternary_operator(content)
        
        if content != original:
            # Създаваме backup
            backup_path = filepath + '.autofix_backup'
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(original)
            
            # Записваме поправения файл
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"✓ Поправен: {filepath}")
            return True
        return False
    except Exception as e:
        print(f"✗ Грешка при {filepath}: {e}")
        return False

def main():
    """Главна функция"""
    examples_dir = os.path.join(os.path.dirname(__file__), 'examples')
    
    # Намираме всички .zhar файлове (без backup файлове)
    zhar_files = []
    for root, dirs, files in os.walk(examples_dir):
        for file in files:
            if file.endswith('.zhar') and not file.endswith('.backup') and not file.endswith('.autofix_backup'):
                zhar_files.append(os.path.join(root, file))
    
    print(f"Намерени {len(zhar_files)} .zhar файла")
    
    fixed = 0
    for filepath in zhar_files:
        if fix_file(filepath):
            fixed += 1
    
    print(f"\nПоправени {fixed} файла от {len(zhar_files)}")

if __name__ == '__main__':
    main()

