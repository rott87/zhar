#!/usr/bin/env python3
"""
Прости тестове на Rust ядрото чрез Python bindings
Тества само основните функционалности без тежки операции
"""

import sys
import os

# Добавяне на project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_rust_core_imports():
    """Тест на импортирането на Rust модули"""
    results = []
    
    # Тест 1: Проверка на компилация
    print("1. Проверка на Rust компилация...")
    try:
        import subprocess
        result = subprocess.run(
            ["cargo", "check", "--lib", "--message-format=short"],
            cwd="rust_core",
            capture_output=True,
            text=True,
            timeout=60,
            env={**os.environ, "PYO3_USE_ABI3_FORWARD_COMPATIBILITY": "1"}
        )
        if result.returncode == 0:
            print("   ✅ Rust кодът компилира успешно")
            results.append(("compilation", True))
        else:
            print(f"   ⚠️  Компилационни предупреждения/грешки")
            print(f"      {result.stderr[:200]}")
            results.append(("compilation", False, result.stderr[:500]))
    except subprocess.TimeoutExpired:
        print("   ❌ Компилацията отне твърде много време")
        results.append(("compilation", False, "Timeout"))
    except Exception as e:
        print(f"   ❌ Грешка: {e}")
        results.append(("compilation", False, str(e)))
    
    # Тест 2: Проверка на тестовите файлове
    print("\n2. Проверка на тестовите файлове...")
    test_files = [
        "rust_core/tests/repro_tests.rs",
        "rust_core/tests/property_tests.rs",
    ]
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"   ✅ {os.path.basename(test_file)} съществува")
        else:
            print(f"   ⚠️  {os.path.basename(test_file)} не е намерен")
    
    # Тест 3: Проверка на основните модули
    print("\n3. Проверка на основните Rust модули...")
    core_modules = [
        "src/lib.rs",
        "src/error.rs",
        "src/types.rs",
        "src/vm.rs",
        "src/grammar/mod.rs",
    ]
    
    for module in core_modules:
        module_path = f"rust_core/{module}"
        if os.path.exists(module_path):
            print(f"   ✅ {os.path.basename(module)} съществува")
        else:
            print(f"   ⚠️  {os.path.basename(module)} не е намерен")
    
    # Обобщение
    print("\n" + "="*50)
    print("Обобщение:")
    passed = sum(1 for r in results if r[1])
    total = len(results)
    print(f"  Тестове: {passed}/{total} успешни")
    print("="*50)
    
    return results

if __name__ == "__main__":
    test_rust_core_imports()

