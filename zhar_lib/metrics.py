"""
Система за метрики и мониторинг според Definition of Done

Имплементира:
- Стабилност: crash-free rate, error budget
- Ефективност: P95 latency, CPU/RAM бюджет, queue lag
- Качество на кода: статичен анализ, покритие
- Контракти: schema compatibility
"""

import psutil
import threading
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque
from pathlib import Path
import json
import subprocess


@dataclass
class PerformanceMetrics:
    """Метрики за производителност"""

    p50_latency: float = 0.0
    p95_latency: float = 0.0
    p99_latency: float = 0.0
    cpu_usage: float = 0.0
    ram_usage: float = 0.0
    queue_lag: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class StabilityMetrics:
    """Метрики за стабилност"""

    crash_count: int = 0
    error_count: int = 0
    total_requests: int = 0
    crash_free_rate: float = 100.0
    error_budget_remaining: float = 100.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class CodeQualityMetrics:
    """Метрики за качество на кода"""

    static_analysis_errors: int = 0
    static_analysis_warnings: int = 0
    critical_issues: int = 0
    high_issues: int = 0
    coverage_percentage: float = 0.0
    unit_coverage: float = 0.0
    critical_paths_coverage: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class MetricsCollector:
    """Събирач на метрики"""

    def __init__(self):
        self.latency_history: deque = deque(maxlen=10000)
        self.error_history: deque = deque(maxlen=10000)
        self.crash_history: deque = deque(maxlen=1000)
        self.performance_history: List[PerformanceMetrics] = []
        self.stability_history: List[StabilityMetrics] = []
        self.code_quality_history: List[CodeQualityMetrics] = []
        self.lock = threading.Lock()
        self.start_time = datetime.now()

    def record_latency(self, latency_ms: float):
        """Записва latency"""
        with self.lock:
            self.latency_history.append(latency_ms)

    def record_error(self, error_type: str, component: str = "unknown"):
        """Записва грешка"""
        with self.lock:
            self.error_history.append({
                "type": error_type,
                "component": component,
                "timestamp": datetime.now(),
            })

    def record_crash(self, component: str = "unknown", error: Optional[str] = None):
        """Записва crash"""
        with self.lock:
            self.crash_history.append({
                "component": component,
                "error": error,
                "timestamp": datetime.now(),
            })

    def calculate_performance_metrics(self) -> PerformanceMetrics:
        """Изчислява метрики за производителност"""
        with self.lock:
            if not self.latency_history:
                return PerformanceMetrics()

            sorted_latencies = sorted(self.latency_history)
            n = len(sorted_latencies)

            p50_idx = int(n * 0.50)
            p95_idx = int(n * 0.95)
            p99_idx = int(n * 0.99)

            # CPU и RAM използване
            process = psutil.Process()
            cpu_usage = process.cpu_percent(interval=0.1)
            ram_usage = process.memory_info().rss / 1024 / 1024  # MB

            return PerformanceMetrics(
                p50_latency=sorted_latencies[p50_idx] if p50_idx < n else 0.0,
                p95_latency=sorted_latencies[p95_idx] if p95_idx < n else 0.0,
                p99_latency=sorted_latencies[p99_idx] if p99_idx < n else 0.0,
                cpu_usage=cpu_usage,
                ram_usage=ram_usage,
                queue_lag=0.0,  # TODO: имплементирай queue lag
            )

    def calculate_stability_metrics(self, error_budget_percent: float = 0.1) -> StabilityMetrics:
        """Изчислява метрики за стабилност"""
        with self.lock:
            total_requests = len(self.latency_history)
            error_count = len(self.error_history)
            crash_count = len(self.crash_history)

            if total_requests == 0:
                crash_free_rate = 100.0
            else:
                crash_free_rate = ((total_requests - crash_count) / total_requests) * 100.0

            # Error budget: оставащият процент от грешки
            error_budget_remaining = max(0.0, error_budget_percent * 100 - (error_count / max(total_requests, 1)) * 100)

            return StabilityMetrics(
                crash_count=crash_count,
                error_count=error_count,
                total_requests=total_requests,
                crash_free_rate=crash_free_rate,
                error_budget_remaining=error_budget_remaining,
            )

    def check_performance_sla(self, p95_threshold_ms: float = 100.0, cpu_budget_mb: float = 512.0, ram_budget_mb: float = 1024.0) -> Dict[str, bool]:
        """Проверява дали SLA за производителност е изпълнено"""
        metrics = self.calculate_performance_metrics()
        return {
            "p95_latency_ok": metrics.p95_latency <= p95_threshold_ms,
            "cpu_budget_ok": metrics.cpu_usage <= cpu_budget_mb,
            "ram_budget_ok": metrics.ram_usage <= ram_budget_mb,
            "all_ok": (
                metrics.p95_latency <= p95_threshold_ms
                and metrics.cpu_usage <= cpu_budget_mb
                and metrics.ram_usage <= ram_budget_mb
            ),
        }

    def check_stability_sla(self, crash_free_threshold: float = 99.9, error_budget_percent: float = 0.1) -> Dict[str, bool]:
        """Проверява дали SLA за стабилност е изпълнено"""
        metrics = self.calculate_stability_metrics(error_budget_percent)
        return {
            "crash_free_ok": metrics.crash_free_rate >= crash_free_threshold,
            "error_budget_ok": metrics.error_budget_remaining > 0,
            "all_ok": metrics.crash_free_rate >= crash_free_threshold and metrics.error_budget_remaining > 0,
        }

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Връща обобщение на всички метрики"""
        perf = self.calculate_performance_metrics()
        stability = self.calculate_stability_metrics()

        return {
            "performance": {
                "p50_latency_ms": perf.p50_latency,
                "p95_latency_ms": perf.p95_latency,
                "p99_latency_ms": perf.p99_latency,
                "cpu_usage_percent": perf.cpu_usage,
                "ram_usage_mb": perf.ram_usage,
                "queue_lag_ms": perf.queue_lag,
            },
            "stability": {
                "crash_count": stability.crash_count,
                "error_count": stability.error_count,
                "total_requests": stability.total_requests,
                "crash_free_rate": stability.crash_free_rate,
                "error_budget_remaining": stability.error_budget_remaining,
            },
            "sla_checks": {
                "performance": self.check_performance_sla(),
                "stability": self.check_stability_sla(),
            },
        }


class CodeQualityChecker:
    """Проверява качеството на кода"""

    def __init__(self):
        self.base_path = Path(__file__).parent.parent

    def run_static_analysis(self) -> CodeQualityMetrics:
        """Изпълнява статичен анализ"""
        errors = 0
        warnings = 0
        critical = 0
        high = 0

        # Проверка с ruff (ако е наличен)
        try:
            result = subprocess.run(
                ["ruff", "check", "--output-format=json", str(self.base_path)],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,  # Не хвърляме exception при ненулев return code
            )
            if result.returncode == 0:
                # Парсиране на JSON резултати
                try:
                    data = json.loads(result.stdout)
                    for issue in data:
                        severity = issue.get("code", {}).get("severity", "unknown")
                        if severity == "E" or "critical" in severity.lower():
                            critical += 1
                        elif severity == "W" or "high" in severity.lower():
                            high += 1
                        elif "error" in severity.lower():
                            errors += 1
                        else:
                            warnings += 1
                except json.JSONDecodeError:
                    pass
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # Проверка с mypy (ако е наличен)
        try:
            result = subprocess.run(
                ["mypy", str(self.base_path / "core"), "--show-error-codes"],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,  # Не хвърляме exception при ненулев return code
            )
            if result.returncode != 0:
                # Брои грешки от mypy output
                error_lines = [line for line in result.stdout.split("\n") if "error:" in line]
                errors += len(error_lines)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        return CodeQualityMetrics(
            static_analysis_errors=errors,
            static_analysis_warnings=warnings,
            critical_issues=critical,
            high_issues=high,
        )

    def check_coverage(self, target_unit: float = 70.0, target_critical: float = 90.0) -> Dict[str, Any]:
        """Проверява покритието на тестовете"""
        try:
            result = subprocess.run(
                ["pytest", "--cov=core", "--cov-report=json", "--cov-report=term"],
                capture_output=True,
                text=True,
                timeout=120,
                cwd=str(self.base_path),
                check=False,  # Не хвърляме exception при ненулев return code
            )

            if result.returncode == 0:
                # Парсиране на coverage резултати
                try:
                    coverage_file = self.base_path / "coverage.json"
                    if coverage_file.exists():
                        with open(coverage_file, encoding="utf-8") as f:
                            data = json.load(f)
                            total_coverage = data.get("totals", {}).get("percent_covered", 0.0)

                            # TODO: Изчисляване на unit и critical paths coverage
                            unit_coverage = total_coverage  # Placeholder
                            critical_coverage = total_coverage  # Placeholder

                            return {
                                "total_coverage": total_coverage,
                                "unit_coverage": unit_coverage,
                                "critical_paths_coverage": critical_coverage,
                                "unit_ok": unit_coverage >= target_unit,
                                "critical_ok": critical_coverage >= target_critical,
                                "all_ok": unit_coverage >= target_unit and critical_coverage >= target_critical,
                            }
                except (json.JSONDecodeError, FileNotFoundError):
                    pass
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        return {
            "total_coverage": 0.0,
            "unit_coverage": 0.0,
            "critical_paths_coverage": 0.0,
            "unit_ok": False,
            "critical_ok": False,
            "all_ok": False,
        }

    def check_code_quality_sla(self) -> Dict[str, bool]:
        """Проверява дали SLA за качество на кода е изпълнено"""
        metrics = self.run_static_analysis()
        coverage = self.check_coverage()

        return {
            "no_critical_issues": metrics.critical_issues == 0,
            "no_high_issues": metrics.high_issues == 0,
            "coverage_ok": coverage.get("all_ok", False),
            "all_ok": (
                metrics.critical_issues == 0
                and metrics.high_issues == 0
                and coverage.get("all_ok", False)
            ),
        }


# Глобален metrics collector
_global_collector: Optional[MetricsCollector] = None


def get_metrics_collector() -> MetricsCollector:
    """Връща глобален metrics collector"""
    global _global_collector
    if _global_collector is None:
        _global_collector = MetricsCollector()
    return _global_collector

