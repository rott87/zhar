"""
ЖАР Библиотека - Интегрирана система за примери, грешки, анализ и автоматизация

Този модул предоставя:
- Примери: Колекция от примерни програми и демонстрации
- Грешки: Система за обработка и анализ на грешки
- Анализ: Инструменти за анализ на код и производителност
- Автоматизация: Скриптове за бърза работа с ЖАР
- Мониторинг: Автоматично следене на код и бърз анализ
"""

from .examples import ExamplesLibrary
from .errors import ErrorAnalyzer
from .analysis import CodeAnalyzer
from .automation import AutomationTools
from .error_reporter import ErrorReporter, get_error_reporter, report_error
from .example_extractor import ExampleExtractor
from .integration import LibraryIntegration, get_integration, auto_report_errors
from .metrics import MetricsCollector, CodeQualityChecker, get_metrics_collector
from .dod_checker import DoDChecker, check_dod
from .feature_flags import (
    FeatureFlagManager,
    FeatureFlag,
    FeatureFlagStatus,
    get_feature_flag_manager,
    is_feature_enabled,
    record_canary_metric,
)
from .canary import CanaryDeployment, CanaryConfig, canary_deployment, canary_wrapper
from .code_monitor import (
    CodeMonitor,
    FastCodeAnalyzer,
    CodeIssue,
    FileSnapshot,
    get_code_monitor,
    start_monitoring,
    stop_monitoring,
)

__all__ = [
    "ExamplesLibrary",
    "ErrorAnalyzer",
    "CodeAnalyzer",
    "AutomationTools",
    "ErrorReporter",
    "ExampleExtractor",
    "LibraryIntegration",
    "MetricsCollector",
    "CodeQualityChecker",
    "DoDChecker",
    "FeatureFlagManager",
    "FeatureFlag",
    "FeatureFlagStatus",
    "CanaryDeployment",
    "CanaryConfig",
    "CodeMonitor",
    "FastCodeAnalyzer",
    "CodeIssue",
    "FileSnapshot",
    "get_error_reporter",
    "get_integration",
    "get_metrics_collector",
    "get_feature_flag_manager",
    "get_code_monitor",
    "report_error",
    "check_dod",
    "is_feature_enabled",
    "record_canary_metric",
    "canary_deployment",
    "canary_wrapper",
    "auto_report_errors",
    "start_monitoring",
    "stop_monitoring",
]

__version__ = "1.0.0"

# Автоматично инициализиране на error reporter и интеграция
try:
    _reporter = get_error_reporter()
    _integration = get_integration()
    # Автоматично стартиране на мониторинг (опционално)
    # _monitor = get_code_monitor()
    # _monitor.start_monitoring(interval=5.0)  # Проверка на всеки 5 секунди
except (ImportError, AttributeError, TypeError):
    pass  # Не искаме да блокираме импорта

