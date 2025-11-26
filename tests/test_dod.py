"""
Тестове за Definition of Done проверки
"""

import unittest
import sys

# Skip if psutil is not compatible with current Python version
try:
    from zhar_lib import DoDChecker, get_metrics_collector
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    DoDChecker = None
    get_metrics_collector = None


@unittest.skipUnless(PSUTIL_AVAILABLE, "psutil not compatible with Python 3.14")


class TestDoDChecker(unittest.TestCase):
    """Тестове за DoD checker"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.checker = DoDChecker(
            crash_free_threshold=99.9,
            error_budget_percent=0.1,
            p95_latency_threshold_ms=100.0,
            cpu_budget_mb=512.0,
            ram_budget_mb=1024.0,
            unit_coverage_target=70.0,
            critical_coverage_target=90.0,
        )

    def test_check_stability(self):
        """Тест: Проверка на стабилност"""
        result = self.checker.check_stability()
        self.assertIsNotNone(result)
        self.assertIn("passed", result.__dict__)
        self.assertEqual(result.category, "stability")

    def test_check_efficiency(self):
        """Тест: Проверка на ефективност"""
        result = self.checker.check_efficiency()
        self.assertIsNotNone(result)
        self.assertIn("passed", result.__dict__)
        self.assertEqual(result.category, "efficiency")

    def test_check_code_quality(self):
        """Тест: Проверка на качество на кода"""
        result = self.checker.check_code_quality()
        self.assertIsNotNone(result)
        self.assertIn("passed", result.__dict__)
        self.assertEqual(result.category, "code_quality")

    def test_check_all(self):
        """Тест: Проверка на всички критерии"""
        results = self.checker.check_all()
        self.assertIn("stability", results)
        self.assertIn("efficiency", results)
        self.assertIn("code_quality", results)
        self.assertIn("schema_compatibility", results)

    def test_is_dod_compliant(self):
        """Тест: Проверка дали е DoD compliant"""
        compliant = self.checker.is_dod_compliant()
        self.assertIsInstance(compliant, bool)

    def test_generate_report(self):
        """Тест: Генериране на отчет"""
        report = self.checker.generate_report()
        self.assertIsInstance(report, str)
        self.assertIn("overall_passed", report)


class TestMetricsCollector(unittest.TestCase):
    """Тестове за metrics collector"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.collector = get_metrics_collector()

    def test_record_latency(self):
        """Тест: Записване на latency"""
        self.collector.record_latency(50.0)
        self.collector.record_latency(100.0)
        self.collector.record_latency(150.0)

        metrics = self.collector.calculate_performance_metrics()
        self.assertGreater(metrics.p95_latency, 0)

    def test_record_error(self):
        """Тест: Записване на грешка"""
        self.collector.record_error("ValueError", "test_component")
        stability = self.collector.calculate_stability_metrics()
        self.assertGreaterEqual(stability.error_count, 1)

    def test_record_crash(self):
        """Тест: Записване на crash"""
        self.collector.record_crash("test_component", "Test crash")
        stability = self.collector.calculate_stability_metrics()
        self.assertGreaterEqual(stability.crash_count, 1)

    def test_get_metrics_summary(self):
        """Тест: Получаване на обобщение на метрики"""
        summary = self.collector.get_metrics_summary()
        self.assertIn("performance", summary)
        self.assertIn("stability", summary)
        self.assertIn("sla_checks", summary)


if __name__ == "__main__":
    unittest.main()

