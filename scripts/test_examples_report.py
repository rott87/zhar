#!/usr/bin/env python3
"""
Generate a detailed report from test results.
"""

import sys
import re
from pathlib import Path
from collections import defaultdict

def parse_test_output(log_file: Path):
    """Parse test output and generate report."""
    with open(log_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract statistics
    total_match = re.search(r'Общо файлове: (\d+)', content)
    passed_match = re.search(r'✅ Успешни: (\d+)', content)
    failed_match = re.search(r'❌ Неуспешни: (\d+)', content)
    timeout_match = re.search(r'⏱️ Timeout: (\d+)', content)
    
    total = int(total_match.group(1)) if total_match else 0
    passed = int(passed_match.group(1)) if passed_match else 0
    failed = int(failed_match.group(1)) if failed_match else 0
    timeout = int(timeout_match.group(1)) if timeout_match else 0
    
    # Extract directory stats
    dir_stats = {}
    dir_section = re.search(r'📁 Статистика по директории:(.*?)(?=\n\n|\Z)', content, re.DOTALL)
    if dir_section:
        for line in dir_section.group(1).strip().split('\n'):
            match = re.search(r'^\s+([^:]+):\s+.*?(\d+)/(\d+)\s+\(([\d.]+)%\)', line)
            if match:
                dir_name = match.group(1).strip()
                dir_passed = int(match.group(2))
                dir_total = int(match.group(3))
                dir_rate = float(match.group(4))
                dir_stats[dir_name] = {
                    'passed': dir_passed,
                    'total': dir_total,
                    'rate': dir_rate
                }
    
    # Extract failed files
    failed_files = []
    failed_section = re.search(r'❌ Неуспешни файлове:(.*?)(?=\n\n|⏱️|📁)', content, re.DOTALL)
    if failed_section:
        for line in failed_section.group(1).strip().split('\n'):
            match = re.search(r'^\s+[•-]\s+(.+)', line)
            if match:
                failed_files.append(match.group(1).strip())
    
    return {
        'total': total,
        'passed': passed,
        'failed': failed,
        'timeout': timeout,
        'success_rate': (passed / total * 100) if total > 0 else 0,
        'dir_stats': dir_stats,
        'failed_files': failed_files
    }

def generate_markdown_report(stats: dict, output_file: Path):
    """Generate markdown report."""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# ЖАР Examples Test Report\n\n")
        f.write("## Обща статистика\n\n")
        f.write(f"- **Общо файлове:** {stats['total']}\n")
        f.write(f"- **✅ Успешни:** {stats['passed']} ({stats['success_rate']:.1f}%)\n")
        f.write(f"- **❌ Неуспешни:** {stats['failed']}\n")
        if stats['timeout'] > 0:
            f.write(f"- **⏱️ Timeout:** {stats['timeout']}\n")
        f.write("\n")
        
        f.write("## Статистика по директории\n\n")
        f.write("| Директория | Успешни | Общо | Процент |\n")
        f.write("|------------|---------|------|----------|\n")
        
        for dir_name in sorted(stats['dir_stats'].keys()):
            dir_stat = stats['dir_stats'][dir_name]
            status_icon = "✅" if dir_stat['rate'] >= 80 else "⚠️" if dir_stat['rate'] >= 50 else "❌"
            f.write(f"| {dir_name} | {dir_stat['passed']} | {dir_stat['total']} | {status_icon} {dir_stat['rate']:.1f}% |\n")
        
        if stats['failed_files']:
            f.write("\n## Неуспешни файлове\n\n")
            for failed_file in stats['failed_files'][:50]:  # First 50
                f.write(f"- `{failed_file}`\n")
            if len(stats['failed_files']) > 50:
                f.write(f"\n... и още {len(stats['failed_files']) - 50} файла\n")

if __name__ == "__main__":
    log_file = Path("/tmp/zhar_examples_full.log")
    if not log_file.exists():
        print(f"❌ Log файлът {log_file} не съществува!")
        print("Първо изпълнете: python scripts/test_all_examples_comprehensive.py > /tmp/zhar_examples_full.log")
        sys.exit(1)
    
    stats = parse_test_output(log_file)
    
    report_file = Path(__file__).parent.parent / "EXAMPLES_TEST_REPORT.md"
    generate_markdown_report(stats, report_file)
    
    print(f"✅ Отчет генериран: {report_file}")
    print(f"\nСтатистика:")
    print(f"  Общо: {stats['total']}")
    print(f"  Успешни: {stats['passed']} ({stats['success_rate']:.1f}%)")
    print(f"  Неуспешни: {stats['failed']}")

