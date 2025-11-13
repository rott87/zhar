#!/usr/bin/env python3
"""
Скрипт за тестване на работещите примери в Docker контейнера.
"""
import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.syntax.parser import parse
from core.compiler_bc import compile_program
from core.convert import convert_to_vm_tuple
from core.vm import VM


def test_example(file_path: Path) -> dict:
    """Тества един пример файл."""
    try:
        source = file_path.read_text(encoding='utf-8')
        
        # Parse
        ast = parse(source)
        if ast is None:
            return {
                'file': str(file_path),
                'success': False,
                'error': 'Parse returned None',
                'stage': 'parse'
            }
        
        # Compile
        vm_tuple = convert_to_vm_tuple(ast)
        code = compile_program(vm_tuple)
        
        # Execute
        vm = VM()
        result = vm.run(code)
        
        return {
            'file': str(file_path),
            'success': True,
            'result': str(result) if result is not None else 'None'
        }
    except Exception as e:
        return {
            'file': str(file_path),
            'success': False,
            'error': str(e),
            'error_type': type(e).__name__,
            'stage': 'execution'
        }


def test_all_examples(examples_dir: Path = None) -> dict:
    """Тества всички примери в директорията."""
    if examples_dir is None:
        examples_dir = Path(__file__).parent.parent / 'examples' / 'working'
    
    if not examples_dir.exists():
        return {
            'success': False,
            'error': f'Examples directory not found: {examples_dir}',
            'total': 0,
            'passed': 0,
            'failed': 0,
            'results': []
        }
    
    # Find all .zhar files
    example_files = list(examples_dir.rglob('*.zhar'))
    
    if not example_files:
        return {
            'success': False,
            'error': f'No .zhar files found in {examples_dir}',
            'total': 0,
            'passed': 0,
            'failed': 0,
            'results': []
        }
    
    results = []
    passed = 0
    failed = 0
    
    for file_path in sorted(example_files):
        result = test_example(file_path)
        results.append(result)
        if result['success']:
            passed += 1
        else:
            failed += 1
    
    return {
        'success': True,
        'total': len(example_files),
        'passed': passed,
        'failed': failed,
        'pass_rate': f'{(passed / len(example_files) * 100):.1f}%',
        'results': results
    }


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Тества работещите примери')
    parser.add_argument('--dir', type=str, help='Директория с примери (по подразбиране: examples/working)')
    parser.add_argument('--json', action='store_true', help='Изведи резултатите като JSON')
    parser.add_argument('--file', type=str, help='Тествай само един файл')
    
    args = parser.parse_args()
    
    if args.file:
        # Test single file
        file_path = Path(args.file)
        if not file_path.exists():
            print(f'❌ Файлът не съществува: {file_path}')
            sys.exit(1)
        
        result = test_example(file_path)
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            if result['success']:
                print(f"✅ {result['file']}")
            else:
                print(f"❌ {result['file']}: {result.get('error', 'Unknown error')}")
        sys.exit(0 if result['success'] else 1)
    else:
        # Test all examples
        examples_dir = Path(args.dir) if args.dir else None
        summary = test_all_examples(examples_dir)
        
        if args.json:
            print(json.dumps(summary, indent=2, ensure_ascii=False))
        else:
            print(f"\n=== Резултати от тестване на примери ===")
            print(f"Общо: {summary['total']}")
            print(f"✅ Успешни: {summary['passed']}")
            print(f"❌ Неуспешни: {summary['failed']}")
            print(f"📊 Успеваемост: {summary['pass_rate']}")
            
            if summary['failed'] > 0:
                print(f"\n❌ Неуспешни примери:")
                for result in summary['results']:
                    if not result['success']:
                        print(f"  - {result['file']}: {result.get('error', 'Unknown error')}")
        
        sys.exit(0 if summary['success'] and summary['failed'] == 0 else 1)

