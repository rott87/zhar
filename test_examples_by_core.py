#!/usr/bin/env python3
"""
Скрипт за тестване на примерите с различните ядра един по един.
Оптимизиран за минимално използване на RAM.
"""
import subprocess
import sys
import time
from pathlib import Path
from collections import defaultdict

# Engine опции
ENGINES = ['vm', 'ast', 'bg', 'v3']
TIMEOUT = 30  # секунди на тест

def test_example(example_path, engine):
    """Тества един пример с един engine."""
    try:
        start_time = time.time()
        result = subprocess.run(
            [sys.executable, '-m', 'cli.zhar', '--engine', engine, 'run', str(example_path)],
            capture_output=True,
            timeout=TIMEOUT,
            text=True,
            cwd=Path(__file__).parent
        )
        elapsed = time.time() - start_time
        
        return {
            'success': result.returncode == 0,
            'returncode': result.returncode,
            'stdout': result.stdout[:500] if result.stdout else '',
            'stderr': result.stderr[:500] if result.stderr else '',
            'elapsed': elapsed
        }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'returncode': -1,
            'stdout': '',
            'stderr': f'Timeout след {TIMEOUT}s',
            'elapsed': TIMEOUT
        }
    except Exception as e:
        return {
            'success': False,
            'returncode': -2,
            'stdout': '',
            'stderr': str(e)[:500],
            'elapsed': 0
        }

def main():
    # Намери всички примери
    examples_dir = Path('examples')
    examples = sorted(examples_dir.rglob('*.zhar'))
    
    print(f"Намерени {len(examples)} примери за тестване")
    print(f"Engines: {', '.join(ENGINES)}")
    print(f"Timeout: {TIMEOUT}s на тест\n")
    
    # Статистика
    stats = defaultdict(lambda: {'success': 0, 'failed': 0, 'total': 0})
    results = []
    
    total_tests = len(examples) * len(ENGINES)
    current_test = 0
    
    # Тествай всеки пример с всеки engine
    for example in examples:
        example_name = str(example.relative_to(examples_dir))
        
        for engine in ENGINES:
            current_test += 1
            print(f"[{current_test}/{total_tests}] {example_name} ({engine})", end=' ... ', flush=True)
            
            result = test_example(example, engine)
            results.append({
                'example': example_name,
                'engine': engine,
                **result
            })
            
            stats[engine]['total'] += 1
            if result['success']:
                stats[engine]['success'] += 1
                print(f"✓ ({result['elapsed']:.2f}s)")
            else:
                stats[engine]['failed'] += 1
                print(f"✗ (код: {result['returncode']})")
                if result['stderr']:
                    print(f"    Грешка: {result['stderr'][:100]}")
    
    # Изведи статистика
    print("\n" + "="*60)
    print("СТАТИСТИКА ПО ЯДРА")
    print("="*60)
    
    for engine in ENGINES:
        s = stats[engine]
        success_rate = (s['success'] / s['total'] * 100) if s['total'] > 0 else 0
        print(f"\n{engine.upper()}:")
        print(f"  Успешни: {s['success']}/{s['total']} ({success_rate:.1f}%)")
        print(f"  Неуспешни: {s['failed']}")
    
    # Намери проблемни примери
    print("\n" + "="*60)
    print("ПРОБЛЕМНИ ПРИМЕРИ")
    print("="*60)
    
    failed_by_example = defaultdict(list)
    for r in results:
        if not r['success']:
            failed_by_example[r['example']].append(r['engine'])
    
    if failed_by_example:
        for example, engines in sorted(failed_by_example.items()):
            print(f"\n{example}:")
            for engine in engines:
                r = next(x for x in results if x['example'] == example and x['engine'] == engine)
                print(f"  - {engine}: код {r['returncode']}")
                if r['stderr']:
                    print(f"    {r['stderr'][:150]}")
    else:
        print("\nВсички примери са успешни! 🎉")
    
    # Обща статистика
    total_success = sum(s['success'] for s in stats.values())
    total_failed = sum(s['failed'] for s in stats.values())
    overall_rate = (total_success / total_tests * 100) if total_tests > 0 else 0
    
    print("\n" + "="*60)
    print(f"ОБЩО: {total_success}/{total_tests} успешни ({overall_rate:.1f}%)")
    print("="*60)

if __name__ == '__main__':
    main()

