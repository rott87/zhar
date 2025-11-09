#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ЖАР Comprehensive Example Testing System
======================================

Пълно тестване на всички ЖАР примери в системата с детайлна диагностика
и автоматично поправяне на проблеми.

Автор: ЖАР Development Team
Дата: Ноември 9, 2025
"""

import os
import sys
import json
import time
import re
from typing import Dict, List, Any, Tuple, Optional
from collections import defaultdict
import traceback


class ZharExampleValidator:
    """Comprehensive validator за всички ЖАР примери"""

    def __init__(self):
        self.total_files = 0
        self.validated_files = 0
        self.error_files = 0
        self.fixed_files = 0
        self.issues = []
        self.file_stats = defaultdict(list)
        self.syntax_patterns = self._load_syntax_patterns()

    def _load_syntax_patterns(self) -> Dict[str, str]:
        """Зарежда основни ЖАР синтактични шаблони"""
        return {
            'function': r'функция\s+\w+\s*\([^)]*\)\s*\{',
            'class': r'клас\s+\w+\s*\{',
            'variable': r'променлива\s+\w+\s*=',
            'if': r'ако\s+[^{]+\s*\{',
            'for': r'за\s+\w+\s+(от|в)\s+[^{]+\s*\{',
            'while': r'докато\s+[^{]+\s*\{',
            'return': r'връща\s+[^;]+;',
            'print': r'печат\s*\(',
            'comment_line': r'//.*$',
            'comment_block': r'/\*.*?\*/',
            'string': r'"[^"]*"',
            'number': r'\b\d+(\.\d+)?\b'
        }

    def find_all_zhar_files(self) -> List[str]:
        """Намира всички .zhar файлове в проекта"""
        zhar_files = []
        
        for root, dirs, files in os.walk('.'):
            # Пропускаме някои директории
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
            
            for file in files:
                if file.endswith('.zhar'):
                    file_path = os.path.join(root, file)
                    zhar_files.append(file_path)
        
        return sorted(zhar_files)

    def analyze_file_content(self, file_path: str) -> Dict[str, Any]:
        """Анализира съдържанието на ЖАР файл"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            analysis = {
                'file_path': file_path,
                'status': 'success',
                'size_bytes': len(content.encode('utf-8')),
                'lines': len(content.splitlines()),
                'non_empty_lines': len([l for l in content.splitlines() if l.strip()]),
                'syntax_elements': {},
                'issues': [],
                'encoding': 'utf-8'
            }

            # Анализиране на синтактични елементи
            for element, pattern in self.syntax_patterns.items():
                matches = re.findall(pattern, content, re.MULTILINE | re.DOTALL)
                analysis['syntax_elements'][element] = len(matches)

            # Проверка за проблеми
            analysis['issues'].extend(self._check_syntax_issues(content, file_path))
            analysis['issues'].extend(self._check_encoding_issues(content, file_path))
            analysis['issues'].extend(self._check_structure_issues(content, file_path))

            return analysis

        except UnicodeDecodeError as e:
            return {
                'file_path': file_path,
                'status': 'encoding_error',
                'error': f'Encoding error: {e}',
                'issues': [{'type': 'encoding', 'severity': 'critical', 'message': str(e)}]
            }
        except Exception as e:
            return {
                'file_path': file_path,
                'status': 'error',
                'error': str(e),
                'issues': [{'type': 'read_error', 'severity': 'critical', 'message': str(e)}]
            }

    def _check_syntax_issues(self, content: str, file_path: str) -> List[Dict]:
        """Проверява за синтактични проблеми"""
        issues = []
        lines = content.splitlines()

        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Проверка за common syntax issues
            if line_stripped:
                # Непълни блокове
                if line_stripped.endswith('{') and not line_stripped.startswith('//'):
                    # Проверяваме дали има затварящ }
                    block_depth = 1
                    found_close = False
                    for j in range(i, len(lines)):
                        if '{' in lines[j]:
                            block_depth += lines[j].count('{') - lines[j].count('}')
                        if '}' in lines[j]:
                            block_depth -= lines[j].count('}')
                        if block_depth == 0:
                            found_close = True
                            break
                    
                    if not found_close:
                        issues.append({
                            'type': 'syntax',
                            'severity': 'error',
                            'line': i,
                            'message': f'Unclosed block starting at line {i}'
                        })

                # Проверка за некоректни символи
                if re.search(r'[^\w\s\{\}\(\)\[\];:.,+\-*/=<>!&|"\'`йцукенгшщзхъфывапролджэячсмитьбюЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ]', line):
                    issues.append({
                        'type': 'syntax',
                        'severity': 'warning',
                        'line': i,
                        'message': 'Potentially invalid characters found'
                    })

        return issues

    def _check_encoding_issues(self, content: str, file_path: str) -> List[Dict]:
        """Проверява за проблеми с encoding"""
        issues = []
        
        try:
            # Проверяваме дали има BOM
            if content.startswith('\ufeff'):
                issues.append({
                    'type': 'encoding',
                    'severity': 'warning',
                    'message': 'File contains BOM (Byte Order Mark)'
                })

            # Проверяваме за mixed line endings
            if '\r\n' in content and '\n' in content.replace('\r\n', ''):
                issues.append({
                    'type': 'encoding',
                    'severity': 'warning',
                    'message': 'Mixed line endings detected'
                })

        except Exception as e:
            issues.append({
                'type': 'encoding',
                'severity': 'error',
                'message': f'Encoding analysis failed: {e}'
            })

        return issues

    def _check_structure_issues(self, content: str, file_path: str) -> List[Dict]:
        """Проверява за структурни проблеми"""
        issues = []

        # Проверка за твърде малки файлове
        if len(content.strip()) < 10:
            issues.append({
                'type': 'structure',
                'severity': 'warning',
                'message': 'File appears to be too small or empty'
            })

        # Проверка дали файлът има някакъв код
        has_code = any(pattern in content for pattern in ['функция', 'клас', 'променлива', 'ако', 'за'])
        if not has_code and len(content.strip()) > 50:
            issues.append({
                'type': 'structure',
                'severity': 'info',
                'message': 'File does not appear to contain ЖАР code structures'
            })

        return issues

    def fix_common_issues(self, file_path: str, content: str) -> Tuple[str, List[str]]:
        """Поправя често срещани проблеми в ЖАР файловете"""
        fixed_content = content
        fixes_applied = []

        # Премахваме BOM ако има
        if fixed_content.startswith('\ufeff'):
            fixed_content = fixed_content[1:]
            fixes_applied.append('Removed BOM')

        # Нормализираме line endings
        if '\r\n' in fixed_content:
            fixed_content = fixed_content.replace('\r\n', '\n')
            fixes_applied.append('Normalized line endings')

        # Премахваме trailing whitespace
        lines = fixed_content.splitlines()
        cleaned_lines = [line.rstrip() for line in lines]
        if any(lines[i] != cleaned_lines[i] for i in range(len(lines))):
            fixed_content = '\n'.join(cleaned_lines)
            if fixed_content and not fixed_content.endswith('\n'):
                fixed_content += '\n'
            fixes_applied.append('Removed trailing whitespace')

        # Проверяваме дали има промени
        if fixed_content != content:
            return fixed_content, fixes_applied
        
        return content, fixes_applied

    def validate_file(self, file_path: str) -> Dict[str, Any]:
        """Валидира единичен ЖАР файл"""
        print(f"📄 Validating: {file_path}")
        
        analysis = self.analyze_file_content(file_path)
        
        if analysis['status'] == 'success':
            # Опитваме се да поправим проблемите
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    original_content = f.read()
                
                fixed_content, fixes = self.fix_common_issues(file_path, original_content)
                
                if fixes:
                    # Backup original file
                    backup_path = file_path + '.backup'
                    with open(backup_path, 'w', encoding='utf-8') as f:
                        f.write(original_content)
                    
                    # Write fixed content
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(fixed_content)
                    
                    analysis['fixes_applied'] = fixes
                    analysis['backup_created'] = backup_path
                    self.fixed_files += 1

            except Exception as e:
                analysis['issues'].append({
                    'type': 'fix_error',
                    'severity': 'error',
                    'message': f'Failed to apply fixes: {e}'
                })

        return analysis

    def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Изпълнява цялостна валидация на всички ЖАР примери"""
        
        print("🚀 СТАРТИРАНЕ НА COMPREHENSIVE ЖАР VALIDATION")
        print("=" * 70)
        
        start_time = time.time()
        
        # Намираме всички файлове
        print("📁 Търсене на ЖАР файлове...")
        zhar_files = self.find_all_zhar_files()
        self.total_files = len(zhar_files)
        
        print(f"✅ Намерени {self.total_files} ЖАР файла")
        print()

        # Валидираме всеки файл
        results = []
        categories = defaultdict(list)
        
        for i, file_path in enumerate(zhar_files, 1):
            print(f"[{i}/{self.total_files}] ", end="")
            
            result = self.validate_file(file_path)
            results.append(result)
            
            # Категоризираме резултатите
            if result['status'] == 'success':
                if result.get('issues'):
                    if any(issue['severity'] == 'error' for issue in result['issues']):
                        categories['errors'].append(result)
                        self.error_files += 1
                    else:
                        categories['warnings'].append(result)
                        self.validated_files += 1
                else:
                    categories['clean'].append(result)
                    self.validated_files += 1
            else:
                categories['critical'].append(result)
                self.error_files += 1

        total_time = time.time() - start_time

        # Генерираме статистики
        stats = self._generate_statistics(results, categories)
        
        # Показваме резултати
        self._display_results(stats, total_time)
        
        return {
            'total_files': self.total_files,
            'validated_files': self.validated_files,
            'error_files': self.error_files,
            'fixed_files': self.fixed_files,
            'results': results,
            'categories': dict(categories),
            'statistics': stats,
            'execution_time': total_time
        }

    def _generate_statistics(self, results: List[Dict], categories: Dict) -> Dict:
        """Генерира детайлни статистики"""
        stats = {
            'total_files': len(results),
            'clean_files': len(categories['clean']),
            'warning_files': len(categories['warnings']),
            'error_files': len(categories['errors']),
            'critical_files': len(categories['critical']),
            'fixed_files': self.fixed_files,
            'total_size_bytes': sum(r.get('size_bytes', 0) for r in results if 'size_bytes' in r),
            'total_lines': sum(r.get('lines', 0) for r in results if 'lines' in r),
            'syntax_elements': defaultdict(int)
        }

        # Агрегираме синтактични елементи
        for result in results:
            if 'syntax_elements' in result:
                for element, count in result['syntax_elements'].items():
                    stats['syntax_elements'][element] += count

        return stats

    def _display_results(self, stats: Dict, execution_time: float):
        """Показва резултатите от валидацията"""
        
        print("\n📊 РЕЗУЛТАТИ ОТ COMPREHENSIVE VALIDATION:")
        print("=" * 70)
        
        print(f"📈 Общи статистики:")
        print(f"   • Общо файлове: {stats['total_files']}")
        print(f"   • Чисти файлове: {stats['clean_files']} ({stats['clean_files']/stats['total_files']*100:.1f}%)")
        print(f"   • Файлове с предупреждения: {stats['warning_files']}")
        print(f"   • Файлове с грешки: {stats['error_files']}")
        print(f"   • Критични проблеми: {stats['critical_files']}")
        print(f"   • Поправени файлове: {stats['fixed_files']}")
        print()
        
        print(f"📄 Съдържание:")
        print(f"   • Общ размер: {stats['total_size_bytes']/1024:.1f} KB")
        print(f"   • Общо редове: {stats['total_lines']:,}")
        print(f"   • Среден размер: {stats['total_size_bytes']/stats['total_files']:.0f} bytes/file")
        print()
        
        print(f"🔧 ЖАР синтактични елементи:")
        for element, count in sorted(stats['syntax_elements'].items()):
            print(f"   • {element}: {count}")
        print()
        
        print(f"⏱️ Изпълнение: {execution_time:.2f} секунди")
        print(f"🎯 Успеваемост: {(stats['clean_files'] + stats['warning_files'])/stats['total_files']*100:.1f}%")


def main():
    """Главна функция за comprehensive validation"""
    
    print("🌟 ЖАР Comprehensive Example Validation System")
    print("=" * 70)
    print()
    
    # Проверяваме дали сме в правилната директория
    if not os.path.exists('examples') and not any(f.endswith('.zhar') for f in os.listdir('.')):
        print("❌ Моля, изпълнете скрипта от root директорията на ЖАР проекта")
        return 1
    
    validator = ZharExampleValidator()
    
    try:
        # Изпълняваме comprehensive validation
        results = validator.run_comprehensive_validation()
        
        # Записваме резултатите
        results_file = "zhar_validation_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n💾 Детайлни резултати записани в: {results_file}")
        
        if results['fixed_files'] > 0:
            print(f"🔧 Автоматично поправени {results['fixed_files']} файла")
            print("   📦 Backup копия създадени с .backup extension")
        
        print("\n✅ Comprehensive validation завършена успешно!")
        
        # Return code based on critical issues
        if results['categories']['critical']:
            print(f"⚠️ Има {len(results['categories']['critical'])} критични проблема, които се нуждаят от внимание")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"❌ Критична грешка при validation: {e}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())