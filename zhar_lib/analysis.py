"""
Инструменти за анализ на ЖАР код

Предоставя анализ на код, производителност, сложност и качество.
"""

import time
import hashlib
from typing import Dict, Optional, Any
from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache

from core.parser import Parser
from core.lexer import lex
from core.vm import VM
from core.compiler import compile_to_vm
from core.convert import convert_to_vm_tuple


@dataclass
class CodeMetrics:
    """Метрики за код"""

    lines: int = 0
    statements: int = 0
    functions: int = 0
    complexity: int = 0
    imports: int = 0
    variables: int = 0


@dataclass
class PerformanceMetrics:
    """Метрики за производителност"""

    parse_time: float = 0.0
    compile_time: float = 0.0
    execution_time: float = 0.0
    memory_usage: Optional[int] = None
    instructions_count: int = 0


class CodeAnalyzer:
    """Анализатор на код с подобрена скорост и точност"""

    def __init__(self):
        self.analysis_cache: Dict[str, Dict[str, Any]] = {}
        self.cache_ttl = 300  # 5 минути TTL за кеша

    def _get_cache_key(self, code: str, file_path: Optional[str] = None) -> str:
        """Генерира cache key за кода"""
        if file_path:
            return file_path
        return hashlib.md5(code.encode()).hexdigest()

    @lru_cache(maxsize=500)
    def _quick_syntax_check(self, code: str) -> Dict[str, Any]:
        """Бърза синтактична проверка без пълно парсване"""
        issues = []
        lines = code.split('\n')
        
        # Бързи проверки
        parens_diff = code.count('(') - code.count(')')
        braces_diff = code.count('{') - code.count('}')
        brackets_diff = code.count('[') - code.count(']')
        
        if parens_diff != 0:
            issues.append({
                "type": "syntax",
                "severity": "error",
                "message": f"Несъответствие в скобите: {parens_diff} незатворени '('"
            })
        
        if braces_diff != 0:
            issues.append({
                "type": "syntax",
                "severity": "error",
                "message": f"Несъответствие в фигурни скоби: {braces_diff} незатворени '{{'"
            })
        
        if brackets_diff != 0:
            issues.append({
                "type": "syntax",
                "severity": "error",
                "message": f"Несъответствие в квадратни скоби: {brackets_diff} незатворени '['"
            })
        
        return {
            "has_issues": len(issues) > 0,
            "issues": issues,
            "quick_check": True
        }

    def analyze_code(self, code: str, file_path: Optional[str] = None, quick: bool = False) -> Dict[str, Any]:
        """Анализира ЖАР код и връща метрики
        
        Args:
            code: Кодът за анализ
            file_path: Път към файла (за кеширане)
            quick: Ако е True, прави само бърза проверка без пълно парсване
        """
        cache_key = self._get_cache_key(code, file_path)
        
        # Проверка на кеша
        if cache_key in self.analysis_cache:
            cached = self.analysis_cache[cache_key]
            if time.time() - cached.get("timestamp", 0) < self.cache_ttl:
                return cached
        
        # Бърза проверка първо
        quick_check = self._quick_syntax_check(code)
        if quick_check["has_issues"] and quick:
            return {
                "success": False,
                "error": quick_check["issues"][0]["message"],
                "error_type": "SyntaxError",
                "issues": quick_check["issues"],
                "quick_check": True,
                "timestamp": time.time()
            }
        
        # Ако има критични синтактични проблеми, не правим пълно парсване
        if quick_check["has_issues"]:
            critical_issues = [i for i in quick_check["issues"] if i["severity"] == "error"]
            if critical_issues:
                result = {
                    "success": False,
                    "error": critical_issues[0]["message"],
                    "error_type": "SyntaxError",
                    "issues": quick_check["issues"],
                    "quick_check": True,
                    "timestamp": time.time()
                }
                self.analysis_cache[cache_key] = result
                return result

        try:
            # Parse
            start_time = time.time()
            tokens = lex(code)
            parser = Parser(tokens)
            ast_obj = parser.parse()
            parse_time = time.time() - start_time

            # Compile
            start_time = time.time()
            # convert_to_vm_tuple очаква Program обект
            tuple_ast = convert_to_vm_tuple(ast_obj)
            bytecode = compile_to_vm(tuple_ast)
            compile_time = time.time() - start_time

            # Metrics
            metrics = self._calculate_metrics(ast_obj)

            # Performance
            start_time = time.time()
            vm = VM()
            result = vm.run(bytecode)
            execution_time = time.time() - start_time

            performance = PerformanceMetrics(
                parse_time=parse_time,
                compile_time=compile_time,
                execution_time=execution_time,
                instructions_count=len(bytecode.instrs),
            )

            analysis = {
                "success": True,
                "metrics": metrics,
                "performance": performance.__dict__,
                "result": result,
                "timestamp": time.time(),
                "quick_check": False
            }

            self.analysis_cache[cache_key] = analysis
            return analysis

        except (SyntaxError, NameError, TypeError, ValueError, RuntimeError, AttributeError) as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__,
            }

    def _calculate_metrics(self, ast_obj) -> Dict[str, Any]:
        """Изчислява метрики за кода"""
        lines = 0
        statements = 0
        functions = 0
        imports = 0
        variables = set()

        # Брои statements
        if hasattr(ast_obj, "statements"):
            statements = len(ast_obj.statements)
            for stmt in ast_obj.statements:
                # Брои функции
                if hasattr(stmt, "__class__"):
                    class_name = stmt.__class__.__name__
                    if class_name == "Function":
                        functions += 1
                    elif class_name == "Import":
                        imports += 1
                    elif class_name == "Let" or class_name == "Assignment":
                        if hasattr(stmt, "name"):
                            variables.add(stmt.name)

        # Приблизителна сложност (брой if/while/for)
        complexity = 0
        if hasattr(ast_obj, "statements"):
            for stmt in ast_obj.statements:
                class_name = stmt.__class__.__name__
                if class_name in ("If", "While", "For"):
                    complexity += 1
                    # Добавя вложените конструкции
                    if hasattr(stmt, "then_body"):
                        complexity += len(stmt.then_body)
                    if hasattr(stmt, "body"):
                        complexity += len(stmt.body)

        return {
            "lines": lines,
            "statements": statements,
            "functions": functions,
            "complexity": complexity,
            "imports": imports,
            "variables": len(variables),
        }

    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Анализира файл с ЖАР код"""
        path = Path(file_path)
        if not path.exists():
            return {"success": False, "error": "Файлът не съществува"}

        try:
            code = path.read_text(encoding="utf-8")
            analysis = self.analyze_code(code, file_path)
            analysis["file"] = {
                "path": str(path),
                "name": path.name,
                "size": path.stat().st_size,
            }
            return analysis
        except (OSError, IOError, SyntaxError, NameError, TypeError, ValueError, RuntimeError) as e:
            return {"success": False, "error": str(e)}

    def compare_codes(self, code1: str, code2: str) -> Dict[str, Any]:
        """Сравнява два кода"""
        analysis1 = self.analyze_code(code1)
        analysis2 = self.analyze_code(code2)

        if not analysis1.get("success") or not analysis2.get("success"):
            return {
                "success": False,
                "error": "Неуспешен анализ на един от кодовете",
            }

        metrics1 = analysis1["metrics"]
        metrics2 = analysis2["metrics"]
        perf1 = analysis1["performance"]
        perf2 = analysis2["performance"]

        return {
            "success": True,
            "metrics_diff": {
                "statements": metrics2["statements"] - metrics1["statements"],
                "functions": metrics2["functions"] - metrics1["functions"],
                "complexity": metrics2["complexity"] - metrics1["complexity"],
            },
            "performance_diff": {
                "parse_time": perf2["parse_time"] - perf1["parse_time"],
                "compile_time": perf2["compile_time"] - perf1["compile_time"],
                "execution_time": perf2["execution_time"] - perf1["execution_time"],
            },
        }

    def benchmark_code(self, code: str, iterations: int = 100) -> Dict[str, Any]:
        """Benchmark на код"""
        times = []
        for _ in range(iterations):
            start = time.time()
            tokens = lex(code)
            parser = Parser(tokens)
            ast_obj = parser.parse()
            tuple_ast = convert_to_vm_tuple(ast_obj)
            bytecode = compile_to_vm(tuple_ast)
            vm = VM()
            vm.run(bytecode)
            times.append(time.time() - start)

        return {
            "iterations": iterations,
            "total_time": sum(times),
            "average_time": sum(times) / len(times),
            "min_time": min(times),
            "max_time": max(times),
            "times": times,
        }

