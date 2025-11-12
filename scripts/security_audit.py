#!/usr/bin/env python3
"""Security Audit Script for ЖАР

Проверява кода за security vulnerabilities:
- Python: Bandit scanning
- Rust: unwrap() и unsafe блокове
- C++: Потенциално небезопасен код
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Colors for terminal output
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


def find_rust_unwraps() -> List[Tuple[str, int, str]]:
    """Намира всички unwrap() извиквания в Rust кода."""
    issues = []
    rust_dir = Path("rust_core/src")
    
    if not rust_dir.exists():
        return issues
    
    for rust_file in rust_dir.rglob("*.rs"):
        try:
            with open(rust_file, "r", encoding="utf-8") as f:
                for line_num, line in enumerate(f, 1):
                    if ".unwrap()" in line or ".expect(" in line:
                        # Игнорираме тестове и benchmarks (по-малко критични)
                        if "test" in str(rust_file) or "bench" in str(rust_file):
                            continue
                        issues.append((str(rust_file), line_num, line.strip()))
        except Exception as e:
            print(f"⚠️  Грешка при четене на {rust_file}: {e}")
    
    return issues


def find_rust_unsafe_blocks() -> List[Tuple[str, int, str]]:
    """Намира всички unsafe блокове в Rust кода."""
    issues = []
    rust_dir = Path("rust_core/src")
    
    if not rust_dir.exists():
        return issues
    
    for rust_file in rust_dir.rglob("*.rs"):
        try:
            with open(rust_file, "r", encoding="utf-8") as f:
                lines = f.readlines()
                for line_num, line in enumerate(lines, 1):
                    if "unsafe" in line and "{" in line:
                        # Намираме началото на unsafe блока
                        # Игнорираме тестове и benchmarks
                        if "test" in str(rust_file) or "bench" in str(rust_file):
                            continue
                        # Проверяваме дали е unsafe функция или блок
                        if "unsafe fn" in line or "unsafe {" in line:
                            # Намираме края на блока (опростена версия)
                            block_end = line_num
                            brace_count = line.count("{") - line.count("}")
                            for i in range(line_num, min(line_num + 50, len(lines))):
                                brace_count += lines[i].count("{") - lines[i].count("}")
                                if brace_count == 0:
                                    block_end = i + 1
                                    break
                            issues.append((
                                str(rust_file),
                                line_num,
                                f"unsafe block (lines {line_num}-{block_end})"
                            ))
        except Exception as e:
            print(f"⚠️  Грешка при четене на {rust_file}: {e}")
    
    return issues


def run_bandit_scan() -> Tuple[int, Dict]:
    """Изпълнява Bandit security scan за Python код."""
    try:
        result = subprocess.run(
            ["bandit", "-r", ".", "-f", "json", "-ll"],
            capture_output=True,
            text=True,
            timeout=300,
        )
        
        if result.returncode == 0:
            return 0, {}
        
        try:
            report = json.loads(result.stdout)
            return result.returncode, report
        except json.JSONDecodeError:
            # Ако не можем да парсираме JSON, връщаме stdout
            return result.returncode, {"raw_output": result.stdout}
    except subprocess.TimeoutExpired:
        print(f"{RED}❌ Bandit scan timeout (>5 minutes){RESET}")
        return 1, {"error": "timeout"}
    except FileNotFoundError:
        print(f"{YELLOW}⚠️  Bandit не е инсталиран. Инсталирайте с: pip install bandit{RESET}")
        return 1, {"error": "bandit not installed"}


def audit_cpp_code() -> List[Tuple[str, int, str]]:
    """Аудит на C++ код за потенциално небезопасен код."""
    issues = []
    cpp_dir = Path("core/native/cpp")
    
    if not cpp_dir.exists():
        return issues
    
    dangerous_patterns = [
        ("malloc", "Използване на malloc без проверка"),
        ("free", "Използване на free без проверка"),
        ("strcpy", "Използване на strcpy (използвайте strncpy)"),
        ("sprintf", "Използване на sprintf (използвайте snprintf)"),
        ("gets", "Използване на gets (опасно!)"),
    ]
    
    for cpp_file in cpp_dir.rglob("*.cpp"):
        try:
            with open(cpp_file, "r", encoding="utf-8") as f:
                for line_num, line in enumerate(f, 1):
                    for pattern, message in dangerous_patterns:
                        if pattern in line and "//" not in line.split(pattern)[0]:
                            issues.append((str(cpp_file), line_num, f"{pattern}: {message}"))
        except Exception as e:
            print(f"⚠️  Грешка при четене на {cpp_file}: {e}")
    
    return issues


def generate_report(
    rust_unwraps: List[Tuple[str, int, str]],
    rust_unsafe: List[Tuple[str, int, str]],
    bandit_report: Dict,
    cpp_issues: List[Tuple[str, int, str]],
    output_file: str = "security-audit-report.json",
):
    """Генерира security audit отчет."""
    report = {
        "summary": {
            "rust_unwraps": len(rust_unwraps),
            "rust_unsafe_blocks": len(rust_unsafe),
            "bandit_issues": bandit_report.get("metrics", {}).get("_totals", {}).get("SEVERITY.HIGH", 0) + 
                           bandit_report.get("metrics", {}).get("_totals", {}).get("SEVERITY.MEDIUM", 0),
            "cpp_issues": len(cpp_issues),
        },
        "rust_unwraps": [
            {"file": f, "line": l, "code": c}
            for f, l, c in rust_unwraps[:100]  # Ограничаваме до 100
        ],
        "rust_unsafe_blocks": [
            {"file": f, "line": l, "description": d}
            for f, l, d in rust_unsafe[:50]  # Ограничаваме до 50
        ],
        "bandit_report": bandit_report,
        "cpp_issues": [
            {"file": f, "line": l, "issue": i}
            for f, l, i in cpp_issues
        ],
    }
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return report


def print_summary(report: Dict):
    """Принтира summary на security audit."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Security Audit Summary{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    summary = report["summary"]
    
    # Rust unwraps
    unwrap_count = summary["rust_unwraps"]
    if unwrap_count > 0:
        print(f"{YELLOW}⚠️  Rust unwrap()/expect() calls: {unwrap_count}{RESET}")
        if unwrap_count > 50:
            print(f"   {RED}❌ Препоръка: Заменете unwrap() с proper error handling{RESET}")
        else:
            print(f"   {YELLOW}⚠️  Препоръка: Прегледайте и заменете критични unwrap() calls{RESET}")
    else:
        print(f"{GREEN}✅ Rust unwrap() calls: 0{RESET}")
    
    # Rust unsafe blocks
    unsafe_count = summary["rust_unsafe_blocks"]
    if unsafe_count > 0:
        print(f"{YELLOW}⚠️  Rust unsafe blocks: {unsafe_count}{RESET}")
        if unsafe_count > 20:
            print(f"   {RED}❌ Препоръка: Прегледайте unsafe блоковете за security issues{RESET}")
        else:
            print(f"   {YELLOW}⚠️  Препоръка: Документирайте unsafe блоковете{RESET}")
    else:
        print(f"{GREEN}✅ Rust unsafe blocks: 0{RESET}")
    
    # Bandit issues
    bandit_issues = summary["bandit_issues"]
    if bandit_issues > 0:
        print(f"{YELLOW}⚠️  Python security issues (Bandit): {bandit_issues}{RESET}")
        if bandit_issues > 10:
            print(f"   {RED}❌ Препоръка: Поправете HIGH/MEDIUM severity issues{RESET}")
        else:
            print(f"   {YELLOW}⚠️  Препоръка: Прегледайте security issues{RESET}")
    else:
        print(f"{GREEN}✅ Python security issues: 0{RESET}")
    
    # C++ issues
    cpp_issues = summary["cpp_issues"]
    if cpp_issues > 0:
        print(f"{YELLOW}⚠️  C++ security issues: {cpp_issues}{RESET}")
        print(f"   {YELLOW}⚠️  Препоръка: Прегледайте C++ код за небезопасни функции{RESET}")
    else:
        print(f"{GREEN}✅ C++ security issues: 0{RESET}")
    
    print(f"\n{BLUE}{'='*60}{RESET}\n")


def main():
    """Главна функция за security audit."""
    print(f"{BLUE}🔒 ЖАР Security Audit{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    # Проверяваме дали сме в правилната директория
    if not Path("rust_core").exists() and not Path("core").exists():
        print(f"{RED}❌ Грешка: Не сте в root директорията на проекта{RESET}")
        sys.exit(1)
    
    # 1. Rust unwrap() audit
    print(f"{BLUE}[1/4] Проверявам Rust unwrap() calls...{RESET}")
    rust_unwraps = find_rust_unwraps()
    print(f"   Намерени: {len(rust_unwraps)} unwrap() calls")
    
    # 2. Rust unsafe blocks audit
    print(f"{BLUE}[2/4] Проверявам Rust unsafe блокове...{RESET}")
    rust_unsafe = find_rust_unsafe_blocks()
    print(f"   Намерени: {len(rust_unsafe)} unsafe блокове")
    
    # 3. Bandit scan
    print(f"{BLUE}[3/4] Изпълнявам Bandit security scan...{RESET}")
    bandit_exit_code, bandit_report = run_bandit_scan()
    if bandit_exit_code == 0:
        print(f"   {GREEN}✅ Bandit scan passed{RESET}")
    else:
        print(f"   {YELLOW}⚠️  Bandit scan completed with issues{RESET}")
    
    # 4. C++ audit
    print(f"{BLUE}[4/4] Проверявам C++ код...{RESET}")
    cpp_issues = audit_cpp_code()
    print(f"   Намерени: {len(cpp_issues)} C++ issues")
    
    # Генерираме отчет
    print(f"\n{BLUE}Генерирам security audit отчет...{RESET}")
    report = generate_report(rust_unwraps, rust_unsafe, bandit_report, cpp_issues)
    
    # Принтираме summary
    print_summary(report)
    
    # Определяме exit code
    total_issues = (
        report["summary"]["rust_unwraps"] +
        report["summary"]["rust_unsafe_blocks"] +
        report["summary"]["bandit_issues"] +
        report["summary"]["cpp_issues"]
    )
    
    if total_issues > 100:
        print(f"{RED}❌ Security audit failed: {total_issues} issues found{RESET}")
        sys.exit(1)
    elif total_issues > 50:
        print(f"{YELLOW}⚠️  Security audit warning: {total_issues} issues found{RESET}")
        sys.exit(0)
    else:
        print(f"{GREEN}✅ Security audit passed: {total_issues} issues found{RESET}")
        sys.exit(0)


if __name__ == "__main__":
    main()

