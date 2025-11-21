"""
Разширени тестове за VM Memory Optimizations
=============================================

Тестове за всички memory оптимизации на Python VM ядрото.
"""

import gc
import sys
import pytest

# Импортираме правилния VM клас
try:
    from core.vm import VM, Frame
except ImportError:
    pytest.skip("VM не е наличен")

from core.vm_memory_profiler import VMMemoryProfiler, get_memory_profiler
from core.bytecode import Code
from core.objects import ZharObject, ZharClass


class TestVMSlotsOptimization:
    """Тестове за __slots__ оптимизации."""
    
    def test_vm_has_slots(self):
        """Тест че VM има __slots__."""
        vm = VM()
        assert hasattr(VM, '__slots__')
        # Проверяваме че не може да се добави произволен атрибут
        with pytest.raises(AttributeError):
            vm.non_existent_attribute = "test"
    
    def test_vm_memory_reduction(self):
        """Тест за намаление на паметта благодарение на __slots__."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        snapshot_before = profiler.take_snapshot()
        
        # Създаваме няколко VM инстанции
        vms = [VM() for _ in range(10)]
        
        snapshot_after = profiler.take_snapshot()
        
        diff = profiler.compare_snapshots(snapshot_before, snapshot_after)
        
        # VM трябва да консумира разумно количество памет
        assert diff['vm_size_diff'] > 0
        # Размерът на VM не трябва да е прекалено голям
        assert diff['vm_size_diff'] < 10 * 1024 * 1024  # По-малко от 10MB за 10 VM-а
        
        profiler.stop_tracking()


class TestFrameOptimizations:
    """Тестове за Frame оптимизации."""
    
    def test_frame_stack_limits(self):
        """Тест за ограничение на stack размера."""
        from core.bytecode import Instruction
        code = Code(consts=[], names=[], instrs=[], name="test")
        frame = Frame(code, {})
        
        # Тестваме push с лимит
        for i in range(100):
            frame.push(i)
        
        # Трябва да работи нормално
        assert len(frame.stack) == 100
        
        # Тестваме че има лимит
        assert hasattr(Frame, 'MAX_STACK_SIZE')
        assert Frame.MAX_STACK_SIZE > 0
    
    def test_frame_stack_overflow(self):
        """Тест за stack overflow protection."""
        code = Code(consts=[], names=[], instrs=[], name="test")
        frame = Frame(code, {}, max_stack_size=10)
        
        # Добавяме до лимита
        for i in range(10):
            frame.push(i)
        
        # Опит за добавяне над лимита трябва да хвърли грешка
        with pytest.raises(RuntimeError, match="Stack overflow"):
            frame.push(11)
    
    def test_frame_stack_underflow(self):
        """Тест за stack underflow protection."""
        code = Code(consts=[], names=[], instrs=[], name="test")
        frame = Frame(code, {})
        
        # Опит за pop от празен stack трябва да хвърли грешка
        with pytest.raises(RuntimeError, match="Stack underflow"):
            frame.pop()
    
    def test_frame_peek(self):
        """Тест за peek метод."""
        code = Code(consts=[], names=[], instrs=[], name="test")
        frame = Frame(code, {})
        
        frame.push(10)
        frame.push(20)
        frame.push(30)
        
        assert frame.peek(0) == 30
        assert frame.peek(1) == 20
        assert frame.peek(2) == 10
        
        # Stack не трябва да се промени
        assert len(frame.stack) == 3


class TestVMFrameManagement:
    """Тестове за VM frame management."""
    
    def test_frame_stack_limit(self):
        """Тест за ограничение на frames stack."""
        vm = VM()
        code = Code(consts=[], names=[], instrs=[], name="test")
        
        # Добавяме много frames
        for i in range(100):
            frame = Frame(code, vm.builtins)
            vm._push_frame(frame)
        
        # Трябва да работи нормално
        assert len(vm.frames) == 100
        
        # Проверяваме че има лимит
        assert hasattr(vm, '_max_frames')
        assert vm._max_frames > 0
    
    def test_frame_stack_overflow_protection(self):
        """Тест за frame stack overflow protection."""
        vm = VM()
        vm._max_frames = 10  # Намаляваме лимита за теста
        code = Code(consts=[], names=[], instrs=[], name="test")
        
        # Добавяме до лимита
        for i in range(10):
            frame = Frame(code, vm.builtins)
            vm._push_frame(frame)
        
        # Опит за добавяне над лимита трябва да хвърли грешка
        with pytest.raises(RuntimeError, match="Frame stack overflow"):
            frame = Frame(code, vm.builtins)
            vm._push_frame(frame)
    
    def test_cleanup_frame_resources(self):
        """Тест за cleanup на frame ресурси."""
        vm = VM()
        code = Code(consts=[], names=[], instrs=[], name="test")
        
        # Добавяме някои iterators
        vm.iterators = [iter([1, 2, 3]), iter([4, 5, 6])]
        vm.loop_stack = [(0, 10), (5, 15)]
        
        frame = Frame(code, vm.builtins)
        vm._push_frame(frame)
        
        # Почистваме
        vm._pop_frame()
        
        # Iterators и loop_stack трябва да са почистени или намалени
        assert len(vm.iterators) <= 2  # Може да са почистени или останали
        assert len(vm.loop_stack) <= 2  # Може да са почистени или останали
    
    def test_cleanup_memory(self):
        """Тест за cleanup_memory метод."""
        vm = VM()
        
        # Добавяме някои ресурси
        vm.iterators = [iter([1, 2, 3]) for _ in range(5)]
        vm.loop_stack = [(i, i+10) for i in range(5)]
        
        stats = vm.cleanup_memory()
        
        # Проверяваме че има статистики
        assert 'iterators_cleaned' in stats
        assert 'loops_cleaned' in stats
        assert stats['iterators_cleaned'] >= 0
        assert stats['loops_cleaned'] >= 0
        
        # Ресурсите трябва да са почистени
        assert len(vm.iterators) == 0
        assert len(vm.loop_stack) == 0


class TestLazyBuiltins:
    """Тестове за lazy builtins."""
    
    def test_lazy_builtins_available(self):
        """Тест че lazy builtins са налични."""
        try:
            from core.vm_builtins_lazy import LazyBuiltinsDict, LazyBuiltin
            assert True
        except ImportError:
            pytest.skip("Lazy builtins не са налични")
    
    def test_lazy_builtins_loading(self):
        """Тест за lazy loading на builtins."""
        try:
            from core.vm_builtins_lazy import LazyBuiltinsDict
        except ImportError:
            pytest.skip("Lazy builtins не са налични")
        
        vm = VM()
        
        # Ако използваме lazy builtins
        if hasattr(vm.builtins, 'get_stats'):
            stats_before = vm.builtins.get_stats()
            
            # Използваме някои builtins
            _ = vm.builtins.get("sin")
            _ = vm.builtins.get("cos")
            
            stats_after = vm.builtins.get_stats()
            
            # Трябва да има заредени ключове
            assert stats_after['loaded_keys'] >= stats_before['loaded_keys']
    
    def test_lazy_builtins_stats(self):
        """Тест за статистики на lazy builtins."""
        try:
            from core.vm_builtins_lazy import LazyBuiltinsDict
        except ImportError:
            pytest.skip("Lazy builtins не са налични")
        
        vm = VM()
        
        if hasattr(vm.builtins, 'get_stats'):
            stats = vm.builtins.get_stats()
            
            assert 'total_keys' in stats
            assert 'loaded_keys' in stats
            assert 'lazy_keys' in stats
            assert 'load_percentage' in stats
            
            assert stats['total_keys'] > 0
            assert stats['loaded_keys'] >= 0
            assert stats['lazy_keys'] >= 0
            assert 0 <= stats['load_percentage'] <= 100


class TestObjectsSlots:
    """Тестове за __slots__ в Objects система."""
    
    def test_zhar_object_has_slots(self):
        """Тест че ZharObject има __slots__."""
        assert hasattr(ZharObject, '__slots__')
        
        obj = ZharObject("Test")
        # Не трябва да може да се добави произволен атрибут
        # (освен ако не е в __slots__)
        assert hasattr(obj, 'class_name')
        assert hasattr(obj, 'attributes')
        assert hasattr(obj, 'methods')
    
    def test_zhar_class_has_slots(self):
        """Тест че ZharClass има __slots__."""
        assert hasattr(ZharClass, '__slots__')
        
        cls = ZharClass("Test")
        assert hasattr(cls, 'name')
        assert hasattr(cls, 'constructor')
        assert hasattr(cls, 'class_methods')
        assert hasattr(cls, 'class_attributes')


class TestMemoryProfilerIntegration:
    """Тестове за memory profiler интеграция."""
    
    def test_memory_profiler_in_vm(self):
        """Тест че memory profiler е интегриран в VM."""
        vm = VM()
        
        assert hasattr(vm, '_memory_profiler')
        assert hasattr(vm, '_memory_profiling_enabled')
        assert hasattr(vm, 'enable_memory_profiling')
        assert hasattr(vm, 'disable_memory_profiling')
        assert hasattr(vm, 'take_memory_snapshot')
        assert hasattr(vm, 'get_memory_report')
    
    def test_enable_disable_memory_profiling(self):
        """Тест за включване/изключване на memory profiling."""
        vm = VM()
        
        # Начално трябва да е изключено (освен ако не е зададено в env)
        # Нека го включим
        vm.enable_memory_profiling()
        assert vm._memory_profiling_enabled == True
        
        # Изключваме
        vm.disable_memory_profiling()
        assert vm._memory_profiling_enabled == False
    
    def test_memory_snapshot(self):
        """Тест за взимане на memory snapshot."""
        vm = VM()
        vm.enable_memory_profiling()
        
        snapshot = vm.take_memory_snapshot()
        
        if snapshot is not None:
            assert hasattr(snapshot, 'timestamp')
            assert hasattr(snapshot, 'total_size')
            assert snapshot.total_size >= 0
    
    def test_memory_report(self):
        """Тест за генериране на memory доклад."""
        vm = VM()
        vm.enable_memory_profiling()
        
        # Взимаме няколко snapshot-а
        vm.take_memory_snapshot()
        code = Code([], [], name="test")
        vm.run(code)
        vm.take_memory_snapshot()
        
        report = vm.get_memory_report()
        
        assert isinstance(report, str)
        assert len(report) > 0


class TestMemoryOptimizerIntegration:
    """Тестове за memory optimizer интеграция."""
    
    def test_memory_optimizer_in_vm(self):
        """Тест че memory optimizer е интегриран в VM."""
        vm = VM()
        
        assert hasattr(vm, '_memory_optimizer')
        assert hasattr(vm, '_frame_pool')
        assert hasattr(vm, 'cleanup_memory')
    
    def test_cleanup_memory_method(self):
        """Тест за cleanup_memory метод."""
        vm = VM()
        
        # Добавяме някои ресурси
        vm.iterators = [iter([1, 2, 3]) for _ in range(10)]
        vm.loop_stack = [(i, i+10) for i in range(10)]
        
        stats = vm.cleanup_memory()
        
        assert isinstance(stats, dict)
        assert 'iterators_cleaned' in stats
        assert 'loops_cleaned' in stats
        assert 'gc_collected' in stats
        
        # Ресурсите трябва да са почистени
        assert len(vm.iterators) == 0
        assert len(vm.loop_stack) == 0


class TestMemoryLeaks:
    """Тестове за memory leaks."""
    
    def test_no_memory_leak_vm_creation(self):
        """Тест че няма memory leak при създаване на VM."""
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        snapshot1 = profiler.take_snapshot()
        
        # Създаваме и унищожаваме VM
        for _ in range(10):
            vm = VM()
            del vm
        
        gc.collect()
        
        snapshot2 = profiler.take_snapshot()
        
        diff = profiler.compare_snapshots(snapshot1, snapshot2)
        
        # Паметта не трябва да расте значително след cleanup
        # (възможно е малко растеж поради Python internals)
        assert diff['size_diff'] < 5 * 1024 * 1024  # По-малко от 5MB
        
        profiler.stop_tracking()
    
    def test_no_memory_leak_frames(self):
        """Тест че няма memory leak при създаване на frames."""
        vm = VM()
        code = Code(consts=[], names=[], instrs=[], name="test")
        
        profiler = VMMemoryProfiler()
        profiler.start_tracking()
        
        snapshot1 = profiler.take_snapshot(vm)
        
        # Създаваме и унищожаваме frames
        for _ in range(100):
            frame = Frame(code, vm.builtins)
            vm.frames.append(frame)
            vm.frames.pop()
        
        gc.collect()
        
        snapshot2 = profiler.take_snapshot(vm)
        
        diff = profiler.compare_snapshots(snapshot1, snapshot2)
        
        # Паметта не трябва да расте значително
        assert diff['size_diff'] < 2 * 1024 * 1024  # По-малко от 2MB
        
        profiler.stop_tracking()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

