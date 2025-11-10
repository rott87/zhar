"""
Инструменти за автоматизация на работа с ЖАР

Предоставя скриптове и инструменти за бърза работа с ЖАР програми.
"""

import time
from typing import Dict, List, Optional, Any
from pathlib import Path
from dataclasses import dataclass
import json

from .examples import ExamplesLibrary
from .errors import ErrorAnalyzer
from .analysis import CodeAnalyzer
from .error_reporter import get_error_reporter
from .example_extractor import ExampleExtractor
from core.parser import Parser
from core.lexer import lex


@dataclass
class TaskResult:
    """Резултат от задача"""

    success: bool
    message: str
    data: Optional[Any] = None
    execution_time: float = 0.0
    error: Optional[str] = None


class AutomationTools:
    """Инструменти за автоматизация"""

    def __init__(self):
        self.examples = ExamplesLibrary()
        self.error_analyzer = ErrorAnalyzer()
        self.code_analyzer = CodeAnalyzer()
        self.error_reporter = get_error_reporter()
        self.example_extractor = ExampleExtractor()
        self.task_history: List[TaskResult] = []

    def run_example_batch(
        self, examples: List[str], stop_on_error: bool = False
    ) -> Dict[str, Any]:
        """Изпълнява множество примери"""
        results = []
        success_count = 0
        error_count = 0

        for example_path in examples:
            start_time = time.time()
            result = self.examples.run_example(example_path)
            execution_time = time.time() - start_time

            if result["success"]:
                success_count += 1
            else:
                error_count += 1
                # Анализира и докладва грешката
                try:
                    error = Exception(result["error"])
                    error_report = self.error_analyzer.analyze_error(error)
                    # Автоматично докладване в библиотеката
                    self.error_reporter.report_error(
                        error,
                        {
                            "component": "AutomationTools",
                            "operation": "run_example_batch",
                            "example_path": example_path,
                        },
                    )
                    result["error_analysis"] = {
                        "category": self.error_analyzer._categorize_error(
                            result["error"]
                        ),
                        "suggestions": error_report.suggestions,
                    }
                except (KeyError, AttributeError, TypeError):
                    pass

                if stop_on_error:
                    break

            result["execution_time"] = execution_time
            results.append(result)

        return {
            "total": len(examples),
            "success": success_count,
            "errors": error_count,
            "results": results,
        }

    def analyze_all_examples(self) -> Dict[str, Any]:
        """Анализира всички примери"""
        examples = self.examples.list_examples()
        analysis_results = []

        for example_path in examples:
            try:
                content = self.examples.get_example(example_path)
                if content:
                    analysis = self.code_analyzer.analyze_code(content, example_path)
                    analysis["path"] = example_path
                    analysis_results.append(analysis)
            except (OSError, IOError, SyntaxError, NameError, TypeError, ValueError, RuntimeError) as e:
                analysis_results.append(
                    {
                        "path": example_path,
                        "success": False,
                        "error": str(e),
                    }
                )

        # Статистика
        successful = [a for a in analysis_results if a.get("success")]
        total_statements = sum(a.get("metrics", {}).get("statements", 0) for a in successful)
        total_functions = sum(a.get("metrics", {}).get("functions", 0) for a in successful)
        avg_complexity = (
            sum(a.get("metrics", {}).get("complexity", 0) for a in successful)
            / len(successful)
            if successful
            else 0
        )

        return {
            "total_examples": len(examples),
            "analyzed": len(analysis_results),
            "successful": len(successful),
            "statistics": {
                "total_statements": total_statements,
                "total_functions": total_functions,
                "average_complexity": avg_complexity,
            },
            "results": analysis_results,
        }

    def find_problematic_examples(self, threshold: float = 1.0) -> List[Dict[str, Any]]:
        """Намира примери с проблеми (бавни или с грешки)"""
        examples = self.examples.list_examples()
        problematic = []

        for example_path in examples:
            try:
                content = self.examples.get_example(example_path)
                if not content:
                    continue

                # Анализ
                analysis = self.code_analyzer.analyze_code(content, example_path)
                if not analysis.get("success"):
                    problematic.append(
                        {
                            "path": example_path,
                            "issue": "parse_error",
                            "error": analysis.get("error"),
                        }
                    )
                    continue

                # Проверка за бавни примери
                perf = analysis.get("performance", {})
                exec_time = perf.get("execution_time", 0)
                if exec_time > threshold:
                    problematic.append(
                        {
                            "path": example_path,
                            "issue": "slow_execution",
                            "execution_time": exec_time,
                            "threshold": threshold,
                        }
                    )

            except (OSError, IOError, SyntaxError, NameError, TypeError, ValueError, RuntimeError) as e:
                problematic.append(
                    {
                        "path": example_path,
                        "issue": "exception",
                        "error": str(e),
                    }
                )

        return problematic

    def generate_report(self, output_path: Optional[str] = None) -> str:
        """Генерира отчет за всички примери и анализи"""
        report = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "examples": {
                "total": len(self.examples.list_examples()),
                "categories": self.examples.get_categories(),
            },
            "errors": self.error_analyzer.get_error_statistics(),
            "analysis": self.analyze_all_examples(),
            "problematic": self.find_problematic_examples(),
        }

        report_json = json.dumps(report, indent=2, ensure_ascii=False)

        if output_path:
            Path(output_path).write_text(report_json, encoding="utf-8")

        return report_json

    def quick_test(self, code: str) -> TaskResult:
        """Бърз тест на код"""
        start_time = time.time()
        try:
            analysis = self.code_analyzer.analyze_code(code)
            execution_time = time.time() - start_time

            if analysis.get("success"):
                # Търси подобни примери
                similar_examples = self.example_extractor.extract_similar_examples(code, limit=3)
                return TaskResult(
                    success=True,
                    message="Кодът се изпълнява успешно",
                    data={
                        **analysis,
                        "similar_examples": similar_examples,
                    },
                    execution_time=execution_time,
                )
            else:
                error = Exception(analysis.get("error", "Unknown error"))
                error_report = self.error_analyzer.analyze_error(error)
                # Автоматично докладване в библиотеката
                self.error_reporter.report_error(
                    error,
                    {
                        "component": "AutomationTools",
                        "operation": "quick_test",
                        "code_snippet": code[:200],
                    },
                )
                # Търси подобни примери за решаване на проблема
                similar_examples = self.example_extractor.extract_similar_examples(code, limit=3)
                return TaskResult(
                    success=False,
                    message="Грешка при изпълнение",
                    error=analysis.get("error"),
                    execution_time=execution_time,
                    data={
                        "error_analysis": error_report.__dict__,
                        "similar_examples": similar_examples,
                    },
                )
        except (OSError, IOError, SyntaxError, NameError, TypeError, ValueError, RuntimeError) as e:
            # Автоматично докладване в библиотеката
            self.error_reporter.report_error(
                e,
                {
                    "component": "AutomationTools",
                    "operation": "quick_test",
                    "code_snippet": code[:200],
                },
            )
            return TaskResult(
                success=False,
                message="Неочаквана грешка",
                error=str(e),
                execution_time=time.time() - start_time,
            )

    def auto_fix_suggestions(self, code: str) -> List[str]:
        """Предлага автоматични корекции за код"""
        suggestions = []
        try:
            tokens = lex(code)
            parser = Parser(tokens)
            parser.parse()  # Parse за валидация, но не използваме резултата
        except (SyntaxError, NameError, TypeError, ValueError, RuntimeError, AttributeError) as e:
            error_msg = str(e)
            error_report = self.error_analyzer.analyze_error(e)
            suggestions.extend(error_report.suggestions)

            # Специфични предложения
            if "Очаквах" in error_msg:
                suggestions.append("Проверете синтаксиса - може да липсва символ")
            if "не е дефиниран" in error_msg:
                suggestions.append("Добавете дефиниция на променливата")

        return suggestions

