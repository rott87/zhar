#!/usr/bin/env python3
"""
Тест на примери един по един - за да не ползва много RAM и процесор.

Всеки пример се тества отделно, последователно.
"""

import io
import sys
from pathlib import Path
from typing import Tuple, Optional

import pytest

from core.syntax.parser import parse
from core.compiler_bc import compile_program
from core.convert import convert_to_vm_tuple
from core.vm import VM


def execute_zhar_file(file_path: Path) -> Tuple[bool, str, Optional[Exception]]:
    """
    Изпълнява .zhar файл и връща (успех, изход, грешка).
    
    Args:
        file_path: Път към .zhar файла
        
    Returns:
        Tuple от (успех, изход_stdout, грешка_ако_има)
    """
    try:
        # Четене на файла
        source = file_path.read_text(encoding='utf-8')
        
        # Захващане на stdout
        output = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = output
        
        try:
            # Парсиране
            ast = parse(source)
            
            # Компилиране
            tuple_ast = convert_to_vm_tuple(ast)
            bytecode = compile_program(tuple_ast)
            
            # Изпълнение
            vm = VM()
            result = vm.run_module(bytecode)
            
            stdout_output = output.getvalue()
            return True, stdout_output, None
            
        finally:
            sys.stdout = old_stdout
            
    except Exception as e:
        if 'old_stdout' in locals():
            sys.stdout = old_stdout
        return False, "", e


def find_all_examples() -> list[Path]:
    """Намира всички .zhar примери в examples/ директорията."""
    examples_dir = Path(__file__).parent.parent / "examples"
    
    if not examples_dir.exists():
        return []
    
    # Намираме всички .zhar файлове
    examples = list(examples_dir.rglob("*.zhar"))
    
    # Филтрираме само working примери (ако има такава директория)
    working_examples = []
    for ex in examples:
        # Пропускаме bytecode файлове и legacy
        if ".bytecode" in str(ex) or "legacy" in str(ex):
            continue
        working_examples.append(ex)
    
    # Сортираме по път за предвидимост
    working_examples.sort()
    
    return working_examples


# Генерираме тестове динамично за всеки пример
EXAMPLES = find_all_examples()


@pytest.mark.parametrize("example_path", EXAMPLES, ids=lambda p: str(p.relative_to(Path(__file__).parent.parent)))
def test_example_one_by_one(example_path: Path):
    """
    Тест на един пример - изпълнява се последователно.
    
    Всеки пример се тества отделно за да не ползва много RAM и процесор.
    """
    success, output, error = execute_zhar_file(example_path)
    
    if not success:
        error_msg = str(error) if error else "Unknown error"
        pytest.fail(f"Example {example_path.name} failed: {error_msg}\nOutput: {output}")
    
    # Ако успешно изпълнение, тестът минава
    assert success, f"Example {example_path.name} should execute successfully"


if __name__ == "__main__":
    # За ръчно изпълнение
    print(f"Found {len(EXAMPLES)} examples")
    print()
    
    for i, example_path in enumerate(EXAMPLES, 1):
        print(f"[{i}/{len(EXAMPLES)}] Testing: {example_path.relative_to(Path(__file__).parent.parent)}")
        success, output, error = execute_zhar_file(example_path)
        
        if success:
            print(f"  ✅ PASSED")
            if output.strip():
                print(f"     Output: {output.strip()[:100]}...")
        else:
            print(f"  ❌ FAILED: {error}")
            print(f"     Output: {output[:200]}")
        
        print()

