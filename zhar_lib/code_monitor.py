"""
Автоматично следене на код и бърз анализ на ситуацията

Този модул предоставя:
- Автоматично следене на промени в кода
- Бърз анализ за потенциални проблеми
- Предупреждения за евентуални грешки
- Кеширане за по-бърз достъп
- Real-time мониторинг
"""

import os
import time
import hashlib
from typing import Dict, List, Optional, Set, Callable, Any
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import threading
from functools import lru_cache

from .analysis import CodeAnalyzer
from .error_reporter import get_error_reporter, report_error
from .errors import ErrorAnalyzer


@dataclass
class CodeIssue:
    """Проблем в кода"""
    
    severity: str  # "error", "warning", "info"
    message: str
    location: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None
    suggestion: Optional[str] = None
    category: str = "general"


@dataclass
class FileSnapshot:
    """Снимка на файл"""
    
    path: str
    hash: str
    size: int
    modified_time: float
    issues: List[CodeIssue] = field(default_factory=list)
    last_analyzed: Optional[float] = None


class FastCodeAnalyzer:
    """Бърз анализатор на код с кеширане"""
    
    def __init__(self):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.cache_ttl = 60  # 60 секунди TTL
        self.analyzer = CodeAnalyzer()
        self.error_analyzer = ErrorAnalyzer()
        
    @lru_cache(maxsize=1000)
    def quick_parse_check(self, code: str) -> Dict[str, Any]:
        """Бърза проверка за синтактични проблеми"""
        issues = []
        
        # Бързи проверки без пълно парсване
        lines = code.split('\n')
        
        # Проверка за незатворени скоби
        open_parens = code.count('(') - code.count(')')
        open_braces = code.count('{') - code.count('}')
        open_brackets = code.count('[') - code.count(']')
        
        if open_parens != 0:
            issues.append(CodeIssue(
                severity="error",
                message=f"Несъответствие в скобите: {open_parens} незатворени '('",
                category="syntax"
            ))
        
        if open_braces != 0:
            issues.append(CodeIssue(
                severity="error",
                message=f"Несъответствие в фигурни скоби: {open_braces} незатворени '{{'",
                category="syntax"
            ))
        
        if open_brackets != 0:
            issues.append(CodeIssue(
                severity="error",
                message=f"Несъответствие в квадратни скоби: {open_brackets} незатворени '['",
                category="syntax"
            ))
        
        # Проверка за общи проблеми
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Празни редове в края на блок
            if stripped and stripped[-1] == ':' and i < len(lines):
                next_line = lines[i].strip() if i < len(lines) else ""
                if not next_line or not next_line.startswith(('нека', 'ако', 'за', 'докато', 'функция', 'клас')):
                    if not next_line.startswith('    ') and not next_line.startswith('\t'):
                        issues.append(CodeIssue(
                            severity="warning",
                            message="Възможен проблем с индентацията след ':'",
                            line=i + 1,
                            category="style"
                        ))
            
            # Проверка за двойни оператори
            if '==' in line and '===' in line:
                issues.append(CodeIssue(
                    severity="warning",
                    message="Използване на '===' вместо '=='",
                    line=i,
                    category="style"
                ))
        
        return {
            "issues": issues,
            "quick_check": True,
            "timestamp": time.time()
        }
    
    def analyze_with_cache(self, code: str, file_path: Optional[str] = None) -> Dict[str, Any]:
        """Анализ с кеширане"""
        cache_key = file_path or hashlib.md5(code.encode()).hexdigest()
        
        # Проверка на кеша
        if cache_key in self.cache:
            cached = self.cache[cache_key]
            if time.time() - cached.get("timestamp", 0) < self.cache_ttl:
                return cached
        
        # Бърза проверка първо
        quick_result = self.quick_parse_check(code)
        
        # Ако има критични проблеми, не правим пълен анализ
        critical_issues = [i for i in quick_result["issues"] if i.severity == "error"]
        if critical_issues:
            result = {
                "success": False,
                "issues": quick_result["issues"],
                "quick_check": True,
                "timestamp": time.time()
            }
            self.cache[cache_key] = result
            return result
        
        # Пълен анализ само ако няма критични проблеми
        try:
            full_analysis = self.analyzer.analyze_code(code, file_path)
            if full_analysis.get("success"):
                # Комбинираме резултатите
                result = {
                    **full_analysis,
                    "issues": quick_result["issues"],
                    "quick_check": False,
                    "timestamp": time.time()
                }
            else:
                result = {
                    "success": False,
                    "issues": quick_result["issues"] + [
                        CodeIssue(
                            severity="error",
                            message=full_analysis.get("error", "Неизвестна грешка"),
                            category="analysis"
                        )
                    ],
                    "timestamp": time.time()
                }
        except Exception as e:
            result = {
                "success": False,
                "issues": quick_result["issues"] + [
                    CodeIssue(
                        severity="error",
                        message=f"Грешка при анализ: {str(e)}",
                        category="analysis"
                    )
                ],
                "timestamp": time.time()
            }
        
        self.cache[cache_key] = result
        return result


class CodeMonitor:
    """Монитор за автоматично следене на код"""
    
    def __init__(self, watch_dirs: Optional[List[str]] = None):
        self.watch_dirs = watch_dirs or []
        self.snapshots: Dict[str, FileSnapshot] = {}
        self.fast_analyzer = FastCodeAnalyzer()
        self.error_reporter = get_error_reporter()
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.callbacks: List[Callable[[str, List[CodeIssue]], None]] = []
        self.issue_patterns: Dict[str, List[str]] = defaultdict(list)
        self._setup_patterns()
    
    def _setup_patterns(self):
        """Настройва шаблони за откриване на проблеми"""
        # Шаблони за често срещани проблеми
        self.issue_patterns["undefined_variable"] = [
            "нека {} =",  # Променлива без стойност
        ]
        self.issue_patterns["potential_error"] = [
            "печат(",  # Може да има проблеми с аргументи
            "вход(",   # Може да има проблеми с вход
        ]
    
    def add_callback(self, callback: Callable[[str, List[CodeIssue]], None]):
        """Добавя callback за открити проблеми"""
        self.callbacks.append(callback)
    
    def watch_file(self, file_path: str) -> FileSnapshot:
        """Започва следене на файл"""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Файлът не съществува: {file_path}")
        
        stat = path.stat()
        file_hash = self._calculate_hash(path)
        
        snapshot = FileSnapshot(
            path=str(path),
            hash=file_hash,
            size=stat.st_size,
            modified_time=stat.st_mtime
        )
        
        # Бърз анализ
        code = path.read_text(encoding="utf-8")
        analysis = self.fast_analyzer.analyze_with_cache(code, str(path))
        snapshot.issues = analysis.get("issues", [])
        snapshot.last_analyzed = time.time()
        
        self.snapshots[str(path)] = snapshot
        return snapshot
    
    def watch_directory(self, directory: str, pattern: str = "*.zhar"):
        """Започва следене на директория"""
        dir_path = Path(directory)
        if not dir_path.exists():
            raise FileNotFoundError(f"Директорията не съществува: {directory}")
        
        self.watch_dirs.append(directory)
        
        # Анализира всички съществуващи файлове
        for file_path in dir_path.rglob(pattern):
            if file_path.is_file():
                try:
                    self.watch_file(str(file_path))
                except Exception as e:
                    # Логираме грешката но не спираме
                    try:
                        report_error(e, {"file": str(file_path), "operation": "watch_file"})
                    except Exception:
                        pass
    
    def check_file(self, file_path: str) -> List[CodeIssue]:
        """Проверява файл за проблеми"""
        path = Path(file_path)
        if not path.exists():
            return []
        
        # Проверка дали файлът е променен
        stat = path.stat()
        snapshot = self.snapshots.get(str(path))
        
        if snapshot and snapshot.modified_time >= stat.st_mtime:
            # Файлът не е променен, връщаме кешираните проблеми
            return snapshot.issues
        
        # Файлът е променен или не е следен, правим анализ
        try:
            code = path.read_text(encoding="utf-8")
            analysis = self.fast_analyzer.analyze_with_cache(code, str(path))
            issues = analysis.get("issues", [])
            
            # Обновяваме snapshot
            file_hash = self._calculate_hash(path)
            self.snapshots[str(path)] = FileSnapshot(
                path=str(path),
                hash=file_hash,
                size=stat.st_size,
                modified_time=stat.st_mtime,
                issues=issues,
                last_analyzed=time.time()
            )
            
            # Извикваме callbacks
            if issues:
                for callback in self.callbacks:
                    try:
                        callback(str(path), issues)
                    except Exception:
                        pass
            
            return issues
        except Exception as e:
            # Логираме грешката
            try:
                report_error(e, {"file": str(path), "operation": "check_file"})
            except Exception:
                pass
            return []
    
    def start_monitoring(self, interval: float = 2.0):
        """Започва автоматично следене"""
        if self.monitoring:
            return
        
        self.monitoring = True
        
        def monitor_loop():
            while self.monitoring:
                try:
                    # Проверяваме всички следени файлове
                    for file_path in list(self.snapshots.keys()):
                        if Path(file_path).exists():
                            self.check_file(file_path)
                    
                    # Проверяваме директориите
                    for directory in self.watch_dirs:
                        dir_path = Path(directory)
                        if dir_path.exists():
                            for file_path in dir_path.rglob("*.zhar"):
                                if file_path.is_file():
                                    self.check_file(str(file_path))
                    
                    time.sleep(interval)
                except Exception as e:
                    try:
                        report_error(e, {"operation": "monitor_loop"})
                    except Exception:
                        pass
                    time.sleep(interval)
        
        self.monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Спира автоматичното следене"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
    
    def get_issues_summary(self) -> Dict[str, Any]:
        """Връща обобщение на всички проблеми"""
        all_issues = []
        for snapshot in self.snapshots.values():
            all_issues.extend(snapshot.issues)
        
        by_severity = defaultdict(list)
        by_category = defaultdict(list)
        
        for issue in all_issues:
            by_severity[issue.severity].append(issue)
            by_category[issue.category].append(issue)
        
        return {
            "total_issues": len(all_issues),
            "by_severity": {
                severity: len(issues) 
                for severity, issues in by_severity.items()
            },
            "by_category": {
                category: len(issues)
                for category, issues in by_category.items()
            },
            "files_with_issues": len([
                path for path, snapshot in self.snapshots.items()
                if snapshot.issues
            ]),
            "total_files": len(self.snapshots)
        }
    
    def _calculate_hash(self, path: Path) -> str:
        """Изчислява hash на файл"""
        try:
            content = path.read_bytes()
            return hashlib.md5(content).hexdigest()
        except Exception:
            return ""


# Глобален монитор
_global_monitor: Optional[CodeMonitor] = None


def get_code_monitor(watch_dirs: Optional[List[str]] = None) -> CodeMonitor:
    """Връща глобален code monitor"""
    global _global_monitor
    if _global_monitor is None:
        _global_monitor = CodeMonitor(watch_dirs)
    return _global_monitor


def start_monitoring(watch_dirs: Optional[List[str]] = None, interval: float = 2.0):
    """Започва автоматично следене"""
    monitor = get_code_monitor(watch_dirs)
    monitor.start_monitoring(interval)
    return monitor


def stop_monitoring():
    """Спира автоматичното следене"""
    global _global_monitor
    if _global_monitor:
        _global_monitor.stop_monitoring()





