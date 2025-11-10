"""
ЖАР Библиотека - Интегрирана система за примери, грешки, анализ и автоматизация

Този модул предоставя:
- Примери: Колекция от примерни програми и демонстрации
- Грешки: Система за обработка и анализ на грешки
- Анализ: Инструменти за анализ на код и производителност
- Автоматизация: Скриптове за бърза работа с ЖАР
"""

from .examples import ExamplesLibrary
from .errors import ErrorAnalyzer
from .analysis import CodeAnalyzer
from .automation import AutomationTools
from .error_reporter import ErrorReporter, get_error_reporter, report_error
from .example_extractor import ExampleExtractor
from .integration import LibraryIntegration, get_integration, auto_report_errors

__all__ = [
    "ExamplesLibrary",
    "ErrorAnalyzer",
    "CodeAnalyzer",
    "AutomationTools",
    "ErrorReporter",
    "ExampleExtractor",
    "LibraryIntegration",
    "get_error_reporter",
    "get_integration",
    "report_error",
    "auto_report_errors",
]

__version__ = "1.0.0"

# Автоматично инициализиране на error reporter и интеграция
try:
    _reporter = get_error_reporter()
    _integration = get_integration()
except Exception:
    pass  # Не искаме да блокираме импорта

