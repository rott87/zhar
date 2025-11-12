#!/usr/bin/env python3
"""
Автоматично поправяне на ЖАР примери - Phase 2

Поправя:
1. Тернарен оператор `? :` -> `ако ... тогава ... иначе ...`
2. C-style for цикли `за i = 0; i < n; i = i + 1 { }` -> `за i в Диапазон(0, n) { }`
3. Функции с `{ }` синтаксис -> стандартен синтаксис
4. Import statements -> правилен формат
"""

import os
import re
from pathlib import Path
from typing import List, Tuple


def fix_ternary_operator(content: str) -> str:
    """Поправя ternary operator ? : към ако-тогава-иначе"""
    # Pattern: условие ? истинска_стойност : лъжлива_стойност
    # Заменяме с: ако условие тогава истинска_стойност иначе лъжлива_стойност
    
    # Внимателно - трябва да избегнем замяна вътре в string literals
    lines = content.split('\n')
    fixed_lines = []
    
    for line in lines:
        # Пропускаме редове с коментари или strings
        if '#' in line and line.strip().startswith('#'):
            fixed_lines.append(line)
            continue
        
        # Заменяме ternary оператора
        # Паттерн: нещо ? нещо : нещо (но не в string)
        # Използваме по-консервативен подход - заменяме само в assignments
        if '?' in line and ':' in line:
            # Проверяваме дали не е в string
            in_string = False
            quote_char = None
            new_line = []
            i = 0
            while i < len(line):
                ch = line[i]
                
                if ch in ('"', "'") and (i == 0 or line[i-1] != '\\'):
                    if not in_string:
                        in_string = True
                        quote_char = ch
                    elif ch == quote_char:
                        in_string = False
                        quote_char = None
                
                if not in_string and ch == '?':
                    # Намерили сме ? извън string - опитваме се да го заменим
                    # Търсим път назад за условие и напред за : стойност
                    # За сега, просто заменяме с if-else expression
                    # Но това е сложно - по-добре да го оставим и да добавим поддръжка в parser
                    pass
                
                new_line.append(ch)
                i += 1
            
            # За сега, просто заменяме прости случаи
            # нека x = условие ? истина : лъжа
            pattern = r'нека\s+(\w+)\s*=\s*([^?]+)\s*\?\s*([^:]+)\s*:\s*([^\n;]+)'
            def replace_ternary(m):
                var = m.group(1)
                cond = m.group(2).strip()
                true_val = m.group(3).strip()
                false_val = m.group(4).strip()
                return f'нека {var} = ако {cond} тогава {true_val} иначе {false_val}'
            
            line = re.sub(pattern, replace_ternary, line)
        
        fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)


def fix_c_style_for_loop(content: str) -> str:
    """Поправя C-style for цикли към ЖАР формат"""
    # Pattern: за i = 0; i < n; i = i + 1 { ... }
    # Заменяме с: за i в Диапазон(0, n) { ... }
    
    lines = content.split('\n')
    fixed_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Търсим за цикъл с C-style синтаксис
        if re.search(r'за\s+\w+\s*=\s*\d+;\s*\w+\s*[<>=]', line):
            # Парсираме: за i = start; i < end; i = i + step { ... }
            match = re.match(r'за\s+(\w+)\s*=\s*(\d+);\s*\1\s*([<>=]+)\s*([^;]+);\s*\1\s*=\s*\1\s*\+\s*(\d+)\s*\{', line)
            if match:
                var = match.group(1)
                start = match.group(2)
                op = match.group(3)
                end = match.group(4).strip()
                step = match.group(5)
                
                # Конвертираме към Диапазон
                if op == '<':
                    # за i = 0; i < n; i = i + 1 -> за i в Диапазон(0, n)
                    new_line = f'за {var} в Диапазон({start}, {end}) {{'
                    fixed_lines.append(new_line)
                    i += 1
                    continue
                elif op == '<=':
                    # за i = 0; i <= n; i = i + 1 -> за i в Диапазон(0, {end} + 1)
                    new_line = f'за {var} в Диапазон({start}, {end} + 1) {{'
                    fixed_lines.append(new_line)
                    i += 1
                    continue
        
        fixed_lines.append(line)
        i += 1
    
    return '\n'.join(fixed_lines)


def fix_function_syntax(content: str) -> str:
    """Поправя функции с { } синтаксис към стандартен формат"""
    # Pattern: функция име(параметри) { ... }
    # Заменяме с: функция име(параметри)\n    ...\nкрай
    
    lines = content.split('\n')
    fixed_lines = []
    i = 0
    in_function = False
    function_indent = 0
    
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        # Търсим функция с { синтаксис
        if re.match(r'функция\s+\w+\s*\([^)]*\)\s*\{', stripped):
            # Заменяме { с нов ред
            line = re.sub(r'\{\s*$', '', line)
            fixed_lines.append(line)
            in_function = True
            function_indent = len(line) - len(line.lstrip())
            i += 1
            continue
        
        if in_function:
            # Проверяваме дали е затваряща }
            if stripped == '}' or stripped.endswith('}'):
                # Заменяме } с край
                if stripped == '}':
                    fixed_lines.append(' ' * function_indent + 'край')
                else:
                    # } е в края на ред с код
                    line_without_brace = re.sub(r'\s*\}\s*$', '', line)
                    fixed_lines.append(line_without_brace)
                    fixed_lines.append(' ' * function_indent + 'край')
                in_function = False
                i += 1
                continue
        
        fixed_lines.append(line)
        i += 1
    
    return '\n'.join(fixed_lines)


def fix_import_statements(content: str) -> str:
    """Поправя import statements"""
    # Pattern: импортирай "модул"
    # Това вече се поддържа в парсъра, но може да има проблеми с кавичките
    
    # За сега, не правим промени - import statements вече се поддържат
    return content


def fix_file(filepath: Path) -> Tuple[bool, str]:
    """Поправя един файл"""
    try:
        content = filepath.read_text(encoding='utf-8')
        original = content
        
        # Прилагаме поправките
        content = fix_ternary_operator(content)
        content = fix_c_style_for_loop(content)
        content = fix_function_syntax(content)
        content = fix_import_statements(content)
        
        # Ако има промени, записваме
        if content != original:
            # Създаваме backup
            backup_path = filepath.with_suffix(filepath.suffix + '.autofix_backup')
            if not backup_path.exists():
                backup_path.write_text(original, encoding='utf-8')
            
            # Записваме поправената версия
            filepath.write_text(content, encoding='utf-8')
            return True, "Поправен"
        
        return False, "Без промени"
    except Exception as e:
        return False, f"Грешка: {e}"


def main():
    """Главна функция"""
    examples_dir = Path(__file__).parent.parent / "examples"
    
    if not examples_dir.exists():
        print(f"❌ Директорията {examples_dir} не съществува!")
        return 1
    
    # Намираме всички .zhar файлове
    zhar_files = list(examples_dir.rglob("*.zhar"))
    
    print(f"🔍 Намерени {len(zhar_files)} .zhar файла")
    print("=" * 80)
    
    fixed_count = 0
    error_count = 0
    
    for filepath in zhar_files:
        # Пропускаме backup файлове
        if 'backup' in filepath.name.lower() or 'autofix' in filepath.name.lower():
            continue
        
        rel_path = filepath.relative_to(examples_dir)
        print(f"📝 Поправяне на {rel_path}...", end=" ")
        
        fixed, message = fix_file(filepath)
        
        if fixed:
            print(f"✅ {message}")
            fixed_count += 1
        elif "Грешка" in message:
            print(f"❌ {message}")
            error_count += 1
        else:
            print(f"⏭️  {message}")
    
    print("=" * 80)
    print(f"📊 Резултати:")
    print(f"   ✅ Поправени: {fixed_count}")
    print(f"   ❌ Грешки: {error_count}")
    print(f"   ⏭️  Без промени: {len(zhar_files) - fixed_count - error_count}")
    
    return 0 if error_count == 0 else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())

