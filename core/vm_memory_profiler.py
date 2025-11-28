"""
Memory Profiler за Python Core VM
==================================

Този модул предоставя инструменти за анализ на паметта използвана от Python VM ядрото.
"""

import gc
import sys
import tracemalloc
import weakref
from typing import Any, Dict, List, Optional, Tuple
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class MemorySnapshot:
    """Snapshot на текущото състояние на паметта."""

    timestamp: float
    total_size: int
    object_counts: Dict[str, int] = field(default_factory=dict)
    top_allocations: List[Tuple[str, int]] = field(default_factory=list)
    vm_size: int = 0
    frames_size: int = 0
    objects_size: int = 0
    builtins_size: int = 0


class VMMemoryProfiler:
    """Профилиране на паметта използвана от VM."""

    def __init__(self):
        self.tracemalloc_enabled = False
        self.snapshots: List[MemorySnapshot] = []
        self.vm_refs: List[weakref.ref] = []

    def start_tracking(self):
        """Започва tracking на паметта."""
        if not self.tracemalloc_enabled:
            tracemalloc.start()
            self.tracemalloc_enabled = True

    def stop_tracking(self):
        """Спира tracking на паметта."""
        if self.tracemalloc_enabled:
            tracemalloc.stop()
            self.tracemalloc_enabled = False

    def take_snapshot(self, vm_instance: Any = None) -> MemorySnapshot:
        """Взима snapshot на текущото състояние на паметта."""
        import time

        # Force garbage collection за по-точен snapshot
        gc.collect()

        snapshot = MemorySnapshot(
            timestamp=time.time(),
            total_size=0,
        )

        # Използваме tracemalloc ако е наличен
        if self.tracemalloc_enabled:
            current, peak = tracemalloc.get_traced_memory()
            snapshot.total_size = current

        # Анализ на обекти по тип
        object_counts: defaultdict[str, int] = defaultdict(int)
        total_size = 0

        for obj in gc.get_objects():
            obj_type = type(obj).__name__
            object_counts[obj_type] += 1

            # Опитваме се да изчислим размера
            try:
                size = sys.getsizeof(obj)
                total_size += size
            except (TypeError, AttributeError):
                pass

        snapshot.object_counts = dict(object_counts)
        if not snapshot.total_size:
            snapshot.total_size = total_size

        # Анализ на VM инстанция ако е предоставена
        if vm_instance is not None:
            snapshot.vm_size = self._estimate_vm_size(vm_instance)
            snapshot.frames_size = self._estimate_frames_size(vm_instance)
            snapshot.builtins_size = self._estimate_builtins_size(vm_instance)
            snapshot.objects_size = self._estimate_objects_size(vm_instance)

        # Top allocations от tracemalloc
        if self.tracemalloc_enabled:
            snapshot.top_allocations = self._get_top_allocations()

        self.snapshots.append(snapshot)
        return snapshot

    def _estimate_vm_size(self, vm: Any) -> int:
        """Оценява размера на VM инстанция."""
        size = 0
        try:
            size += sys.getsizeof(vm)

            # Ако има __dict__, добавяме и него
            if hasattr(vm, '__dict__'):
                size += sys.getsizeof(vm.__dict__)
                for key, value in vm.__dict__.items():
                    try:
                        size += sys.getsizeof(key) + sys.getsizeof(value)
                    except (TypeError, AttributeError):
                        pass

            # Ако има __slots__, добавяме и тях
            if hasattr(vm, '__slots__'):
                for slot in vm.__slots__:
                    if hasattr(vm, slot):
                        try:
                            size += sys.getsizeof(getattr(vm, slot))
                        except (TypeError, AttributeError):
                            pass
        except Exception:
            pass

        return size

    def _estimate_frames_size(self, vm: Any) -> int:
        """Оценява размера на frames."""
        size = 0
        try:
            if hasattr(vm, 'frames'):
                size += sys.getsizeof(vm.frames)
                for frame in vm.frames:
                    try:
                        size += sys.getsizeof(frame)
                        if hasattr(frame, '__dict__'):
                            size += sys.getsizeof(frame.__dict__)
                        if hasattr(frame, 'locals'):
                            size += sys.getsizeof(frame.locals)
                        if hasattr(frame, 'globals'):
                            size += sys.getsizeof(frame.globals)
                        if hasattr(frame, 'stack'):
                            size += sys.getsizeof(frame.stack)
                            for item in frame.stack:
                                try:
                                    size += sys.getsizeof(item)
                                except (TypeError, AttributeError):
                                    pass
                    except Exception:
                        pass
        except Exception:
            pass

        return size

    def _estimate_builtins_size(self, vm: Any) -> int:
        """Оценява размера на builtins речник."""
        size = 0
        try:
            if hasattr(vm, 'builtins'):
                size += sys.getsizeof(vm.builtins)
                for key, value in vm.builtins.items():
                    try:
                        size += sys.getsizeof(key) + sys.getsizeof(value)
                    except (TypeError, AttributeError):
                        pass
        except Exception:
            pass

        return size

    def _estimate_objects_size(self, vm: Any) -> int:
        """Оценява размера на обекти в паметта."""
        # Това е приблизителна оценка
        # В реалност трябва да се track-ват ZharObject инстанции
        size = 0
        try:
            for obj in gc.get_objects():
                obj_type = type(obj).__name__
                if 'Zhar' in obj_type or 'zhar' in str(type(obj)):
                    try:
                        size += sys.getsizeof(obj)
                        if hasattr(obj, '__dict__'):
                            size += sys.getsizeof(obj.__dict__)
                    except (TypeError, AttributeError):
                        pass
        except Exception:
            pass

        return size

    def _get_top_allocations(self, limit: int = 10) -> List[Tuple[str, int]]:
        """Връща top allocations от tracemalloc."""
        if not self.tracemalloc_enabled:
            return []

        try:
            snapshot = tracemalloc.take_snapshot()
            top_stats = snapshot.statistics('lineno')

            result = []
            for stat in top_stats[:limit]:
                result.append(
                    (
                        f"{stat.traceback[0].filename}:{stat.traceback[0].lineno}",
                        stat.size,
                    )
                )

            return result
        except Exception:
            return []

    def compare_snapshots(
        self, snapshot1: MemorySnapshot, snapshot2: MemorySnapshot
    ) -> Dict[str, Any]:
        """Сравнява два snapshot-а."""
        diff: Dict[str, Any] = {
            'time_diff': snapshot2.timestamp - snapshot1.timestamp,
            'size_diff': snapshot2.total_size - snapshot1.total_size,
            'size_diff_percent': (
                (
                    (snapshot2.total_size - snapshot1.total_size)
                    / snapshot1.total_size
                    * 100
                )
                if snapshot1.total_size > 0
                else 0
            ),
            'vm_size_diff': snapshot2.vm_size - snapshot1.vm_size,
            'frames_size_diff': snapshot2.frames_size - snapshot1.frames_size,
            'builtins_size_diff': snapshot2.builtins_size - snapshot1.builtins_size,
            'objects_size_diff': snapshot2.objects_size - snapshot1.objects_size,
        }

        # Сравнение на object counts
        object_diff = {}
        all_types = set(snapshot1.object_counts.keys()) | set(
            snapshot2.object_counts.keys()
        )
        for obj_type in all_types:
            count1 = snapshot1.object_counts.get(obj_type, 0)
            count2 = snapshot2.object_counts.get(obj_type, 0)
            if count2 != count1:
                object_diff[obj_type] = count2 - count1

        diff['object_count_diff'] = object_diff

        return diff

    def get_report(self) -> str:
        """Генерира текстов доклад за паметта."""
        if not self.snapshots:
            return "Няма snapshot-и за анализ."

        report = []
        report.append("=" * 60)
        report.append("VM Memory Profiling Report")
        report.append("=" * 60)
        report.append("")

        # Обща информация
        report.append(f"Общо snapshot-и: {len(self.snapshots)}")
        if len(self.snapshots) > 1:
            first = self.snapshots[0]
            last = self.snapshots[-1]
            diff = self.compare_snapshots(first, last)

            report.append("")
            report.append("Промяна в паметта:")
            report.append(f"  Време: {diff['time_diff']:.2f} секунди")
            report.append(f"  Размер: {diff['size_diff'] / 1024 / 1024:.2f} MB")
            report.append(f"  Процент: {diff['size_diff_percent']:.2f}%")
            report.append("")
            report.append("Промяна по компоненти:")
            report.append(f"  VM: {diff['vm_size_diff'] / 1024:.2f} KB")
            report.append(f"  Frames: {diff['frames_size_diff'] / 1024:.2f} KB")
            report.append(f"  Builtins: {diff['builtins_size_diff'] / 1024:.2f} KB")
            report.append(f"  Objects: {diff['objects_size_diff'] / 1024:.2f} KB")

        # Последен snapshot детайли
        if self.snapshots:
            last = self.snapshots[-1]
            report.append("")
            report.append("Последен snapshot:")
            report.append(f"  Общ размер: {last.total_size / 1024 / 1024:.2f} MB")
            report.append(f"  VM размер: {last.vm_size / 1024:.2f} KB")
            report.append(f"  Frames размер: {last.frames_size / 1024:.2f} KB")
            report.append(f"  Builtins размер: {last.builtins_size / 1024:.2f} KB")
            report.append(f"  Objects размер: {last.objects_size / 1024:.2f} KB")

            # Top object types
            if last.object_counts:
                report.append("")
                report.append("Top 10 обектни типове:")
                sorted_types = sorted(
                    last.object_counts.items(), key=lambda x: x[1], reverse=True
                )
                for obj_type, count in sorted_types[:10]:
                    report.append(f"  {obj_type}: {count}")

            # Top allocations
            if last.top_allocations:
                report.append("")
                report.append("Top 5 allocations:")
                for location, size in last.top_allocations[:5]:
                    report.append(f"  {location}: {size / 1024:.2f} KB")

        report.append("")
        report.append("=" * 60)

        return "\n".join(report)


# Глобален profiler инстанс
_profiler: Optional[VMMemoryProfiler] = None


def get_memory_profiler() -> VMMemoryProfiler:
    """Връща глобален memory profiler инстанс."""
    global _profiler
    if _profiler is None:
        _profiler = VMMemoryProfiler()
    return _profiler
