"""
Автоматично докладване на грешки в ЖАР Библиотека

Интегрира се автоматично в core модулите за докладване на всички грешки.
"""

import sys
import traceback
from typing import Optional, Dict, Any
from pathlib import Path
import json
from datetime import datetime

from .errors import ErrorAnalyzer, ErrorReport


class ErrorReporter:
    """Автоматичен докладчик на грешки"""

    def __init__(self, auto_report: bool = True):
        self.analyzer = ErrorAnalyzer()
        self.auto_report = auto_report
        self.reports_dir = Path(__file__).parent.parent / "data" / "error_reports"
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self._setup_hooks()

    def _setup_hooks(self):
        """Настройва hooks за автоматично докладване"""
        if self.auto_report:
            # Hook за sys.excepthook
            self.original_excepthook = sys.excepthook
            sys.excepthook = self._exception_hook

    def _exception_hook(self, exc_type, exc_value, exc_traceback):
        """Hook за нехванати изключения"""
        # Пропускаме KeyboardInterrupt и SystemExit
        if exc_type in (KeyboardInterrupt, SystemExit):
            return self.original_excepthook(exc_type, exc_value, exc_traceback)

        # Анализира и докладва грешката
        try:
            self.report_error(exc_value)
        except Exception:
            pass  # Не искаме да блокираме оригиналния hook

        # Извиква оригиналния hook
        self.original_excepthook(exc_type, exc_value, exc_traceback)

    def report_error(self, error: Exception, context: Optional[Dict[str, Any]] = None) -> ErrorReport:
        """Докладва грешка в библиотеката"""
        # Анализира грешката
        report = self.analyzer.analyze_error(error)

        # Добавя контекст
        if context:
            report.context.update(context)

        # Добавя stack trace
        if not report.stack_trace:
            report.stack_trace = traceback.format_exception(
                type(error), error, error.__traceback__
            )

        # Запазва доклада
        self._save_report(report)

        return report

    def _save_report(self, report: ErrorReport):
        """Запазва доклад във файл"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"error_{timestamp}_{report.error_type}.json"
        filepath = self.reports_dir / filename

        report_data = {
            "error_type": report.error_type,
            "message": report.message,
            "location": report.location,
            "stack_trace": report.stack_trace,
            "context": report.context,
            "timestamp": report.timestamp.isoformat(),
            "suggestions": report.suggestions,
        }

        try:
            filepath.write_text(
                json.dumps(report_data, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception:
            pass  # Не искаме да блокираме при запазване

    def get_recent_errors(self, limit: int = 10) -> list[ErrorReport]:
        """Връща последните грешки"""
        return self.analyzer.error_history[-limit:]

    def get_error_statistics(self) -> Dict[str, Any]:
        """Връща статистика за грешките"""
        return self.analyzer.get_error_statistics()

    def get_error_summary(self) -> Dict[str, Any]:
        """Връща обобщение на грешките"""
        stats = self.analyzer.get_error_statistics()
        recent = self.get_recent_errors(5)

        return {
            "statistics": stats,
            "recent_errors": [
                {
                    "type": r.error_type,
                    "message": r.message[:100],
                    "timestamp": r.timestamp.isoformat(),
                }
                for r in recent
            ],
            "reports_directory": str(self.reports_dir),
        }


# Глобален error reporter
_global_reporter: Optional[ErrorReporter] = None


def get_error_reporter() -> ErrorReporter:
    """Връща глобален error reporter"""
    global _global_reporter
    if _global_reporter is None:
        _global_reporter = ErrorReporter()
    return _global_reporter


def report_error(error: Exception, context: Optional[Dict[str, Any]] = None) -> ErrorReport:
    """Удобна функция за докладване на грешка"""
    return get_error_reporter().report_error(error, context)

