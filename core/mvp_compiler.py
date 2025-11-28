"""
MVP 0.1 Compiler
================

Компилатор специално за ЖАР 0.1 MVP с пълна semantic проверка.
"""

from __future__ import annotations

from typing import List, Optional

from .syntax.parser import Parser
from .syntax.ast import Program
from .semantic_analyzer import SemanticAnalyzer, SemanticResult
from .semantic import (
    get_semantic_errors,
    has_semantic_errors,
    get_semantic_error_messages,
)
from .syntax.error_handler import ErrorHandler
from .diagnostics import Diagnostic, convert_to_diagnostics
from .compiler import compile_to_vm
from .bytecode import Code


def compile_mvp_0_1(
    source: str, run_semantic_analysis: bool = True, strict_types: bool = True
) -> tuple[Code, Optional[SemanticResult]]:
    """Компилира ЖАР 0.1 MVP код с пълна semantic проверка.

    Args:
        source: Изходният код
        run_semantic_analysis: Изпълнявай semantic анализ
        strict_types: Строг режим на типизация

    Returns:
        Tuple от (компилиран код, semantic анализ резултат)
    """
    # Парсиране
    parser = Parser(source, use_error_handler=True)
    program = parser.parse()

    # Проверка за грешки при парсиране
    if parser.error_handler and parser.error_handler.has_errors():
        diagnostics = parser.error_handler.get_diagnostics()
        error_messages = [
            d.format() for d in diagnostics if d.severity.value == "error"
        ]
        raise SyntaxError(f"Парсиране грешки:\n" + "\n".join(error_messages))

    # Semantic анализ
    semantic_result = None
    if run_semantic_analysis:
        analyzer = SemanticAnalyzer(error_handler=parser.error_handler)
        semantic_result = analyzer.analyze(program)

        # Проверка за semantic грешки (използвай diagnostics)
        if semantic_result.has_errors():
            # Използваме diagnostics като основен формат
            diagnostics = semantic_result.diagnostics
            error_messages = [d.format() for d in diagnostics]
            raise SyntaxError(f"Semantic грешки:\n" + "\n".join(error_messages))

    # Компилация до байткод
    # Конвертираме Program AST към tuple-AST за compile_to_vm
    # За сега използваме директно compile_program
    from .compiler_bc import compile_program

    # Конвертираме Program към tuple-AST формат
    tuple_ast = _program_to_tuple_ast(program)

    # Компилираме
    compiled_code = compile_to_vm(
        tuple_ast,
        strict_types=strict_types,
        run_semantic_analysis=False,  # Вече сме го направили
    )

    return compiled_code, semantic_result


def _program_to_tuple_ast(program: Program) -> List[tuple]:
    """Конвертира Program AST към tuple-AST формат.

    Args:
        program: Program AST node

    Returns:
        Tuple-AST формат
    """
    # За сега връщаме празен списък - трябва да се имплементира
    # пълна конверсия от AST към tuple формат
    return []


def validate_mvp_0_1(source: str) -> dict:
    """Валидира ЖАР 0.1 MVP код.

    Args:
        source: Изходният код

    Returns:
        Резултат от валидацията (за обратна съвместимост с dict)
    """
    parser = Parser(source, use_error_handler=True)
    program = parser.parse()

    analyzer = SemanticAnalyzer(error_handler=parser.error_handler)
    semantic_result = analyzer.analyze(program)

    # Използвай helper функции за обратна съвместимост
    errors = get_semantic_errors(semantic_result)
    error_messages = get_semantic_error_messages(semantic_result)

    # За обратна съвместимост връщаме dict, но използваме новия SemanticResult
    return {
        "valid": not has_semantic_errors(semantic_result),
        "parse_errors": len(parser.error_handler.errors) if parser.error_handler else 0,
        "semantic_errors": len(errors),
        "warnings": (
            len(semantic_result.warnings)
            if isinstance(semantic_result, SemanticResult)
            else len(semantic_result.get("warnings", []))
        ),
        "symbols": (
            semantic_result.symbols
            if isinstance(semantic_result, SemanticResult)
            else semantic_result.get("symbols", [])
        ),  # За обратна съвместимост
        "errors": error_messages,  # За обратна съвместимост
        "warnings": (
            semantic_result.warnings
            if isinstance(semantic_result, SemanticResult)
            else semantic_result.get("warnings", [])
        ),  # За обратна съвместимост
    }
