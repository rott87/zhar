#!/usr/bin/env python3
"""
Скрипт за анализ на VM паметта
================================

Този скрипт анализира използването на памет от Python VM ядрото,
преди и след оптимизациите.
"""

import sys
import os
import gc

# Добавяме пътя към проекта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.vm import VM
from core.vm_memory_profiler import get_memory_profiler
from core.bytecode import Code


def analyze_vm_memory():
    """Анализира паметта използвана от VM."""
    print("=" * 70)
    print("VM Memory Analysis")
    print("=" * 70)
    print()
    
    # Започваме profiling
    profiler = get_memory_profiler()
    profiler.start_tracking()
    
    # Snapshot преди създаване на VM
    print("1. Взимане на начален snapshot...")
    snapshot_before = profiler.take_snapshot()
    print(f"   Начална памет: {snapshot_before.total_size / 1024 / 1024:.2f} MB")
    print()
    
    # Създаваме VM
    print("2. Създаване на VM инстанция...")
    vm = VM()
    snapshot_after_vm = profiler.take_snapshot(vm)
    print(f"   Памет след VM: {snapshot_after_vm.total_size / 1024 / 1024:.2f} MB")
    
    diff_vm = profiler.compare_snapshots(snapshot_before, snapshot_after_vm)
    print(f"   Разлика: {diff_vm['size_diff'] / 1024 / 1024:.2f} MB")
    print(f"   VM размер: {snapshot_after_vm.vm_size / 1024:.2f} KB")
    print(f"   Builtins размер: {snapshot_after_vm.builtins_size / 1024:.2f} KB")
    print()
    
    # Тестваме изпълнение на код
    print("3. Тестване на изпълнение на код...")
    from core.bytecode import Instruction
    code = Code(
        consts=[10, 20],
        names=[],
        instrs=[
            Instruction("LOAD_CONST", 0),
            Instruction("LOAD_CONST", 1),
            Instruction("BINARY_ADD", None),
            Instruction("RETURN_VALUE", None),
        ],
        name="test",
    )
    
    snapshot_before_run = profiler.take_snapshot(vm)
    result = vm.run(code)
    snapshot_after_run = profiler.take_snapshot(vm)
    
    print(f"   Резултат: {result}")
    diff_run = profiler.compare_snapshots(snapshot_before_run, snapshot_after_run)
    print(f"   Памет след изпълнение: {snapshot_after_run.total_size / 1024 / 1024:.2f} MB")
    print(f"   Разлика: {diff_run['size_diff'] / 1024:.2f} KB")
    print()
    
    # Тестваме много frames
    print("4. Тестване на много frames...")
    snapshot_before_frames = profiler.take_snapshot(vm)
    
    from core.vm import Frame
    for i in range(10):
        frame = Frame(code, vm.builtins)
        vm._push_frame(frame)
    
    snapshot_after_frames = profiler.take_snapshot(vm)
    diff_frames = profiler.compare_snapshots(snapshot_before_frames, snapshot_after_frames)
    
    print(f"   Памет след 10 frames: {snapshot_after_frames.total_size / 1024 / 1024:.2f} MB")
    print(f"   Разлика: {diff_frames['size_diff'] / 1024:.2f} KB")
    print(f"   Frames размер: {snapshot_after_frames.frames_size / 1024:.2f} KB")
    print()
    
    # Почистване
    print("5. Почистване на паметта...")
    vm.frames = []
    cleanup_stats = vm.cleanup_memory()
    gc.collect()
    
    snapshot_after_cleanup = profiler.take_snapshot(vm)
    diff_cleanup = profiler.compare_snapshots(snapshot_after_frames, snapshot_after_cleanup)
    
    print(f"   Памет след cleanup: {snapshot_after_cleanup.total_size / 1024 / 1024:.2f} MB")
    print(f"   Разлика: {diff_cleanup['size_diff'] / 1024:.2f} KB")
    print(f"   Cleanup статистики: {cleanup_stats}")
    print()
    
    # Финален доклад
    print("=" * 70)
    print("Финален доклад")
    print("=" * 70)
    print()
    print(profiler.get_report())
    print()
    
    # Статистики за lazy builtins (ако са активирани)
    if hasattr(vm.builtins, 'get_stats'):
        print("Lazy Builtins статистики:")
        stats = vm.builtins.get_stats()
        print(f"  Общо ключове: {stats['total_keys']}")
        print(f"  Заредени ключове: {stats['loaded_keys']}")
        print(f"  Lazy ключове: {stats['lazy_keys']}")
        print(f"  Процент заредени: {stats['load_percentage']:.1f}%")
        print()
    
    profiler.stop_tracking()


if __name__ == "__main__":
    try:
        analyze_vm_memory()
    except Exception as e:
        print(f"Грешка: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

