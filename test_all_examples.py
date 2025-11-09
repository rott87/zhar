#!/usr/bin/env python3
"""
Скрипт за тестване на всички примери в папката examples/
"""
import os
import subprocess
import sys
from pathlib import Path
from collections import defaultdict

def test_file(filepath):
    """Тества един .zhar файл"""
    try:
        # Използваме check командата за синтактична проверка
        result = subprocess.run(
            [sys.executable, "-m", "cli.zhar", "check", str(filepath)],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            return True, None
        else:
            error = result.stderr.strip() or result.stdout.strip()
            return False, error
    except subprocess.TimeoutExpired:
        return False, "Timeout (над 10 секунди)"
    except Exception as e:
        return False, str(e)

def find_zhar_files(directory):
    """Намира всички .zhar файлове в директорията"""
    zhar_files = []
    for root, dirs, files in os.walk(directory):
        # Пропускаме backup файлове и cache
        if '__pycache__' in root or '.hypothesis' in root:
            continue
        
        for file in files:
            if file.endswith('.zhar') and not file.endswith('.backup') and not file.endswith('.autofix_backup'):
                zhar_files.append(os.path.join(root, file))
    
    return sorted(zhar_files)

def main():
    """Главна функция"""
    examples_dir = Path(__file__).parent / "examples"
    
    if not examples_dir.exists():
        print(f"❌ Директорията {examples_dir} не съществува!")
        return 1
    
    print(f"🔍 Търсене на .zhar файлове в {examples_dir}...")
    zhar_files = find_zhar_files(examples_dir)
    
    if not zhar_files:
        print("❌ Не са намерени .zhar файлове!")
        return 1
    
    print(f"📋 Намерени {len(zhar_files)} .zhar файла\n")
    print("=" * 80)
    print("Тестване на примерите...")
    print("=" * 80)
    
    results = {
        'passed': [],
        'failed': [],
        'errors': defaultdict(list)
    }
    
    for i, filepath in enumerate(zhar_files, 1):
        rel_path = os.path.relpath(filepath, examples_dir)
        print(f"\n[{i}/{len(zhar_files)}] Тестване: {rel_path}")
        
        success, error = test_file(filepath)
        
        if success:
            print(f"  ✅ УСПЕХ")
            results['passed'].append(rel_path)
        else:
            print(f"  ❌ ГРЕШКА")
            if error:
                # Показваме само първите редове от грешката
                error_lines = error.split('\n')[:3]
                for line in error_lines:
                    if line.strip():
                        print(f"     {line.strip()}")
                results['errors'][rel_path] = error
            results['failed'].append(rel_path)
    
    # Статистика
    print("\n" + "=" * 80)
    print("РЕЗУЛТАТИ")
    print("=" * 80)
    
    total = len(zhar_files)
    passed = len(results['passed'])
    failed = len(results['failed'])
    success_rate = (passed / total * 100) if total > 0 else 0
    
    print(f"\n📊 Обща статистика:")
    print(f"   Общо файлове: {total}")
    print(f"   ✅ Успешни: {passed} ({success_rate:.1f}%)")
    print(f"   ❌ Неуспешни: {failed} ({100-success_rate:.1f}%)")
    
    if results['failed']:
        print(f"\n❌ Неуспешни файлове ({len(results['failed'])}):")
        for filepath in results['failed'][:20]:  # Показваме първите 20
            print(f"   - {filepath}")
        if len(results['failed']) > 20:
            print(f"   ... и още {len(results['failed']) - 20} файла")
    
    # Групиране по директории
    print(f"\n📁 Статистика по директории:")
    dir_stats = defaultdict(lambda: {'passed': 0, 'failed': 0})
    
    for filepath in results['passed']:
        dir_name = os.path.dirname(filepath) or 'root'
        dir_stats[dir_name]['passed'] += 1
    
    for filepath in results['failed']:
        dir_name = os.path.dirname(filepath) or 'root'
        dir_stats[dir_name]['failed'] += 1
    
    for dir_name in sorted(dir_stats.keys()):
        stats = dir_stats[dir_name]
        total_dir = stats['passed'] + stats['failed']
        rate = (stats['passed'] / total_dir * 100) if total_dir > 0 else 0
        print(f"   {dir_name or 'root'}: {stats['passed']}/{total_dir} ({rate:.1f}%)")
    
    # Записване на резултатите във файл
    report_file = Path(__file__).parent / "EXAMPLES_TEST_RESULTS.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# Резултати от тестване на примерите\n\n")
        f.write(f"**Дата:** {subprocess.run(['date'], capture_output=True, text=True).stdout.strip()}\n\n")
        f.write(f"**Общо файлове:** {total}\n")
        f.write(f"**Успешни:** {passed} ({success_rate:.1f}%)\n")
        f.write(f"**Неуспешни:** {failed} ({100-success_rate:.1f}%)\n\n")
        
        if results['failed']:
            f.write("## Неуспешни файлове\n\n")
            for filepath in results['failed']:
                f.write(f"### {filepath}\n\n")
                if filepath in results['errors']:
                    error = results['errors'][filepath]
                    f.write("```\n")
                    f.write(error[:500])  # Първите 500 символа
                    f.write("\n```\n\n")
    
    print(f"\n📄 Пълен отчет записан в: {report_file}")
    
    return 0 if failed == 0 else 1

if __name__ == '__main__':
    sys.exit(main())

