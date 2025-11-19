"""
Semantic Analysis Helpers
========================

Helper функции за работа със semantic анализ резултати,
включително адаптери за обратна съвместимост.
"""

from typing import List, Union, Dict, Any

from .semantic_analyzer import SemanticResult, SemanticError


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
