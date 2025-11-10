"""
Canary Deployment система

Имплементира:
- Canary deployment с процент трафик
- Метрики и мониторинг
- Auto-rollback при регресия
"""

import time
from typing import Dict, Any, Callable
from dataclasses import dataclass
from datetime import datetime
from functools import wraps

from .feature_flags import (
    get_feature_flag_manager,
    is_feature_enabled,
    record_canary_metric,
)


@dataclass
class CanaryConfig:
    """Конфигурация за canary deployment"""

    flag_name: str
    canary_percentage: float = 0.05  # 5% по подразбиране
    rollback_threshold: float = 0.1  # 10% error rate
    min_requests: int = 100  # Минимален брой заявки преди оценка
    check_interval: float = 60.0  # Проверка на всеки 60 секунди


class CanaryDeployment:
    """Canary deployment система"""

    def __init__(self, config: CanaryConfig):
        self.config = config
        self.manager = get_feature_flag_manager()
        self.start_time = datetime.now()

    def start(self):
        """Започва canary deployment"""
        self.manager.enable_canary(
            self.config.flag_name, self.config.canary_percentage
        )

    def stop(self):
        """Спира canary deployment"""
        self.manager.disable_flag(self.config.flag_name)

    def should_rollback(self) -> bool:
        """Проверява дали трябва да се направи rollback"""
        metrics = self.manager.get_canary_metrics(self.config.flag_name)
        if not metrics:
            return False

        # Проверка за минимален брой заявки
        if metrics.total_requests < self.config.min_requests:
            return False

        # Проверка за error rate threshold
        return metrics.error_rate > self.config.rollback_threshold

    def get_status(self) -> Dict[str, Any]:
        """Връща статус на canary deployment"""
        flag = self.manager.get_flag(self.config.flag_name)
        metrics = self.manager.get_canary_metrics(self.config.flag_name)

        return {
            "flag_name": self.config.flag_name,
            "status": flag.status.value if flag else "unknown",
            "canary_percentage": flag.canary_percentage if flag else 0.0,
            "metrics": {
                "total_requests": metrics.total_requests if metrics else 0,
                "error_count": metrics.error_count if metrics else 0,
                "success_count": metrics.success_count if metrics else 0,
                "error_rate": metrics.error_rate if metrics else 0.0,
                "latency_p95": metrics.latency_p95 if metrics else 0.0,
            },
            "should_rollback": self.should_rollback(),
            "uptime_seconds": (datetime.now() - self.start_time).total_seconds(),
        }


def canary_deployment(flag_name: str, canary_percentage: float = 0.05):
    """Декоратор за canary deployment"""
    manager = get_feature_flag_manager()
    # Ако feature flag не съществува, създаваме го с предоставения canary_percentage
    if not manager.get_flag(flag_name):
        manager.register_flag(flag_name, f"Canary deployment for {flag_name}", canary_percentage=canary_percentage)

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Проверка дали feature flag е активиран
            if not is_feature_enabled(flag_name):
                # Fallback към старата версия или raise exception
                raise NotImplementedError(f"Feature {flag_name} is not enabled")

            # Изпълнение на функцията
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                latency_ms = (time.time() - start_time) * 1000
                record_canary_metric(flag_name, success=True, latency_ms=latency_ms)
                return result
            except Exception:
                latency_ms = (time.time() - start_time) * 1000
                record_canary_metric(flag_name, success=False, latency_ms=latency_ms)
                raise

        return wrapper

    return decorator


def canary_wrapper(flag_name: str, new_func: Callable, old_func: Callable, canary_percentage: float = 0.05):
    """Wrapper за canary deployment с fallback към стара версия"""
    manager = get_feature_flag_manager()
    # Ако feature flag не съществува, създаваме го с предоставения canary_percentage
    if not manager.get_flag(flag_name):
        manager.register_flag(flag_name, f"Canary wrapper for {flag_name}", canary_percentage=canary_percentage)

    def wrapper(*args, **kwargs):
        if is_feature_enabled(flag_name):
            # Използване на новата версия (canary)
            start_time = time.time()
            try:
                result = new_func(*args, **kwargs)
                latency_ms = (time.time() - start_time) * 1000
                record_canary_metric(flag_name, success=True, latency_ms=latency_ms)
                return result
            except (TypeError, ValueError, RuntimeError, AttributeError):
                latency_ms = (time.time() - start_time) * 1000
                record_canary_metric(flag_name, success=False, latency_ms=latency_ms)
                # Fallback към старата версия при грешка
                return old_func(*args, **kwargs)
        else:
            # Използване на старата версия
            return old_func(*args, **kwargs)

    return wrapper

