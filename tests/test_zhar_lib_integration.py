"""
Тестове за интеграцията на ЖАР Библиотека

Тества автоматичното докладване на грешки и извличане на примери.
"""

import unittest
import tempfile
from pathlib import Path

from zhar_lib import (
    ExamplesLibrary,
    ErrorAnalyzer,
    CodeAnalyzer,
    AutomationTools,
    ErrorReporter,
    ExampleExtractor,
    get_error_reporter,
    report_error,
)


class TestErrorReporting(unittest.TestCase):
    """Тестове за автоматично докладване на грешки"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.reporter = get_error_reporter()

    def test_error_reporting(self):
        """Тест: Докладване на грешка"""
        try:
            raise ValueError("Тестова грешка за докладване")
        except Exception as e:
            report = report_error(e, {"test": "test_error_reporting"})
            self.assertIsNotNone(report)
            self.assertEqual(report.error_type, "ValueError")
            self.assertIn("Тестова грешка", report.message)

    def test_error_statistics(self):
        """Тест: Статистика за грешки"""
        # Докладваме няколко грешки
        report_error(ValueError("Грешка 1"), {"test": "statistics"})
        report_error(SyntaxError("Грешка 2"), {"test": "statistics"})
        report_error(ValueError("Грешка 3"), {"test": "statistics"})

        stats = self.reporter.get_error_statistics()
        self.assertGreaterEqual(stats["total"], 3)
        self.assertIn("by_type", stats)
        self.assertIn("by_category", stats)

    def test_recent_errors(self):
        """Тест: Последни грешки"""
        # Докладваме грешка
        report_error(ValueError("Последна грешка"), {"test": "recent"})

        recent = self.reporter.get_recent_errors(limit=5)
        self.assertGreater(len(recent), 0)
        self.assertLessEqual(len(recent), 5)


class TestExampleExtraction(unittest.TestCase):
    """Тестове за извличане на примери"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.extractor = ExampleExtractor()

    def test_extract_by_keyword(self):
        """Тест: Извличане по ключова дума"""
        examples = self.extractor.extract_by_keyword("hello")
        self.assertIsInstance(examples, list)
        self.assertGreater(len(examples), 0)

    def test_extract_by_category(self):
        """Тест: Извличане по категория"""
        examples = self.extractor.extract_by_category("basic")
        self.assertIsInstance(examples, list)
        self.assertGreater(len(examples), 0)

    def test_extract_similar_examples(self):
        """Тест: Намиране на подобни примери"""
        code = """
нека х = 5
печат(х)
"""
        similar = self.extractor.extract_similar_examples(code, limit=5)
        self.assertIsInstance(similar, list)
        self.assertLessEqual(len(similar), 5)

    def test_get_example_code(self):
        """Тест: Получаване на код на пример"""
        examples = self.extractor.extract_by_category("basic")
        if examples:
            code = self.extractor.get_example_code(examples[0])
            self.assertIsNotNone(code)
            self.assertIsInstance(code, str)
            self.assertGreater(len(code), 0)


class TestAutomationTools(unittest.TestCase):
    """Тестове за автоматизация"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.automation = AutomationTools()

    def test_quick_test_success(self):
        """Тест: Бърз тест на успешен код"""
        code = """
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
"""
        result = self.automation.quick_test(code)
        self.assertTrue(result.success)
        self.assertIsNotNone(result.data)
        self.assertIn("similar_examples", result.data)

    def test_quick_test_error(self):
        """Тест: Бърз тест на код с грешка"""
        code = """
нека х = грешка
печат(х)
"""
        result = self.automation.quick_test(code)
        self.assertFalse(result.success)
        self.assertIsNotNone(result.error)
        # При грешка трябва да има подобни примери
        if result.data:
            self.assertIn("similar_examples", result.data)

    def test_run_example_batch(self):
        """Тест: Batch изпълнение на примери"""
        examples = ["basic/ex01_hello.zhar"]
        results = self.automation.run_example_batch(examples, stop_on_error=False)
        self.assertIn("total", results)
        self.assertIn("success", results)
        self.assertIn("errors", results)
        self.assertIn("results", results)

    def test_find_problematic_examples(self):
        """Тест: Намиране на проблемни примери"""
        problematic = self.automation.find_problematic_examples(threshold=10.0)
        self.assertIsInstance(problematic, list)


class TestCodeAnalysis(unittest.TestCase):
    """Тестове за анализ на код"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.analyzer = CodeAnalyzer()

    def test_analyze_code(self):
        """Тест: Анализ на код"""
        code = """
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
"""
        result = self.analyzer.analyze_code(code)
        self.assertTrue(result.get("success"))
        self.assertIn("metrics", result)
        self.assertIn("performance", result)

    def test_analyze_file(self):
        """Тест: Анализ на файл"""
        examples = ExamplesLibrary()
        example_list = examples.list_examples("basic")
        if example_list:
            result = self.analyzer.analyze_file(f"examples/{example_list[0]}")
            self.assertIn("success", result)
            if result.get("success"):
                self.assertIn("metrics", result)
                self.assertIn("performance", result)


class TestIntegration(unittest.TestCase):
    """Тестове за интеграция"""

    def test_error_with_examples(self):
        """Тест: Грешка с предложени примери"""
        automation = AutomationTools()
        code = """
нека х = грешка
печат(х)
"""
        result = automation.quick_test(code)
        if not result.success and result.data:
            # При грешка трябва да има подобни примери
            similar = result.data.get("similar_examples", [])
            self.assertIsInstance(similar, list)

    def test_error_reporting_integration(self):
        """Тест: Интеграция на докладване на грешки"""
        # Докладваме грешка
        try:
            raise ValueError("Интеграционна грешка")
        except Exception as e:
            report = report_error(e, {"test": "integration"})
            self.assertIsNotNone(report)

        # Проверяваме статистиката
        reporter = get_error_reporter()
        stats = reporter.get_error_statistics()
        self.assertGreaterEqual(stats["total"], 1)


class TestExamplesLibrary(unittest.TestCase):
    """Тестове за библиотеката с примери"""

    def setUp(self):
        """Настройка преди всеки тест"""
        self.examples = ExamplesLibrary()

    def test_list_examples(self):
        """Тест: Списък с примери"""
        all_examples = self.examples.list_examples()
        self.assertGreater(len(all_examples), 0)

    def test_get_categories(self):
        """Тест: Категории"""
        categories = self.examples.get_categories()
        self.assertIsInstance(categories, list)
        self.assertGreater(len(categories), 0)

    def test_search_examples(self):
        """Тест: Търсене на примери"""
        results = self.examples.search_examples("hello")
        self.assertIsInstance(results, list)

    def test_run_example(self):
        """Тест: Изпълнение на пример"""
        example_list = self.examples.list_examples("basic")
        if example_list:
            result = self.examples.run_example(example_list[0])
            self.assertIn("success", result)


if __name__ == "__main__":
    unittest.main()

