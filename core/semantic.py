"""
Semantic Analysis Helpers
========================

Helper функции за работа със semantic анализ резултати,
включително адаптери за обратна съвместимост.
"""

from typing import List, Union, Dict, Any, Optional

from .semantic_analyzer import SemanticResult, SemanticError, SemanticAnalyzer
from .syntax.ast import Program
from .syntax.error_handler import ErrorHandler
from .diagnostics import Diagnostic, convert_to_diagnostics


def get_semantic_errors(result_or_list: Union[SemanticResult, Dict[str, Any], List[Any]]) -> List[Any]:
    """Извлича списък от грешки от semantic анализ резултат.
    
    Този helper функция предоставя обратна съвместимост между:
    - Новия SemanticResult тип
    - Стария dict формат
    - Директен списък от грешки
    
    Args:
        result_or_list: SemanticResult, dict с ключ "errors", или списък от грешки
        
    Returns:
        Списък от грешки (SemanticError обекти, низове, или други формати)
        
    Examples:
        >>> result = analyzer.analyze(ast)
        >>> errors = get_semantic_errors(result)
        >>> if errors:
        ...     print("Има грешки!")
    """
    if isinstance(result_or_list, SemanticResult):
        return result_or_list.errors
    elif isinstance(result_or_list, dict):
        return result_or_list.get("errors", [])
    else:
        # Приемаме, че е списък от грешки
        return result_or_list if isinstance(result_or_list, list) else []


def get_semantic_error_messages(result_or_list: Union[SemanticResult, Dict[str, Any], List[Any]]) -> List[str]:
    """Извлича списък от съобщения за грешки от semantic анализ резултат.
    
    Args:
        result_or_list: SemanticResult, dict с ключ "errors", или списък от грешки
        
    Returns:
        Списък от съобщения за грешки (низове)
        
    Examples:
        >>> result = analyzer.analyze(ast)
        >>> error_messages = get_semantic_error_messages(result)
        >>> for msg in error_messages:
        ...     print(msg)
    """
    errors = get_semantic_errors(result_or_list)
    
    # Конвертираме SemanticError обекти към низове
    messages = []
    for error in errors:
        if isinstance(error, SemanticError):
            messages.append(error.message)
        elif isinstance(error, str):
            messages.append(error)
        else:
            # Опитваме се да конвертираме към низ
            messages.append(str(error))
    
    return messages


def has_semantic_errors(result_or_list: Union[SemanticResult, Dict[str, Any], List[Any]]) -> bool:
    """Проверява дали има semantic грешки.
    
    Args:
        result_or_list: SemanticResult, dict с ключ "errors", или списък от грешки
        
    Returns:
        True ако има грешки, False иначе
        
    Examples:
        >>> result = analyzer.analyze(ast)
        >>> if has_semantic_errors(result):
        ...     print("Има грешки!")
    """
    if isinstance(result_or_list, SemanticResult):
        return result_or_list.has_errors()
    elif isinstance(result_or_list, dict):
        errors = result_or_list.get("errors", [])
        return len(errors) > 0 if isinstance(errors, list) else bool(errors)
    else:
        # Приемаме, че е списък
        return len(result_or_list) > 0 if isinstance(result_or_list, list) else bool(result_or_list)


def semantic_check(program: Program, error_handler: Optional[ErrorHandler] = None, source: Optional[str] = None) -> List[Diagnostic]:
    """Извършва semantic анализ на програма и връща списък от диагностики.
    
    Това е основната функция за semantic проверка, използвана от CLI.
    Тя обвива SemanticAnalyzer и предоставя прост интерфейс за получаване на диагностики.
    
    Args:
        program: AST Program обект за анализ
        error_handler: Опционален ErrorHandler за по-добри грешки (ако None, създава нов)
        source: Изходен код (използва се за ErrorHandler, ако error_handler е None)
        
    Returns:
        Списък от диагностики (Diagnostic обекти)
        
    Examples:
        >>> from core.syntax.parser import Parser
        >>> parser = Parser("нека x = 10")
        >>> prog = parser.parse()
        >>> diagnostics = semantic_check(prog)
        >>> if diagnostics:
        ...     print("Има semantic грешки!")
    """
    if error_handler is None:
        from .syntax.error_handler import ErrorHandler
        # ErrorHandler изисква source, използваме празен низ ако не е предоставен
        error_handler = ErrorHandler(source or "")
    
    analyzer = SemanticAnalyzer(error_handler=error_handler)
    result = analyzer.analyze(program)
    
    # Връщаме списъка от диагностики (основен формат)
    return result.diagnostics.copy()
