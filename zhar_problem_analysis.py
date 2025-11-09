#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ЖАР Problem Analysis and Auto-Fix Script
=======================================

Анализира специфични проблеми от validation резултатите
и автоматично поправя най-честите проблеми.
"""

import json
import os
import re
from collections import Counter


def analyze_validation_results():
    """Анализира резултатите от validation"""
    
    print("📊 АНАЛИЗ НА ПРОБЛЕМИТЕ В ЖАР ФАЙЛОВЕТЕ")
    print("=" * 50)
    
    # Зареждаме резултатите
    with open('zhar_validation_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Анализираме проблемите
    all_issues = []
    problem_files = []
    
    for result in data['results']:
        if 'issues' in result and result['issues']:
            for issue in result['issues']:
                all_issues.append(issue)
                if result['file_path'] not in problem_files:
                    problem_files.append(result['file_path'])
    
    # Статистики за проблемите
    issue_types = Counter(issue['type'] for issue in all_issues)
    issue_severities = Counter(issue['severity'] for issue in all_issues)
    
    print(f"📈 Общо проблемни файлове: {len(problem_files)}")
    print(f"📈 Общо проблеми: {len(all_issues)}")
    print()
    
    print("🔍 Типове проблеми:")
    for issue_type, count in issue_types.most_common():
        print(f"   • {issue_type}: {count}")
    print()
    
    print("⚠️ Severity на проблемите:")
    for severity, count in issue_severities.most_common():
        print(f"   • {severity}: {count}")
    print()
    
    # Специфичен анализ на invalid characters
    invalid_char_files = []
    for result in data['results']:
        if 'issues' in result and result['issues']:
            for issue in result['issues']:
                if 'invalid characters' in issue['message']:
                    invalid_char_files.append({
                        'file': result['file_path'],
                        'line': issue.get('line', 'unknown')
                    })
    
    if invalid_char_files:
        print(f"🔍 Файлове с invalid characters: {len(invalid_char_files)}")
        
        # Проверяваме няколко примера
        sample_files = invalid_char_files[:5]
        for sample in sample_files:
            print(f"\n📄 Проверка на {sample['file']}:")
            try:
                with open(sample['file'], 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    if isinstance(sample['line'], int) and sample['line'] <= len(lines):
                        line_content = lines[sample['line'] - 1].strip()
                        print(f"   Ред {sample['line']}: {repr(line_content)}")
                        
                        # Търсим необичайни символи
                        unusual_chars = []
                        for char in line_content:
                            if ord(char) > 127 and char not in 'йцукенгшщзхъфывапролджэячсмитьбюЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ':
                                if char not in unusual_chars:
                                    unusual_chars.append(char)
                        
                        if unusual_chars:
                            print(f"   Необичайни символи: {unusual_chars}")
                        else:
                            print("   Не са намерени очевидно проблемни символи")
                            
            except Exception as e:
                print(f"   Грешка при четене: {e}")
    
    return data


def fix_common_issues():
    """Поправя най-честите проблеми"""
    
    print("\n🔧 АВТОМАТИЧНО ПОПРАВЯНЕ НА ПРОБЛЕМИ")
    print("=" * 50)
    
    fixes_applied = 0
    
    # Зареждаме резултатите
    with open('zhar_validation_results.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Обработваме файлове с проблеми
    for result in data['results']:
        if 'issues' in result and result['issues']:
            file_path = result['file_path']
            
            try:
                # Четем файла
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                original_content = content
                
                # Fix 1: Нормализиране на Unicode quotes
                content = content.replace('"', '"').replace('"', '"')
                content = content.replace(''', "'").replace(''', "'")
                
                # Fix 2: Нормализиране на em dash и en dash
                content = content.replace('—', '-').replace('–', '-')
                
                # Fix 3: Премахваме invisible characters
                content = re.sub(r'[\u200B-\u200D\uFEFF]', '', content)
                
                # Fix 4: Нормализиране на whitespace
                content = re.sub(r'[ \t]+$', '', content, flags=re.MULTILINE)
                
                # Проверяваме дали има промени
                if content != original_content:
                    # Backup
                    backup_path = file_path + '.autofix_backup'
                    with open(backup_path, 'w', encoding='utf-8') as f:
                        f.write(original_content)
                    
                    # Записваме поправения файл
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    fixes_applied += 1
                    print(f"✅ Поправен: {file_path}")
                
            except Exception as e:
                print(f"❌ Грешка при поправяне на {file_path}: {e}")
    
    print(f"\n🎯 Автоматично поправени {fixes_applied} файла")
    return fixes_applied


def create_example_fixes():
    """Създава примери за ръчно поправяне на проблемни файлове"""
    
    print("\n📝 ПРИМЕРИ ЗА РЪЧНО ПОПРАВЯНЕ")
    print("=" * 50)
    
    examples = [
        {
            'issue': 'Invalid characters in comments',
            'before': '// Това е коментар със „кавички"',
            'after': '// Това е коментар със "кавички"',
            'explanation': 'Замяна на Unicode кавички с ASCII'
        },
        {
            'issue': 'Unclosed blocks',
            'before': 'ако условие {\n    печат("test")',
            'after': 'ако условие {\n    печат("test");\n}',
            'explanation': 'Добавяне на недостигащи затворени блокове'
        },
        {
            'issue': 'Missing semicolons',
            'before': 'променлива х = 5',
            'after': 'променлива х = 5;',
            'explanation': 'Добавяне на semicolon накрая на statement-и'
        }
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"{i}. {example['issue']}:")
        print(f"   Преди: {repr(example['before'])}")
        print(f"   След:  {repr(example['after'])}")
        print(f"   Обяснение: {example['explanation']}")
        print()


def main():
    """Главна функция"""
    
    if not os.path.exists('zhar_validation_results.json'):
        print("❌ Моля, първо изпълнете comprehensive validation")
        return 1
    
    # Анализираме резултатите
    analyze_validation_results()
    
    # Автоматично поправяме проблемите
    fixes_applied = fix_common_issues()
    
    # Показваме примери за ръчни поправки
    create_example_fixes()
    
    if fixes_applied > 0:
        print("🔄 Препоръчваме да изпълните validation отново за да видите подобрението")
    
    return 0


if __name__ == "__main__":
    exit(main())