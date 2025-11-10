"""
Автоматично извличане на примери от библиотеката

Предоставя инструменти за автоматично извличане и използване на примери.
"""

import re
from typing import List, Dict, Optional, Any
from pathlib import Path
import json

from .examples import ExamplesLibrary


class ExampleExtractor:
    """Извличач на примери"""

    def __init__(self):
        self.examples = ExamplesLibrary()
        self.cache: Dict[str, List[str]] = {}

    def extract_by_keyword(self, keyword: str) -> List[str]:
        """Извлича примери по ключова дума"""
        if keyword in self.cache:
            return self.cache[keyword]

        results = self.examples.search_examples(keyword)
        self.cache[keyword] = results
        return results

    def extract_by_category(self, category: str) -> List[str]:
        """Извлича примери от категория"""
        return self.examples.list_examples(category)

    def extract_working_examples(self) -> List[Dict[str, Any]]:
        """Извлича само работещите примери"""
        all_examples = self.examples.list_examples()
        working = []

        for example_path in all_examples:
            result = self.examples.run_example(example_path)
            if result.get("success"):
                info = self.examples.get_example_info(example_path)
                info["result"] = result.get("result")
                working.append(info)

        return working

    def extract_examples_by_pattern(self, pattern: str) -> List[str]:
        """Извлича примери по regex pattern"""
        all_examples = self.examples.list_examples()
        matching = []

        regex = re.compile(pattern, re.IGNORECASE)
        for example_path in all_examples:
            if regex.search(example_path) or regex.search(Path(example_path).stem):
                matching.append(example_path)

        return matching

    def extract_examples_for_testing(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Извлича примери подходящи за тестване"""
        examples = (
            self.examples.list_examples(category) if category
            else self.examples.list_examples()
        )

        test_examples = []
        for example_path in examples:
            info = self.examples.get_example_info(example_path)
            # Филтрираме по размер и сложност
            if info.get("size", 0) < 10000:  # По-малки от 10KB
                test_examples.append({
                    "path": example_path,
                    "info": info,
                })

        return test_examples

    def get_example_code(self, path: str) -> Optional[str]:
        """Връща кода на пример"""
        return self.examples.get_example(path)

    def extract_similar_examples(self, code: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Намира подобни примери на даден код"""
        all_examples = self.examples.list_examples()
        similar = []

        # Извлича ключови думи от кода
        code_words = set(re.findall(r'\b\w+\b', code.lower()))

        for example_path in all_examples:
            example_code = self.examples.get_example(example_path)
            if not example_code:
                continue

            example_words = set(re.findall(r'\b\w+\b', example_code.lower()))
            common_words = code_words & example_words

            if len(common_words) >= 3:  # Поне 3 общи думи
                similarity = len(common_words) / max(len(code_words), len(example_words))
                similar.append({
                    "path": example_path,
                    "similarity": similarity,
                    "common_words": list(common_words)[:5],
                })

        # Сортира по подобие
        similar.sort(key=lambda x: x["similarity"], reverse=True)
        return similar[:limit]

    def extract_examples_by_complexity(self, min_complexity: int = 0, max_complexity: int = 100) -> List[Dict[str, Any]]:
        """Извлича примери по сложност"""
        from .analysis import CodeAnalyzer

        analyzer = CodeAnalyzer()
        examples = self.examples.list_examples()
        results = []

        for example_path in examples:
            code = self.examples.get_example(example_path)
            if not code:
                continue

            analysis = analyzer.analyze_code(code, example_path)
            if analysis.get("success"):
                complexity = analysis.get("metrics", {}).get("complexity", 0)
                if min_complexity <= complexity <= max_complexity:
                    results.append({
                        "path": example_path,
                        "complexity": complexity,
                        "metrics": analysis.get("metrics"),
                    })

        return sorted(results, key=lambda x: x["complexity"])

