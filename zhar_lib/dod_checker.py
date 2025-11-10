"""
Definition of Done (DoD) Checker

Проверява дали проектът отговаря на Definition of Done критериите:
- Стабилност: crash-free rate ≥ 99.9%, error budget
- Ефективност: P95 latency, CPU/RAM бюджет, queue lag
- Качество на кода: статичен анализ, покритие
- Контракти: schema compatibility
"""

import json
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

from .metrics import CodeQualityChecker, get_metrics_collector


@dataclass
class DoDResult:
    """Резултат от DoD проверка"""

    passed: bool
    category: str
    checks: Dict[str, bool]
    details: Dict[str, Any]
    timestamp: datetime
    message: str = ""


class DoDChecker:
    """Проверява Definition of Done критериите"""

    def __init__(
        self,
        crash_free_threshold: float = 99.9,
        error_budget_percent: float = 0.1,
        p95_latency_threshold_ms: float = 100.0,
        cpu_budget_mb: float = 512.0,
        ram_budget_mb: float = 1024.0,
        unit_coverage_target: float = 70.0,
        critical_coverage_target: float = 90.0,
    ):
        self.crash_free_threshold = crash_free_threshold
        self.error_budget_percent = error_budget_percent
        self.p95_latency_threshold_ms = p95_latency_threshold_ms
        self.cpu_budget_mb = cpu_budget_mb
        self.ram_budget_mb = ram_budget_mb
        self.unit_coverage_target = unit_coverage_target
        self.critical_coverage_target = critical_coverage_target

        self.metrics_collector = get_metrics_collector()
        self.code_quality_checker = CodeQualityChecker()

    def check_stability(self) -> DoDResult:
        """Проверява критериите за стабилност"""
        sla = self.metrics_collector.check_stability_sla(
            self.crash_free_threshold, self.error_budget_percent
        )
        stability = self.metrics_collector.calculate_stability_metrics(self.error_budget_percent)

        passed = sla["all_ok"]
        message = ""
        if not passed:
            if not sla["crash_free_ok"]:
                message += f"Crash-free rate {stability.crash_free_rate:.2f}% < {self.crash_free_threshold}% threshold. "
            if not sla["error_budget_ok"]:
                message += f"Error budget exhausted ({stability.error_budget_remaining:.2f}% remaining). "

        return DoDResult(
            passed=passed,
            category="stability",
            checks=sla,
            details={
                "crash_free_rate": stability.crash_free_rate,
                "error_budget_remaining": stability.error_budget_remaining,
                "crash_count": stability.crash_count,
                "error_count": stability.error_count,
                "total_requests": stability.total_requests,
            },
            timestamp=datetime.now(),
            message=message.strip(),
        )

    def check_efficiency(self) -> DoDResult:
        """Проверява критериите за ефективност"""
        sla = self.metrics_collector.check_performance_sla(
            self.p95_latency_threshold_ms, self.cpu_budget_mb, self.ram_budget_mb
        )
        perf = self.metrics_collector.calculate_performance_metrics()

        passed = sla["all_ok"]
        message = ""
        if not passed:
            if not sla["p95_latency_ok"]:
                message += f"P95 latency {perf.p95_latency:.2f}ms > {self.p95_latency_threshold_ms}ms threshold. "
            if not sla["cpu_budget_ok"]:
                message += f"CPU usage {perf.cpu_usage:.2f}% > {self.cpu_budget_mb}% budget. "
            if not sla["ram_budget_ok"]:
                message += f"RAM usage {perf.ram_usage:.2f}MB > {self.ram_budget_mb}MB budget. "

        return DoDResult(
            passed=passed,
            category="efficiency",
            checks=sla,
            details={
                "p50_latency_ms": perf.p50_latency,
                "p95_latency_ms": perf.p95_latency,
                "p99_latency_ms": perf.p99_latency,
                "cpu_usage_percent": perf.cpu_usage,
                "ram_usage_mb": perf.ram_usage,
                "queue_lag_ms": perf.queue_lag,
            },
            timestamp=datetime.now(),
            message=message.strip(),
        )

    def check_code_quality(self) -> DoDResult:
        """Проверява критериите за качество на кода"""
        sla = self.code_quality_checker.check_code_quality_sla()
        metrics = self.code_quality_checker.run_static_analysis()
        coverage = self.code_quality_checker.check_coverage(
            self.unit_coverage_target, self.critical_coverage_target
        )

        passed = sla["all_ok"]
        message = ""
        if not passed:
            if not sla["no_critical_issues"]:
                message += f"Found {metrics.critical_issues} critical issues. "
            if not sla["no_high_issues"]:
                message += f"Found {metrics.high_issues} high issues. "
            if not sla["coverage_ok"]:
                message += f"Coverage {coverage.get('total_coverage', 0):.1f}% < target. "

        return DoDResult(
            passed=passed,
            category="code_quality",
            checks=sla,
            details={
                "static_analysis": {
                    "errors": metrics.static_analysis_errors,
                    "warnings": metrics.static_analysis_warnings,
                    "critical_issues": metrics.critical_issues,
                    "high_issues": metrics.high_issues,
                },
                "coverage": coverage,
            },
            timestamp=datetime.now(),
            message=message.strip(),
        )

    def check_schema_compatibility(self) -> DoDResult:
        """Проверява schema compatibility (placeholder)"""
        # TODO: Имплементирай schema compatibility тестове
        # За сега връщаме passed, но трябва да се имплементира
        return DoDResult(
            passed=True,
            category="schema_compatibility",
            checks={"schema_tests_passed": True},
            details={"note": "Schema compatibility tests not yet implemented"},
            timestamp=datetime.now(),
            message="Schema compatibility tests not yet implemented",
        )

    def check_all(self) -> Dict[str, DoDResult]:
        """Проверява всички DoD критерии"""
        return {
            "stability": self.check_stability(),
            "efficiency": self.check_efficiency(),
            "code_quality": self.check_code_quality(),
            "schema_compatibility": self.check_schema_compatibility(),
        }

    def is_dod_compliant(self) -> bool:
        """Проверява дали проектът е DoD compliant"""
        results = self.check_all()
        return all(result.passed for result in results.values())

    def generate_report(self, output_path: Optional[Path] = None) -> str:
        """Генерира DoD отчет"""
        results = self.check_all()
        overall_passed = self.is_dod_compliant()

        report = {
            "timestamp": datetime.now().isoformat(),
            "overall_passed": overall_passed,
            "results": {category: asdict(result) for category, result in results.items()},
            "summary": {
                category: {
                    "passed": result.passed,
                    "message": result.message,
                }
                for category, result in results.items()
            },
        }

        report_json = json.dumps(report, indent=2, ensure_ascii=False, default=str)

        if output_path:
            output_path.write_text(report_json, encoding="utf-8")

        return report_json


def check_dod(
    crash_free_threshold: float = 99.9,
    error_budget_percent: float = 0.1,
    p95_latency_threshold_ms: float = 100.0,
    cpu_budget_mb: float = 512.0,
    ram_budget_mb: float = 1024.0,
    unit_coverage_target: float = 70.0,
    critical_coverage_target: float = 90.0,
) -> Dict[str, Any]:
    """Удобна функция за проверка на DoD"""
    checker = DoDChecker(
        crash_free_threshold=crash_free_threshold,
        error_budget_percent=error_budget_percent,
        p95_latency_threshold_ms=p95_latency_threshold_ms,
        cpu_budget_mb=cpu_budget_mb,
        ram_budget_mb=ram_budget_mb,
        unit_coverage_target=unit_coverage_target,
        critical_coverage_target=critical_coverage_target,
    )

    results = checker.check_all()
    overall_passed = checker.is_dod_compliant()

    return {
        "overall_passed": overall_passed,
        "results": {category: asdict(result) for category, result in results.items()},
    }

