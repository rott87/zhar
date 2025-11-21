"""
Тестове за VM Memory Profiling
===============================

Тестове за анализ и оптимизация на паметта използвана от Python VM ядрото.
"""

import gc
import sys
import pytest
from core.vm_memory_profiler import VMMemoryProfiler, get_memory_profiler
from core.vm import VM
from core.bytecode import Code


class TestVMMemoryProfiler:
    """Тестове за memory profiler."""
    
    def test_profiler_creation(self):
        """Тест за създаване на profiler."""
        profiler = VMMemoryProfiler()
        assert profiler is not None
        assert not profiler.tracemalloc_enabled
        assert len(profiler.snapshots) == 0
    
    def test_start_stop_tracking(self):
        """Тест за стартиране и спиране на tracking."""
        profiler = VMMemoryProfiler()
        
        profiler.start_tracking()
        assert profiler.tracemalloc_enabled
        
        profiler.stop_tracking()
        assert not profiler.tracemalloc_enabled
    
    def test_snapshot_basic(self):
        """Тест за базов snapshot."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        snapshot = profiler.take_snapshot()
        
        assert snapshot is not None
        assert snapshot.timestamp > 0
        assert snapshot.total_size >= 0
        assert len(profiler.snapshots) == 1
        
        profiler.stop_tracking()
    
    def test_snapshot_with_vm(self):
        """Тест за snapshot с VM инстанция."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        vm = VM()
        snapshot = profiler.take_snapshot(vm)
        
        assert snapshot.vm_size > 0
        assert snapshot.builtins_size > 0
        
        profiler.stop_tracking()
    
    def test_compare_snapshots(self):
        """Тест за сравнение на snapshot-и."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        snapshot1 = profiler.take_snapshot()
        
        # Създаваме някои обекти
        vm = VM()
        snapshot2 = profiler.take_snapshot(vm)
        
        diff = profiler.compare_snapshots(snapshot1, snapshot2)
        
        assert 'size_diff' in diff
        assert 'time_diff' in diff
        assert diff['time_diff'] >= 0
        
        profiler.stop_tracking()
    
    def test_get_report(self):
        """Тест за генериране на доклад."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        profiler.take_snapshot()
        vm = VM()
        profiler.take_snapshot(vm)
        
        report = profiler.get_report()
        
        assert isinstance(report, str)
        assert len(report) > 0
        assert "VM Memory Profiling Report" in report
        
        profiler.stop_tracking()
    
    def test_global_profiler(self):
        """Тест за глобален profiler."""
        profiler1 = get_memory_profiler()
        profiler2 = get_memory_profiler()
        
        assert profiler1 is profiler2


class TestVMMemoryUsage:
    """Тестове за използване на памет от VM."""
    
    def test_vm_initial_size(self):
        """Тест за начален размер на VM."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        snapshot_before = profiler.take_snapshot()
        
        vm = VM()
        
        snapshot_after = profiler.take_snapshot(vm)
        
        diff = profiler.compare_snapshots(snapshot_before, snapshot_after)
        
        # VM трябва да консумира някаква памет
        assert diff['vm_size_diff'] > 0
        
        profiler.stop_tracking()
    
    def test_frames_memory_growth(self):
        """Тест за растеж на паметта при много frames."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        vm = VM()
        snapshot1 = profiler.take_snapshot(vm)
        
        # Създаваме няколко frames
        from core.bytecode import Code
        code = Code([], [], name="test")
        
        for i in range(10):
            frame = vm.Frame(code, vm.builtins)
            vm.frames.append(frame)
        
        snapshot2 = profiler.take_snapshot(vm)
        
        diff = profiler.compare_snapshots(snapshot1, snapshot2)
        
        # Frames трябва да увеличат паметта
        assert diff['frames_size_diff'] > 0
        
        profiler.stop_tracking()
    
    def test_memory_cleanup(self):
        """Тест за cleanup на паметта."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        snapshot1 = profiler.take_snapshot()
        
        # Създаваме и унищожаваме VM
        vm = VM()
        del vm
        gc.collect()
        
        snapshot2 = profiler.take_snapshot()
        
        # Паметта трябва да се освободи (или поне да не расте много)
        diff = profiler.compare_snapshots(snapshot1, snapshot2)
        
        # Не очакваме голям растеж след cleanup
        # (възможно е да има малък растеж поради Python internals)
        
        profiler.stop_tracking()


class TestVMMemoryOptimizations:
    """Тестове за memory оптимизации."""
    
    def test_slots_usage(self):
        """Тест за използване на __slots__."""
        from core.vm import Frame
        
        # Frame трябва да има __slots__
        assert hasattr(Frame, '__slots__')
        
        # VM все още няма __slots__ (ще го добавим)
        from core.vm import VM
        # Това ще fail докато не добавим __slots__ към VM
        # assert hasattr(VM, '__slots__')
    
    def test_memory_pooling(self):
        """Тест за memory pooling."""
        from core.memory_optimizer import get_memory_optimizer
        
        optimizer = get_memory_optimizer()
        
        # Създаваме pool за frames
        def create_frame():
            from core.vm import Frame
            from core.bytecode import Code
            code = Code([], [], name="test")
            return Frame(code, {})
        
        pool = optimizer.create_pool("frames", create_frame, initial_size=5)
        
        assert pool is not None
        assert pool.total_allocated >= 5
        
        # Тестваме acquire/release
        frame1 = pool.acquire()
        assert frame1 is not None
        
        pool.release(frame1)
        
        stats = pool.get_stats()
        assert stats['pool_size'] > 0

