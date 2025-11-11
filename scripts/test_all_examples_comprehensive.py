#!/usr/bin/env python3
"""
Comprehensive test runner for all ЖАР examples.

Tests all .zhar files in the examples directory, excluding backups.
"""

import os
import sys
import subprocess
import time
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def find_zhar_files(directory: Path) -> List[Path]:
    """Find all .zhar files, excluding backups."""
    zhar_files = []
    
    for root, dirs, files in os.walk(directory):
        # Skip backup directories
        dirs[:] = [d for d in dirs if 'backup' not in d.lower() and 'build' not in d.lower()]
        
        for file in files:
            if file.endswith('.zhar') and 'backup' not in file.lower() and 'autofix' not in file.lower():
                zhar_files.append(Path(root) / file)
    
    return sorted(zhar_files)

def test_file(filepath: Path, engine: str = "vm", timeout: int = 30) -> Tuple[bool, str, float]:
    """
    Test a single .zhar file.
    
    Returns: (success, error_message, execution_time)
    """
    try:
        start_time = time.perf_counter()
        
        # Run the file
        result = subprocess.run(
            [sys.executable, "cli/zhar.py", "-E", engine, "run", str(filepath)],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        
        if result.returncode == 0:
            return True, "", execution_time
        else:
            error_msg = result.stderr.strip() or result.stdout.strip()
            # Truncate long error messages
            if len(error_msg) > 200:
                error_msg = error_msg[:200] + "..."
            return False, error_msg, execution_time
            
    except subprocess.TimeoutExpired:
        return False, f"Timeout after {timeout}s", timeout
    except Exception as e:
        return False, str(e), 0.0

def main():
    """Main test runner."""
    examples_dir = project_root / "examples"
    
    if not examples_dir.exists():
        print(f"{Colors.RED}❌ Директорията {examples_dir} не съществува!{Colors.RESET}")
        return 1
    
    print(f"{Colors.BOLD}{Colors.BLUE}🔍 Търсене на .zhar файлове в {examples_dir}...{Colors.RESET}")
    zhar_files = find_zhar_files(examples_dir)
    
    if not zhar_files:
        print(f"{Colors.RED}❌ Не са намерени .zhar файлове!{Colors.RESET}")
        return 1
    
    print(f"{Colors.GREEN}📋 Намерени {len(zhar_files)} .zhar файла{Colors.RESET}\n")
    print("=" * 80)
    print(f"{Colors.BOLD}Тестване на примерите...{Colors.RESET}")
    print("=" * 80)
    
    results = {
        'passed': [],
        'failed': [],
        'timeout': [],
        'errors': defaultdict(list),
        'times': []
    }
    
    # Test with VM engine first (default)
    print(f"\n{Colors.BLUE}🧪 Тестване с VM engine (по подразбиране)...{Colors.RESET}\n")
    
    for i, filepath in enumerate(zhar_files, 1):
        rel_path = filepath.relative_to(examples_dir)
        print(f"[{i}/{len(zhar_files)}] {rel_path}", end=" ... ", flush=True)
        
        success, error, exec_time = test_file(filepath, engine="vm")
        results['times'].append(exec_time)
        
        if success:
            print(f"{Colors.GREEN}✅{Colors.RESET} ({exec_time:.3f}s)")
            results['passed'].append(str(rel_path))
        else:
            if "Timeout" in error:
                print(f"{Colors.YELLOW}⏱️ TIMEOUT{Colors.RESET}")
                results['timeout'].append(str(rel_path))
            else:
                print(f"{Colors.RED}❌{Colors.RESET}")
            results['failed'].append(str(rel_path))
            if error:
                results['errors'][str(rel_path)] = error
    
    # Statistics
    print("\n" + "=" * 80)
    print(f"{Colors.BOLD}РЕЗУЛТАТИ{Colors.RESET}")
    print("=" * 80)
    
    total = len(zhar_files)
    passed = len(results['passed'])
    failed = len(results['failed'])
    timeout = len(results['timeout'])
    success_rate = (passed / total * 100) if total > 0 else 0
    
    avg_time = sum(results['times']) / len(results['times']) if results['times'] else 0
    max_time = max(results['times']) if results['times'] else 0
    
    print(f"\n{Colors.BOLD}📊 Обща статистика:{Colors.RESET}")
    print(f"   Общо файлове: {total}")
    print(f"   {Colors.GREEN}✅ Успешни: {passed} ({success_rate:.1f}%){Colors.RESET}")
    print(f"   {Colors.RED}❌ Неуспешни: {failed}{Colors.RESET}")
    if timeout > 0:
        print(f"   {Colors.YELLOW}⏱️ Timeout: {timeout}{Colors.RESET}")
    print(f"   ⏱️ Средно време: {avg_time:.3f}s")
    print(f"   ⏱️ Максимално време: {max_time:.3f}s")
    
    # Show failed files
    if results['failed']:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ Неуспешни файлове:{Colors.RESET}")
        for failed_file in results['failed'][:20]:  # Show first 20
            error = results['errors'].get(failed_file, "Unknown error")
            print(f"   {Colors.RED}• {failed_file}{Colors.RESET}")
            if error:
                print(f"     {Colors.YELLOW}{error[:100]}{Colors.RESET}")
        if len(results['failed']) > 20:
            print(f"   ... и още {len(results['failed']) - 20} файла")
    
    # Show timeout files
    if results['timeout']:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⏱️ Timeout файлове:{Colors.RESET}")
        for timeout_file in results['timeout'][:10]:
            print(f"   {Colors.YELLOW}• {timeout_file}{Colors.RESET}")
    
    # Summary by directory
    print(f"\n{Colors.BOLD}📁 Статистика по директории:{Colors.RESET}")
    dir_stats = defaultdict(lambda: {'total': 0, 'passed': 0, 'failed': 0})
    
    for filepath in zhar_files:
        rel_path = filepath.relative_to(examples_dir)
        dir_name = str(rel_path.parent)
        dir_stats[dir_name]['total'] += 1
        if str(rel_path) in results['passed']:
            dir_stats[dir_name]['passed'] += 1
        else:
            dir_stats[dir_name]['failed'] += 1
    
    for dir_name in sorted(dir_stats.keys()):
        stats = dir_stats[dir_name]
        rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
        color = Colors.GREEN if rate >= 80 else Colors.YELLOW if rate >= 50 else Colors.RED
        print(f"   {dir_name}: {color}{stats['passed']}/{stats['total']} ({rate:.1f}%){Colors.RESET}")
    
    # Exit code
    if failed == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}✅ Всички примери минаха успешно!{Colors.RESET}\n")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ {failed} файла не минаха успешно{Colors.RESET}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())

