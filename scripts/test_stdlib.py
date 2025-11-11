#!/usr/bin/env python3
"""
Автоматичен тест рънър за стандартната библиотека на ЖАР

Изпълнява:
1. Rust unit tests (cargo test)
2. ЖАР conformance tests (zhar test stdlib)
"""

import subprocess
import sys
import os
from pathlib import Path

# Цветове за терминал
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
RESET = "\033[0m"
BOLD = "\033[1m"

def print_header(text):
    """Печата заглавие"""
    print(f"\n{BOLD}{'=' * 60}{RESET}")
    print(f"{BOLD}{text}{RESET}")
    print(f"{BOLD}{'=' * 60}{RESET}\n")

def print_success(text):
    """Печата успешно съобщение"""
    print(f"{GREEN}✅ {text}{RESET}")

def print_error(text):
    """Печата грешка"""
    print(f"{RED}❌ {text}{RESET}")

def print_warning(text):
    """Печата предупреждение"""
    print(f"{YELLOW}⚠️  {text}{RESET}")

def run_command(cmd, cwd=None, description=""):
    """Изпълнява команда и връща резултат"""
    if description:
        print(f"Изпълнявам: {description}")
        print(f"  Команда: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True
        )
        if result.stdout:
            print(result.stdout)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        if e.stdout:
            print(e.stdout)
        if e.stderr:
            print(e.stderr, file=sys.stderr)
        return False, e.stderr

def test_rust_unit_tests():
    """Изпълнява Rust unit tests"""
    print_header("Rust Unit Tests")
    
    # Намиране на std директорията
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    std_dir = project_root / "std"
    
    if not std_dir.exists():
        print_error(f"std директорията не съществува: {std_dir}")
        return False
    
    # Изпълняване на cargo test
    success, output = run_command(
        ["cargo", "test", "--all", "--workspace"],
        cwd=std_dir,
        description="Rust unit tests"
    )
    
    if success:
        print_success("Всички Rust unit tests преминаха успешно")
        return True
    else:
        print_error("Някои Rust unit tests не преминаха")
        return False

def test_zhar_conformance():
    """Изпълнява ЖАР conformance tests"""
    print_header("ЖАР Conformance Tests")
    
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    conformance_dir = project_root / "std" / "tests" / "conformance"
    
    if not conformance_dir.exists():
        print_warning(f"Conformance директорията не съществува: {conformance_dir}")
        return True  # Не е критично
    
    # Намиране на всички .zhar тестове
    test_files = list(conformance_dir.glob("*.zhar"))
    
    if not test_files:
        print_warning("Няма намерени .zhar тестови файлове")
        return True
    
    print(f"Намерени {len(test_files)} тестови файла:")
    for test_file in test_files:
        print(f"  - {test_file.name}")
    
    # Проверка дали zhar командата съществува
    # За сега използваме python -m core.bg_interpreter
    # В бъдеще ще използваме zhar командата
    
    failed_tests = []
    
    for test_file in test_files:
        print(f"\nИзпълнявам: {test_file.name}")
        
        # За сега използваме Python интерпретатора
        # В бъдеще: zhar test {test_file}
        success, output = run_command(
            ["python3", "-m", "core.bg_interpreter", str(test_file)],
            cwd=project_root,
            description=f"Conformance test: {test_file.name}"
        )
        
        if not success:
            failed_tests.append(test_file.name)
            print_error(f"Тестът {test_file.name} не премина")
        else:
            print_success(f"Тестът {test_file.name} премина успешно")
    
    if failed_tests:
        print_error(f"Неуспешни тестове: {', '.join(failed_tests)}")
        return False
    
    print_success("Всички ЖАР conformance tests преминаха успешно")
    return True

def main():
    """Главна функция"""
    print_header("ЖАР Standard Library Test Suite")
    
    # Проверка на аргументи
    test_type = None
    if len(sys.argv) > 1:
        test_type = sys.argv[1]
    
    all_passed = True
    
    if test_type is None or test_type == "rust" or test_type == "all":
        if not test_rust_unit_tests():
            all_passed = False
    
    if test_type is None or test_type == "zhar" or test_type == "all":
        if not test_zhar_conformance():
            all_passed = False
    
    # Обобщение
    print_header("Резултати")
    
    if all_passed:
        print_success("Всички тестове преминаха успешно!")
        return 0
    else:
        print_error("Някои тестове не преминаха")
        return 1

if __name__ == "__main__":
    sys.exit(main())

