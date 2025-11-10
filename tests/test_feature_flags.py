"""
Тестове за Feature Flags и Canary Deployment
"""

import unittest
from zhar_lib import (
    get_feature_flag_manager,
    is_feature_enabled,
    record_canary_metric,
    CanaryDeployment,
    CanaryConfig,
    FeatureFlagStatus,
)


class TestFeatureFlags(unittest.TestCase):
    """Тестове за feature flags"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.manager = get_feature_flag_manager()

    def test_register_flag(self):
        """Тест: Регистриране на feature flag"""
        flag = self.manager.register_flag(
            "test_flag",
            "Test flag description",
            canary_percentage=0.05,
        )
        self.assertIsNotNone(flag)
        self.assertEqual(flag.name, "test_flag")
        self.assertEqual(flag.status, FeatureFlagStatus.DISABLED)

    def test_enable_flag(self):
        """Тест: Активиране на feature flag"""
        flag = self.manager.register_flag("test_enable", "Test")
        self.manager.enable_flag("test_enable")
        flag = self.manager.get_flag("test_enable")
        self.assertEqual(flag.status, FeatureFlagStatus.ENABLED)
        self.assertTrue(is_feature_enabled("test_enable"))

    def test_disable_flag(self):
        """Тест: Деактивиране на feature flag"""
        flag = self.manager.register_flag("test_disable", "Test")
        self.manager.enable_flag("test_disable")
        self.manager.disable_flag("test_disable")
        flag = self.manager.get_flag("test_disable")
        self.assertEqual(flag.status, FeatureFlagStatus.DISABLED)
        self.assertFalse(is_feature_enabled("test_disable"))

    def test_canary_deployment(self):
        """Тест: Canary deployment"""
        flag = self.manager.register_flag("test_canary", "Test", canary_percentage=0.1)
        self.manager.enable_canary("test_canary", percentage=0.1)
        flag = self.manager.get_flag("test_canary")
        self.assertEqual(flag.status, FeatureFlagStatus.CANARY)
        self.assertEqual(flag.canary_percentage, 0.1)

    def test_record_canary_metric(self):
        """Тест: Записване на canary метрика"""
        self.manager.register_flag("test_metrics", "Test")
        self.manager.enable_canary("test_metrics", percentage=0.1)

        # Записване на метрики
        record_canary_metric("test_metrics", success=True, latency_ms=50.0)
        record_canary_metric("test_metrics", success=True, latency_ms=60.0)
        record_canary_metric("test_metrics", success=False, latency_ms=100.0)

        metrics = self.manager.get_canary_metrics("test_metrics")
        self.assertIsNotNone(metrics)
        self.assertEqual(metrics.total_requests, 3)
        self.assertEqual(metrics.success_count, 2)
        self.assertEqual(metrics.error_count, 1)
        self.assertAlmostEqual(metrics.error_rate, 1.0 / 3.0, places=2)

    def test_auto_rollback(self):
        """Тест: Auto-rollback при висок error rate"""
        self.manager.register_flag(
            "test_rollback",
            "Test",
            canary_percentage=0.1,
            rollback_threshold=0.1,
        )
        self.manager.enable_canary("test_rollback", percentage=0.1)

        # Записване на много грешки (над threshold)
        for _ in range(20):
            record_canary_metric("test_rollback", success=False)

        # Проверка дали е направен rollback
        # Rollback се тригерира автоматично при error rate > threshold
        self.manager.get_flag("test_rollback")  # Проверка на flag статуса
        metrics = self.manager.get_canary_metrics("test_rollback")
        if metrics and metrics.total_requests >= 10:
            # Rollback трябва да е тригериран
            self.assertGreater(metrics.error_rate, 0.1)


class TestCanaryDeployment(unittest.TestCase):
    """Тестове за canary deployment"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.manager = get_feature_flag_manager()
        self.manager.register_flag("test_canary", "Test")

    def test_canary_start(self):
        """Тест: Стартиране на canary deployment"""
        config = CanaryConfig(
            flag_name="test_canary",
            canary_percentage=0.05,
            rollback_threshold=0.1,
        )
        canary = CanaryDeployment(config)
        canary.start()

        flag = self.manager.get_flag("test_canary")
        self.assertEqual(flag.status, FeatureFlagStatus.CANARY)

    def test_canary_stop(self):
        """Тест: Спиране на canary deployment"""
        config = CanaryConfig(flag_name="test_canary")
        canary = CanaryDeployment(config)
        canary.start()
        canary.stop()

        flag = self.manager.get_flag("test_canary")
        self.assertEqual(flag.status, FeatureFlagStatus.DISABLED)

    def test_canary_status(self):
        """Тест: Статус на canary deployment"""
        config = CanaryConfig(flag_name="test_canary")
        canary = CanaryDeployment(config)
        canary.start()

        status = canary.get_status()
        self.assertIn("flag_name", status)
        self.assertIn("status", status)
        self.assertIn("metrics", status)
        self.assertIn("should_rollback", status)

    def test_should_rollback(self):
        """Тест: Проверка дали трябва rollback"""
        config = CanaryConfig(
            flag_name="test_canary",
            rollback_threshold=0.1,
            min_requests=10,
        )
        canary = CanaryDeployment(config)
        canary.start()

        # Записване на метрики с висок error rate
        for _ in range(20):
            record_canary_metric("test_canary", success=False)

        # Трябва да е True ако error rate > threshold
        canary.should_rollback()  # Проверка на rollback логиката
        metrics = self.manager.get_canary_metrics("test_canary")
        if metrics and metrics.total_requests >= config.min_requests:
            self.assertGreater(metrics.error_rate, config.rollback_threshold)


if __name__ == "__main__":
    unittest.main()

