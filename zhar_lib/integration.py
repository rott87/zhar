"""
Интеграция на библиотеката с core модулите

Автоматично интегрира докладване на грешки и извличане на примери.
"""

import sys
from typing import Optional
from functools import wraps

from .error_reporter import get_error_reporter, report_error
from .example_extractor import ExampleExtractor


def auto_report_errors(func):
    """Декоратор за автоматично докладване на грешки"""

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # Автоматично докладване
            try:
                report_error(
                    e,
                    {
                        "function": func.__name__,
                        "module": func.__module__,
                        "args": str(args)[:200],
                    },
                )
            except Exception:
                pass
            raise

    return wrapper


class LibraryIntegration:
    """Интеграция на библиотеката"""

    def __init__(self):
        self.error_reporter = get_error_reporter()
        self.example_extractor = ExampleExtractor()
        self._integrated = False

    def integrate(self):
        """Интегрира библиотеката с core модулите"""
        if self._integrated:
            return

        # Интегриране с VM
        self._integrate_vm()

        # Интегриране с Parser
        self._integrate_parser()

        # Интегриране с Compiler
        self._integrate_compiler()

        self._integrated = True

    def _integrate_vm(self):
        """Интегриране с VM модула"""
        try:
            from core import vm
            # VM вече има автоматично докладване
            pass
        except Exception:
            pass

    def _integrate_parser(self):
        """Интегриране с Parser модула"""
        try:
            from core import parser
            # Parser вече има автоматично докладване
            pass
        except Exception:
            pass

    def _integrate_compiler(self):
        """Интегриране с Compiler модула"""
        try:
            from core import compiler_bc

            # Добавяне на error reporting в compile_program
            original_compile = compiler_bc.compile_program

            @auto_report_errors
            def wrapped_compile(prog):
                try:
                    return original_compile(prog)
                except Exception as e:
                    report_error(
                        e,
                        {
                            "component": "Compiler",
                            "operation": "compile_program",
                        },
                    )
                    raise

            compiler_bc.compile_program = wrapped_compile
        except Exception:
            pass

    def get_examples_for_error(self, error: Exception, limit: int = 5) -> list:
        """Връща примери свързани с грешката"""
        error_msg = str(error)
        # Търси примери по ключови думи от грешката
        keywords = error_msg.split()[:5]  # Първите 5 думи
        examples = []

        for keyword in keywords:
            if len(keyword) > 3:  # Игнорираме кратки думи
                found = self.example_extractor.extract_by_keyword(keyword)
                examples.extend(found[:limit])

        # Премахваме дубликати
        return list(dict.fromkeys(examples))[:limit]

    def get_suggestions_with_examples(self, error: Exception) -> dict:
        """Връща предложения с примери за решаване на грешката"""
        from .errors import ErrorAnalyzer

        analyzer = ErrorAnalyzer()
        report = analyzer.analyze_error(error)
        examples = self.get_examples_for_error(error)

        return {
            "error_report": report.__dict__,
            "suggestions": report.suggestions,
            "related_examples": examples,
        }


# Глобална интеграция
_integration: Optional[LibraryIntegration] = None


def get_integration() -> LibraryIntegration:
    """Връща глобална интеграция"""
    global _integration
    if _integration is None:
        _integration = LibraryIntegration()
        _integration.integrate()
    return _integration

