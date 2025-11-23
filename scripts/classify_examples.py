#!/usr/bin/env python3
"""
Класификация на примерите за Level 2.

Разделя примерите на:
- Critical: Критични примери, които трябва да работят
- Experimental: Експериментални/трудни примери
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_file(filepath: Path, timeout: int = 5) -> Tuple[bool, str]:
    """Тества файл и връща (success, error_message)."""
    try:
        result = subprocess.run(
            [sys.executable, "cli/zhar.py", "-E", "vm", "run", str(filepath)],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        if result.returncode == 0:
            return True, ""
        else:
            error_msg = result.stderr.strip() or result.stdout.strip()
            if len(error_msg) > 200:
                error_msg = error_msg[:200] + "..."
            return False, error_msg
    except subprocess.TimeoutExpired:
        return False, f"Timeout after {timeout}s"
    except Exception as e:
        return False, str(e)

def classify_examples():
    """Класифицира всички примери."""
    examples_dir = project_root / "examples"
    
    # Критични директории - тези трябва да работят
    critical_dirs = [
        "golden",
        "basic",
        "quickstart",
        "hello.zhar",
    ]
    
    # Експериментални директории - тези са трудни/експериментални
    experimental_dirs = [
        "advanced",
        "1_9_algebra_mathematics",
        "1_9_mathematics",
        "mlx",
        "04_mnogo_trudni",
        "03_trudni",
        "working",
    ]
    
    results = {
        'critical': {'passed': [], 'failed': []},
        'experimental': {'passed': [], 'failed': []},
        'unknown': {'passed': [], 'failed': []},
    }
    
    # Намиране на всички .zhar файлове
    zhar_files = []
    for root, dirs, files in os.walk(examples_dir):
        # Skip backup directories
        dirs[:] = [d for d in dirs if 'backup' not in d.lower() and 'build' not in d.lower()]
        
        for file in files:
            if file.endswith('.zhar') and 'backup' not in file.lower() and 'autofix' not in file.lower():
                zhar_files.append(Path(root) / file)
    
    print(f"Намерени {len(zhar_files)} .zhar файла\n")
    print("=" * 80)
    print("Класификация и тестване...")
    print("=" * 80)
    
    total_files = len(zhar_files)
    processed = 0
    
    for zhar_file in sorted(zhar_files):
        processed += 1
        if processed % 20 == 0:
            print(f"[Прогрес: {processed}/{total_files}]", flush=True)
        # Определяне на категорията
        rel_path = zhar_file.relative_to(examples_dir)
        category = 'unknown'
        
        # Проверка за критични
        for critical_dir in critical_dirs:
            if critical_dir in str(rel_path) or zhar_file.name == critical_dir:
                category = 'critical'
                break
        
        # Проверка за експериментални
        if category == 'unknown':
            for exp_dir in experimental_dirs:
                if exp_dir in str(rel_path):
                    category = 'experimental'
                    break
        
        # Тестване
        try:
            success, error = test_file(zhar_file, timeout=5)
            
            if success:
                results[category]['passed'].append((str(rel_path), ""))
                print(f"✅ {rel_path} ({category})", flush=True)
            else:
                results[category]['failed'].append((str(rel_path), error))
                print(f"❌ {rel_path} ({category}): {error[:50]}", flush=True)
        except KeyboardInterrupt:
            print("\n\n⚠️ Прекратено от потребителя!")
            break
        except Exception as e:
            results[category]['failed'].append((str(rel_path), f"Exception: {str(e)[:50]}"))
            print(f"❌ {rel_path} ({category}): Exception: {str(e)[:50]}", flush=True)
    
    # Отчет
    print("\n" + "=" * 80)
    print("РЕЗУЛТАТИ")
    print("=" * 80)
    
    for category in ['critical', 'experimental', 'unknown']:
        passed = len(results[category]['passed'])
        failed = len(results[category]['failed'])
        total = passed + failed
        
        if total > 0:
            print(f"\n{category.upper()}:")
            print(f"  ✅ Passed: {passed}/{total} ({passed*100//total if total > 0 else 0}%)")
            print(f"  ❌ Failed: {failed}/{total}")
            
            if category == 'critical' and failed > 0:
                print(f"\n  Критични проблеми ({failed}):")
                for path, error in results[category]['failed'][:10]:
                    print(f"    - {path}: {error[:50]}")
    
    # Записване на отчет
    report_file = project_root / "docs" / "reports" / "EXAMPLES_CLASSIFICATION.md"
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# Класификация на примерите - Level 2\n\n")
        f.write(f"**Дата:** {Path(__file__).stat().st_mtime}\n\n")
        f.write("## Резюме\n\n")
        
        for category in ['critical', 'experimental', 'unknown']:
            passed = len(results[category]['passed'])
            failed = len(results[category]['failed'])
            total = passed + failed
            
            if total > 0:
                f.write(f"### {category.upper()}\n")
                f.write(f"- Passed: {passed}/{total} ({passed*100//total if total > 0 else 0}%)\n")
                f.write(f"- Failed: {failed}/{total}\n\n")
        
        f.write("## Детайли\n\n")
        for category in ['critical', 'experimental', 'unknown']:
            if results[category]['failed']:
                f.write(f"### {category.upper()} - Failed\n\n")
                for path, error in results[category]['failed']:
                    f.write(f"- `{path}`: {error}\n")
                f.write("\n")
    
    print(f"\n📄 Отчет записан в: {report_file}")
    
    return 0 if len(results['critical']['failed']) == 0 else 1

if __name__ == "__main__":
    sys.exit(classify_examples())

