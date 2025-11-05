"""
ЖАР 1.8 - Професионална debug и profiling система
Интерактивен дебъгер, breakpoints, step-by-step изпълнение
"""

from typing import Dict, List, Any, Optional, Callable, Set
from dataclasses import dataclass
from .bytecode import Code, Instruction
from .exceptions import ZharException, ZharSourceLocation
import time
import sys

@dataclass
class Breakpoint:
    """Breakpoint в кода"""
    file: str
    line: int
    condition: Optional[str] = None
    hit_count: int = 0
    enabled: bool = True
    
    def __str__(self) -> str:
        status = "enabled" if self.enabled else "disabled"
        condition_str = f" if {self.condition}" if self.condition else ""
        return f"Breakpoint at {self.file}:{self.line} ({status}){condition_str} [hit {self.hit_count} times]"

class Debugger:
    """Интерактивен дебъгер за ЖАР"""
    
    def __init__(self):
        self.breakpoints: List[Breakpoint] = []
        self.is_debugging = False
        self.step_mode = False
        self.step_into = False
        self.step_over = False
        self.current_frame: Optional[Any] = None
        self.watch_expressions: Dict[str, str] = {}
        self.command_history: List[str] = []
        
    def add_breakpoint(self, file: str, line: int, condition: Optional[str] = None) -> int:
        """Добавя breakpoint"""
        bp = Breakpoint(file=file, line=line, condition=condition)
        self.breakpoints.append(bp)
        return len(self.breakpoints) - 1
    
    def remove_breakpoint(self, index: int) -> bool:
        """Премахва breakpoint по индекс"""
        if 0 <= index < len(self.breakpoints):
            del self.breakpoints[index]
            return True
        return False
    
    def enable_breakpoint(self, index: int) -> bool:
        """Включва breakpoint"""
        if 0 <= index < len(self.breakpoints):
            self.breakpoints[index].enabled = True
            return True
        return False
    
    def disable_breakpoint(self, index: int) -> bool:
        """Изключва breakpoint"""
        if 0 <= index < len(self.breakpoints):
            self.breakpoints[index].enabled = False
            return True
        return False
    
    def list_breakpoints(self) -> List[str]:
        """Списък с breakpoints"""
        result = []
        for i, bp in enumerate(self.breakpoints):
            result.append(f"{i}: {bp}")
        return result
    
    def should_break(self, file: str, line: int, locals_dict: Dict[str, Any] = None) -> bool:
        """Проверява дали трябва да спре на тази позиция"""
        for bp in self.breakpoints:
            if not bp.enabled:
                continue
                
            if bp.file == file and bp.line == line:
                bp.hit_count += 1
                
                # Провери условие ако има такова
                if bp.condition and locals_dict:
                    try:
                        # За опростяване, направо evaluираме условието
                        # В реална имплементация би трябвало да парсираме и изчисляваме
                        result = self._evaluate_condition(bp.condition, locals_dict)
                        return bool(result)
                    except:
                        return True  # Ако има грешка в условието, спирай
                
                return True
        return False
    
    def _evaluate_condition(self, condition: str, locals_dict: Dict[str, Any]) -> Any:
        """Опростено оценяване на условие"""
        # За демо цели - в реалността би трябвало пълен expression evaluator
        if "==" in condition:
            parts = condition.split("==")
            if len(parts) == 2:
                var_name = parts[0].strip()
                expected_value = parts[1].strip().strip("'\"")
                if var_name in locals_dict:
                    return str(locals_dict[var_name]) == expected_value
        return True
    
    def add_watch(self, name: str, expression: str):
        """Добавя watch expression"""
        self.watch_expressions[name] = expression
    
    def remove_watch(self, name: str) -> bool:
        """Премахва watch expression"""
        if name in self.watch_expressions:
            del self.watch_expressions[name]
            return True
        return False
    
    def evaluate_watches(self, locals_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Оценява всички watch expressions"""
        results = {}
        for name, expr in self.watch_expressions.items():
            try:
                results[name] = self._evaluate_expression(expr, locals_dict)
            except Exception as e:
                results[name] = f"<error: {e}>"
        return results
    
    def _evaluate_expression(self, expr: str, locals_dict: Dict[str, Any]) -> Any:
        """Опростено оценяване на израз"""
        expr = expr.strip()
        
        # Проста променлива
        if expr in locals_dict:
            return locals_dict[expr]
        
        # Аритметични операции (опростено)
        if "+" in expr:
            parts = expr.split("+")
            if len(parts) == 2:
                left = parts[0].strip()
                right = parts[1].strip()
                left_val = locals_dict.get(left, 0) if left in locals_dict else int(left) if left.isdigit() else 0
                right_val = locals_dict.get(right, 0) if right in locals_dict else int(right) if right.isdigit() else 0
                return left_val + right_val
        
        return f"<unknown: {expr}>"
    
    def interactive_debug(self, frame, file: str, line: int):
        """Интерактивна debug сесия"""
        self.current_frame = frame
        print(f"\n>>> Breakpoint hit at {file}:{line}")
        
        # Показвай контекст
        self._show_context(frame, line)
        
        while True:
            try:
                command = input("(zhar-debug) ").strip()
                if not command:
                    continue
                
                self.command_history.append(command)
                
                if command in ["c", "continue"]:
                    self.step_mode = False
                    break
                elif command in ["s", "step"]:
                    self.step_mode = True
                    self.step_into = True
                    break
                elif command in ["n", "next"]:
                    self.step_mode = True
                    self.step_over = True
                    break
                elif command in ["l", "list"]:
                    self._show_context(frame, line)
                elif command.startswith("p "):
                    # Print variable
                    var_name = command[2:].strip()
                    self._print_variable(frame, var_name)
                elif command.startswith("b "):
                    # Add breakpoint
                    args = command[2:].split()
                    if len(args) >= 2:
                        file_arg, line_arg = args[0], args[1]
                        condition = " ".join(args[2:]) if len(args) > 2 else None
                        bp_id = self.add_breakpoint(file_arg, int(line_arg), condition)
                        print(f"Breakpoint {bp_id} added at {file_arg}:{line_arg}")
                elif command == "info breakpoints":
                    for bp_info in self.list_breakpoints():
                        print(bp_info)
                elif command.startswith("watch "):
                    # Add watch
                    expr = command[6:].strip()
                    self.add_watch(f"watch_{len(self.watch_expressions)}", expr)
                    print(f"Watch added: {expr}")
                elif command == "watches":
                    # Show watches
                    watches = self.evaluate_watches(frame.locals if hasattr(frame, 'locals') else {})
                    for name, value in watches.items():
                        print(f"{name}: {value}")
                elif command in ["q", "quit"]:
                    sys.exit(0)
                elif command == "help":
                    self._show_help()
                else:
                    print(f"Unknown command: {command}. Type 'help' for commands.")
                    
            except KeyboardInterrupt:
                print("\nUse 'q' or 'quit' to exit debugger")
            except EOFError:
                break
    
    def _show_context(self, frame, current_line: int, context_lines: int = 3):
        """Показва контекст около текущия ред"""
        if hasattr(frame, 'code') and hasattr(frame.code, 'source_lines'):
            lines = frame.code.source_lines
            start = max(0, current_line - context_lines - 1)
            end = min(len(lines), current_line + context_lines)
            
            print("\nSource context:")
            for i in range(start, end):
                marker = ">>>" if i + 1 == current_line else "   "
                line_num = f"{i+1:3d}"
                print(f"{marker} {line_num}: {lines[i]}")
        else:
            print("No source context available")
    
    def _print_variable(self, frame, var_name: str):
        """Принтира стойността на променлива"""
        if hasattr(frame, 'locals') and var_name in frame.locals:
            value = frame.locals[var_name]
            print(f"{var_name} = {repr(value)} ({type(value).__name__})")
        elif hasattr(frame, 'globals') and var_name in frame.globals:
            value = frame.globals[var_name]
            print(f"{var_name} = {repr(value)} ({type(value).__name__}) [global]")
        else:
            print(f"Variable '{var_name}' not found")
    
    def _show_help(self):
        """Показва помощ за командите"""
        help_text = """
Debug Commands:
  c, continue       Continue execution
  s, step          Step into next line
  n, next          Step over (next line in current function)
  l, list          Show source context
  p <var>          Print variable value
  b <file> <line>  Add breakpoint
  b <file> <line> <condition>  Add conditional breakpoint
  info breakpoints List all breakpoints
  watch <expr>     Add watch expression
  watches          Show all watches
  help             Show this help
  q, quit          Exit program
        """
        print(help_text)

class PerformanceProfiler:
    """Профилер за производителност"""
    
    def __init__(self):
        self.function_stats: Dict[str, Dict[str, Any]] = {}
        self.call_stack: List[Dict[str, Any]] = []
        self.total_time = 0.0
        self.enabled = False
    
    def enable(self):
        """Включва профилирането"""
        self.enabled = True
        self.function_stats.clear()
        self.call_stack.clear()
        self.total_time = 0.0
    
    def disable(self):
        """Изключва профилирането"""
        self.enabled = False
    
    def function_enter(self, function_name: str):
        """Записва влизане в функция"""
        if not self.enabled:
            return
            
        call_info = {
            'name': function_name,
            'start_time': time.time(),
            'children_time': 0.0
        }
        self.call_stack.append(call_info)
        
        # Инициализира статистики за функцията
        if function_name not in self.function_stats:
            self.function_stats[function_name] = {
                'call_count': 0,
                'total_time': 0.0,
                'self_time': 0.0,
                'avg_time': 0.0,
                'max_time': 0.0,
                'min_time': float('inf')
            }
    
    def function_exit(self, function_name: str):
        """Записва излизане от функция"""
        if not self.enabled or not self.call_stack:
            return
        
        call_info = self.call_stack.pop()
        end_time = time.time()
        elapsed = end_time - call_info['start_time']
        
        stats = self.function_stats[function_name]
        stats['call_count'] += 1
        stats['total_time'] += elapsed
        stats['self_time'] += elapsed - call_info['children_time']
        stats['avg_time'] = stats['total_time'] / stats['call_count']
        stats['max_time'] = max(stats['max_time'], elapsed)
        stats['min_time'] = min(stats['min_time'], elapsed)
        
        # Добави време към parent функцията
        if self.call_stack:
            self.call_stack[-1]['children_time'] += elapsed
    
    def get_report(self) -> str:
        """Генерира профилиращ доклад"""
        if not self.function_stats:
            return "No profiling data available"
        
        lines = [
            "=== Performance Profile Report ===",
            f"Total execution time: {self.total_time:.3f}s",
            "",
            f"{'Function':<30} {'Calls':<8} {'Total':<10} {'Self':<10} {'Avg':<10} {'Max':<10}",
            "-" * 88
        ]
        
        # Сортирай по total time
        sorted_stats = sorted(self.function_stats.items(), 
                            key=lambda x: x[1]['total_time'], reverse=True)
        
        for func_name, stats in sorted_stats:
            lines.append(
                f"{func_name[:29]:<30} {stats['call_count']:<8} "
                f"{stats['total_time']:<10.3f} {stats['self_time']:<10.3f} "
                f"{stats['avg_time']:<10.3f} {stats['max_time']:<10.3f}"
            )
        
        return "\n".join(lines)

class MemoryProfiler:
    """Профилер за памет"""
    
    def __init__(self):
        self.memory_snapshots: List[Dict[str, Any]] = []
        self.enabled = False
    
    def enable(self):
        """Включва memory profiling"""
        self.enabled = True
        self.memory_snapshots.clear()
    
    def disable(self):
        """Изключва memory profiling"""
        self.enabled = False
    
    def take_snapshot(self, label: str = ""):
        """Прави snapshot на текущата памет"""
        if not self.enabled:
            return
        
        import gc
        import sys
        
        # Направи garbage collection
        gc.collect()
        
        # Събери статистики
        snapshot = {
            'label': label,
            'timestamp': time.time(),
            'objects_count': len(gc.get_objects()),
            'memory_usage': sys.getsizeof(gc.get_objects()),
            'gc_counts': gc.get_count(),
        }
        
        self.memory_snapshots.append(snapshot)
    
    def get_report(self) -> str:
        """Генерира memory доклад"""
        if not self.memory_snapshots:
            return "No memory profiling data available"
        
        lines = [
            "=== Memory Profile Report ===",
            f"{'Label':<20} {'Objects':<10} {'Memory (MB)':<12} {'GC (0,1,2)':<12}",
            "-" * 60
        ]
        
        for snapshot in self.memory_snapshots:
            memory_mb = snapshot['memory_usage'] / (1024 * 1024)
            gc_str = f"{snapshot['gc_counts'][0]},{snapshot['gc_counts'][1]},{snapshot['gc_counts'][2]}"
            
            lines.append(
                f"{snapshot['label'][:19]:<20} {snapshot['objects_count']:<10} "
                f"{memory_mb:<12.2f} {gc_str:<12}"
            )
        
        return "\n".join(lines)

# Глобални инстанции
debugger = Debugger()
performance_profiler = PerformanceProfiler()
memory_profiler = MemoryProfiler()