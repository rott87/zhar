"""
Feature Flags система за рискови оптимизации

Имплементира:
- Feature flags за рискови промени
- Canary deployment (5-10% трафик)
- Auto-rollback при регресия
"""

import json
import threading
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum
import random


class FeatureFlagStatus(Enum):
    """Статус на feature flag"""

    DISABLED = "disabled"
    ENABLED = "enabled"
    CANARY = "canary"
    ROLLING_BACK = "rolling_back"


@dataclass
class FeatureFlag:
    """Feature flag дефиниция"""

    name: str
    description: str
    status: FeatureFlagStatus = FeatureFlagStatus.DISABLED
    canary_percentage: float = 0.0  # 0.0 - 1.0 (0% - 100%)
    enabled_for: List[str] = field(default_factory=list)  # Списък с потребители/компоненти
    disabled_for: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    rollback_threshold: float = 0.1  # 10% error rate за rollback
    metrics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CanaryMetrics:
    """Метрики за canary deployment"""

    total_requests: int = 0
    error_count: int = 0
    success_count: int = 0
    latency_p95: float = 0.0
    error_rate: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class FeatureFlagManager:
    """Управление на feature flags"""

    def __init__(self, config_path: Optional[Path] = None):
        self.flags: Dict[str, FeatureFlag] = {}
        self.config_path = config_path or Path("data/feature_flags.json")
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.canary_metrics: Dict[str, CanaryMetrics] = {}
        self.rollback_callbacks: Dict[str, List[Callable]] = {}

        # Зареждане на конфигурация
        self._load_config()

    def _load_config(self):
        """Зарежда конфигурация от файл"""
        if self.config_path.exists():
            try:
                with open(self.config_path, encoding="utf-8") as f:
                    data = json.load(f)
                    for flag_data in data.get("flags", []):
                        flag = FeatureFlag(**flag_data)
                        flag.status = FeatureFlagStatus(flag.status)
                        flag.created_at = datetime.fromisoformat(flag.created_at)
                        flag.updated_at = datetime.fromisoformat(flag.updated_at)
                        self.flags[flag.name] = flag
            except (OSError, IOError, json.JSONDecodeError, KeyError, ValueError):
                pass  # Ако има проблем, започваме с празна конфигурация

    def _save_config(self):
        """Запазва конфигурация във файл"""
        try:
            data = {
                "flags": [
                    {
                        **asdict(flag),
                        "status": flag.status.value,
                        "created_at": flag.created_at.isoformat(),
                        "updated_at": flag.updated_at.isoformat(),
                    }
                    for flag in self.flags.values()
                ]
            }
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except (OSError, IOError, TypeError):
            pass  # Не искаме да блокираме при запазване

    def register_flag(
        self,
        name: str,
        description: str,
        canary_percentage: float = 0.0,
        rollback_threshold: float = 0.1,
    ) -> FeatureFlag:
        """Регистрира нов feature flag"""
        with self.lock:
            flag = FeatureFlag(
                name=name,
                description=description,
                status=FeatureFlagStatus.DISABLED,
                canary_percentage=canary_percentage,
                rollback_threshold=rollback_threshold,
            )
            self.flags[name] = flag
            self.canary_metrics[name] = CanaryMetrics()
            self._save_config()
            return flag

    def is_enabled(self, flag_name: str, user_id: Optional[str] = None) -> bool:
        """Проверява дали feature flag е активиран"""
        with self.lock:
            flag = self.flags.get(flag_name)
            if not flag:
                return False

            # Проверка за disabled_for
            if user_id and user_id in flag.disabled_for:
                return False

            # Проверка за enabled_for
            if user_id and user_id in flag.enabled_for:
                return True

            # Проверка на статуса
            if flag.status == FeatureFlagStatus.DISABLED:
                return False
            elif flag.status == FeatureFlagStatus.ENABLED:
                return True
            elif flag.status == FeatureFlagStatus.CANARY:
                # Canary: случайно избиране базирано на процент
                return random.random() < flag.canary_percentage
            elif flag.status == FeatureFlagStatus.ROLLING_BACK:
                return False

            return False

    def enable_flag(self, flag_name: str):
        """Активира feature flag"""
        with self.lock:
            flag = self.flags.get(flag_name)
            if flag:
                flag.status = FeatureFlagStatus.ENABLED
                flag.updated_at = datetime.now()
                self._save_config()

    def enable_canary(self, flag_name: str, percentage: float = 0.05):
        """Активира canary deployment (5% по подразбиране)"""
        with self.lock:
            flag = self.flags.get(flag_name)
            if flag:
                flag.status = FeatureFlagStatus.CANARY
                flag.canary_percentage = min(max(percentage, 0.0), 1.0)  # Clamp между 0 и 1
                flag.updated_at = datetime.now()
                self.canary_metrics[flag_name] = CanaryMetrics()
                self._save_config()

    def disable_flag(self, flag_name: str):
        """Деактивира feature flag"""
        with self.lock:
            flag = self.flags.get(flag_name)
            if flag:
                flag.status = FeatureFlagStatus.DISABLED
                flag.updated_at = datetime.now()
                self._save_config()

    def record_canary_metric(
        self,
        flag_name: str,
        success: bool,
        latency_ms: Optional[float] = None,
    ):
        """Записва метрика за canary deployment"""
        with self.lock:
            if flag_name not in self.canary_metrics:
                self.canary_metrics[flag_name] = CanaryMetrics()

            metrics = self.canary_metrics[flag_name]
            metrics.total_requests += 1
            if success:
                metrics.success_count += 1
            else:
                metrics.error_count += 1

            # Записване на latency ако е предоставен
            if latency_ms is not None:
                if not hasattr(metrics, "latency_history"):
                    metrics.latency_history = []
                metrics.latency_history.append(latency_ms)

            # Изчисляване на error rate
            if metrics.total_requests > 0:
                metrics.error_rate = metrics.error_count / metrics.total_requests

            # Проверка за auto-rollback
            flag = self.flags.get(flag_name)
            if flag and flag.status == FeatureFlagStatus.CANARY:
                if metrics.error_rate > flag.rollback_threshold:
                    self._trigger_rollback(flag_name)

    def _trigger_rollback(self, flag_name: str):
        """Тригерира auto-rollback"""
        with self.lock:
            flag = self.flags.get(flag_name)
            if flag and flag.status == FeatureFlagStatus.CANARY:
                flag.status = FeatureFlagStatus.ROLLING_BACK
                flag.updated_at = datetime.now()
                self._save_config()

                # Извикване на rollback callbacks
                if flag_name in self.rollback_callbacks:
                    for callback in self.rollback_callbacks[flag_name]:
                        try:
                            callback(flag_name)
                        except (TypeError, AttributeError, RuntimeError):
                            pass  # Не искаме да блокираме при callback грешки

                # Деактивиране на flag
                self.disable_flag(flag_name)

    def register_rollback_callback(self, flag_name: str, callback: Callable):
        """Регистрира callback за rollback"""
        if flag_name not in self.rollback_callbacks:
            self.rollback_callbacks[flag_name] = []
        self.rollback_callbacks[flag_name].append(callback)

    def get_canary_metrics(self, flag_name: str) -> Optional[CanaryMetrics]:
        """Връща метрики за canary deployment"""
        return self.canary_metrics.get(flag_name)

    def get_flag(self, flag_name: str) -> Optional[FeatureFlag]:
        """Връща feature flag"""
        return self.flags.get(flag_name)

    def list_flags(self) -> List[FeatureFlag]:
        """Връща списък с всички feature flags"""
        return list(self.flags.values())


# Глобален feature flag manager
_global_manager: Optional[FeatureFlagManager] = None


def get_feature_flag_manager() -> FeatureFlagManager:
    """Връща глобален feature flag manager"""
    global _global_manager
    if _global_manager is None:
        _global_manager = FeatureFlagManager()
    return _global_manager


def is_feature_enabled(flag_name: str, user_id: Optional[str] = None) -> bool:
    """Удобна функция за проверка на feature flag"""
    return get_feature_flag_manager().is_enabled(flag_name, user_id)


def record_canary_metric(flag_name: str, success: bool, latency_ms: Optional[float] = None):
    """Удобна функция за записване на canary метрика"""
    get_feature_flag_manager().record_canary_metric(flag_name, success, latency_ms)

