"""
Типова проверка (v3) - Строг режим с позиционни данни
=====================================================

Подобрена типова проверка с:
- Детайлни позиционни данни (файл:ред:колона)  
- Строг режим активиран с --strict-types флаг
- Ясни съобщения за грешки с контекст
- Връща списък от TypecheckError обекти
"""

from __future__ import annotations

from typing import List, Optional
from dataclasses import dataclass

from .syntax.ast import Assign, Call, Expr, ExprStmt, Number, Program, String


@dataclass 
class TypecheckError:
    """Структурирана грешка от типовата проверка"""
    message: str
    file_path: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None
    error_type: str = "TYPE_ERROR"
    suggestion: Optional[str] = None
    
    def format(self) -> str:
        """Форматира грешката за изход"""
        location = ""
        if self.file_path:
            location += f"{self.file_path}"
        if self.line is not None:
            location += f":{self.line}"
        if self.column is not None:
            location += f":{self.column}"
        
        if location:
            result = f"{location}: {self.error_type}: {self.message}"
        else:
            result = f"{self.error_type}: {self.message}"
            
        if self.suggestion:
            result += f"\n  💡 Препоръка: {self.suggestion}"
            
        return result


def _infer_type(e: Expr, strict_mode: bool = False) -> Optional[str]:
    """
    Инференс на типове с подобрена логика
    """
    if isinstance(e, Number):
        return "number"
    if isinstance(e, String):
        return "string"
    if isinstance(e, Call):
        fn = e.func if isinstance(e.func, str) else None
        if isinstance(fn, str) and fn.startswith("__binop__"):
            ta = _infer_type(e.args[0], strict_mode)
            tb = _infer_type(e.args[1], strict_mode)
            
            # В строг режим - по-строги правила
            if strict_mode:
                if ta != tb:
                    return None  # Несъвместими типове
                return ta
            else:
                # Permissive режим - numeric coercion  
                if ta == tb:
                    return ta
                if ta in ("number", "string") and tb in ("number", "string"):
                    return "string"  # Автоматично преобразуване към string
                return None
        # неизвестни повиквания — не знаем типа
        return None
    return None


def typecheck_v3(prog: Program, strict_mode: bool = False, file_path: Optional[str] = None) -> List[TypecheckError]:
    """
    Типова проверка v3 с подобрени съобщения и позиционни данни
    """
    errors: List[TypecheckError] = []

    def check_expr(e: Expr, context: str = ""):
        """Проверява израз за типови грешки"""
        _ = context  # Намеренно unused за бъдеща употреба
        if (
            isinstance(e, Call)
            and isinstance(e.func, str)
            and e.func.startswith("__binop__")
        ):
            t1 = _infer_type(e.args[0], strict_mode)
            t2 = _infer_type(e.args[1], strict_mode)
            
            if t1 is not None and t2 is not None and t1 != t2:
                # Извличане на оператор от функционното име
                op = e.func.replace("__binop__", "").replace("_", " ")
                
                suggestion = None
                if not strict_mode:
                    suggestion = "Използвайте --strict-types за по-строги проверки"
                elif t1 == "number" and t2 == "string":
                    suggestion = f"Преобразувайте числото към текст: str({e.args[0]})"
                elif t1 == "string" and t2 == "number":
                    suggestion = f"Преобразувайте текста към число: float({e.args[1]})"
                
                error = TypecheckError(
                    message=f"Несъвместими типове за оператор '{op}': {t1} vs {t2}",
                    file_path=file_path,
                    line=getattr(e, 'line', None),
                    column=getattr(e, 'col', None),
                    error_type="TYPE_MISMATCH" if strict_mode else "TYPE_WARNING",
                    suggestion=suggestion
                )
                errors.append(error)
        
        # Проверка за undefined variables (бъдещо разширение)
        if isinstance(e, Call) and isinstance(e.func, str):
            if e.func not in ["print", "покажи", "печат"] and not e.func.startswith("__"):
                if strict_mode:
                    error = TypecheckError(
                        message=f"Неразпозната функция: '{e.func}'",
                        file_path=file_path,
                        line=getattr(e, 'line', None),
                        column=getattr(e, 'col', None),
                        error_type="UNDEFINED_FUNCTION",
                        suggestion="Декларирайте функцията или проверете правописа"
                    )
                    errors.append(error)

    # Проверяване на всички statements
    for i, st in enumerate(getattr(prog, "body", []) or []):
        context = f"statement {i+1}"
        
        if isinstance(st, Assign):
            check_expr(st.value, context)
        elif isinstance(st, ExprStmt):
            check_expr(st.expr, context)
            
    return errors


def format_typecheck_errors(errors: List[TypecheckError]) -> str:
    """
    Форматира списък от грешки за показване на потребителя
    """
    if not errors:
        return ""
        
    result = []
    warnings = [e for e in errors if e.error_type == "TYPE_WARNING"]
    real_errors = [e for e in errors if e.error_type != "TYPE_WARNING"]
    
    if real_errors:
        result.append("🚨 Типови грешки:")
        for error in real_errors:
            result.append(f"  {error.format()}")
            
    if warnings:
        result.append("\n⚠️  Предупреждения:")
        for warning in warnings:
            result.append(f"  {warning.format()}")
            
    return "\n".join(result)
