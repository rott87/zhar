"""
Система за анализ на грешки в ЖАР

Предоставя инструменти за анализ, категоризиране и обработка на грешки.
"""

import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

try:
    from core.exceptions import (
        ZharException,
        ZharSyntaxError,
        ZharTypeError,
        ZharRuntimeError,
        ZharNameError,
        ZharIndexError,
        ZharKeyError,
    )
except ImportError:
    # Fallback ако exceptions модулът не е наличен
    class ZharException(Exception):
        pass


@dataclass
class ErrorReport:
    """Отчет за грешка"""

    error_type: str
    message: str
    location: Optional[Dict[str, Any]] = None
    stack_trace: List[Dict[str, Any]] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    suggestions: List[str] = field(default_factory=list)


class ErrorAnalyzer:
    """Анализатор на грешки"""

    def __init__(self):
        self.error_history: List[ErrorReport] = []
        self.error_patterns: Dict[str, List[str]] = {
            "syntax": [
                r"Очаквах",
                r"Синтактична грешка",
                r"Непознат символ",
                r"Незавършен",
            ],
            "type": [
                r"Очакван тип",
                r"Несъвместим тип",
                r"TypeError",
            ],
            "runtime": [
                r"RuntimeError",
                r"Неочаквана грешка",
                r"Грешка при изпълнение",
            ],
            "name": [
                r"Неопределена променлива",
                r"NameError",
                r"не е дефиниран",
            ],
            "index": [
                r"Индекс.*извън границите",
                r"IndexError",
                r"out of range",
            ],
            "key": [
                r"Ключ.*не е намерен",
                r"KeyError",
                r"не съществува",
            ],
        }

    def analyze_error(self, error: Exception) -> ErrorReport:
        """Анализира грешка и създава отчет"""
        error_msg = str(error)
        error_type = type(error).__name__

        # Определяне на категорията
        category = self._categorize_error(error_msg)

        # Извличане на информация
        location = None
        stack_trace = []
        context = {}

        if isinstance(error, ZharException):
            location = {
                "file": getattr(error, "location", {}).get("file"),
                "line": getattr(error, "location", {}).get("line"),
                "column": getattr(error, "location", {}).get("column"),
            }
            if hasattr(error, "stack_trace"):
                stack_trace = error.stack_trace
            if hasattr(error, "context"):
                context = error.context

        # Генериране на предложения
        suggestions = self._generate_suggestions(error_msg, category)

        report = ErrorReport(
            error_type=error_type,
            message=error_msg,
            location=location,
            stack_trace=stack_trace,
            context=context,
            suggestions=suggestions,
        )

        self.error_history.append(report)
        return report

    def _categorize_error(self, error_msg: str) -> str:
        """Категоризира грешка по съобщението"""
        error_lower = error_msg.lower()
        for category, patterns in self.error_patterns.items():
            for pattern in patterns:
                if re.search(pattern, error_lower, re.IGNORECASE):
                    return category
        return "unknown"

    def _generate_suggestions(self, error_msg: str, category: str) -> List[str]:
        """Генерира предложения за решаване на грешката"""
        suggestions = []

        if category == "syntax":
            if "Очаквах" in error_msg:
                suggestions.append("Проверете синтаксиса на кода около посочената позиция")
                suggestions.append("Уверете се, че всички скоби и кавички са затворени")
            if "Незавършен" in error_msg:
                suggestions.append("Проверете дали липсва 'край' или друга затваряща конструкция")

        elif category == "type":
            suggestions.append("Проверете типовете на променливите")
            suggestions.append("Уверете се, че операциите са приложими за дадените типове")

        elif category == "name":
            if "не е дефиниран" in error_msg or "Неопределена" in error_msg:
                suggestions.append("Проверете правописа на името на променливата")
                suggestions.append("Уверете се, че променливата е дефинирана преди използването")

        elif category == "index":
            suggestions.append("Проверете дали индексът е в границите на списъка/низа")
            suggestions.append("Използвайте len() за проверка на дължината")

        elif category == "key":
            suggestions.append("Проверете дали ключът съществува в речника")
            suggestions.append("Използвайте 'in' оператор за проверка преди достъп")

        return suggestions

    def get_error_statistics(self) -> Dict[str, Any]:
        """Връща статистика за грешките"""
        if not self.error_history:
            return {"total": 0, "by_category": {}, "by_type": {}}

        by_category = {}
        by_type = {}

        for report in self.error_history:
            category = self._categorize_error(report.message)
            by_category[category] = by_category.get(category, 0) + 1
            by_type[report.error_type] = by_type.get(report.error_type, 0) + 1

        return {
            "total": len(self.error_history),
            "by_category": by_category,
            "by_type": by_type,
            "recent": [
                {
                    "type": r.error_type,
                    "message": r.message[:100],
                    "timestamp": r.timestamp.isoformat(),
                }
                for r in self.error_history[-10:]
            ],
        }

    def find_similar_errors(self, error_msg: str, limit: int = 5) -> List[ErrorReport]:
        """Намира подобни грешки от историята"""
        similar = []
        error_words = set(error_msg.lower().split())

        for report in self.error_history:
            report_words = set(report.message.lower().split())
            common_words = error_words & report_words
            if len(common_words) >= 2:  # Поне 2 общи думи
                similar.append(report)
                if len(similar) >= limit:
                    break

        return similar

    def clear_history(self):
        """Изчиства историята на грешките"""
        self.error_history.clear()

