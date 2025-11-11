"""Типова проверка (v3) - Строг режим с позиционни данни.
=====================================================

Подобрена типова проверка с:
- Детайлни позиционни данни (файл:ред:колона)
- Строг режим активиран с --strict-types флаг
- Ясни съобщения за грешки с контекст (на български)
- Български типове (цяло, реално, низ, булев, списък, речник, и т.н.)
- Връща списък от TypecheckError обекти
"""

from __future__ import annotations

from dataclasses import dataclass

from .syntax.ast import Assign, Call, Expr, ExprStmt, Number, Program, String
from .type_utils import (
    bulgarian_to_internal,
    internal_to_bulgarian,
    normalize_type_name,
)


@dataclass
class TypecheckError:
    """Структурирана грешка от типовата проверка."""
    message: str
    file_path: str | None = None
    line: int | None = None
    column: int | None = None
    error_type: str = "TYPE_ERROR"
    suggestion: str | None = None

    def format(self) -> str:
        """Форматира грешката за изход."""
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


def _infer_type(e: Expr, strict_mode: bool = False, use_bulgarian: bool = True) -> str | None:
    """Инференс на типове с подобрена логика.
    
    Args:
        e: Израз за инференс на тип
        strict_mode: Строг режим за проверка
        use_bulgarian: Използвай български имена на типове
    
    Returns:
        Име на типа (български или вътрешен) или None
    """
    # Базови типове
    if isinstance(e, Number):
        return "реално" if use_bulgarian else "float"
    if isinstance(e, String):
        return "низ" if use_bulgarian else "str"
    
    # Проверка за type annotation в израза
    if hasattr(e, "type_annotation") and e.type_annotation:
        type_name = e.type_annotation.type_name
        if use_bulgarian:
            return normalize_type_name(type_name)
        else:
            return bulgarian_to_internal(type_name)
    
    if isinstance(e, Call):
        fn = e.func if isinstance(e.func, str) else None
        if isinstance(fn, str) and fn.startswith("__binop__"):
            ta = _infer_type(e.args[0], strict_mode, use_bulgarian)
            tb = _infer_type(e.args[1], strict_mode, use_bulgarian)

            # В строг режим - по-строги правила
            if strict_mode:
                if ta != tb:
                    return None  # Несъвместими типове
                return ta
            else:
                # Permissive режим - numeric coercion
                if ta == tb:
                    return ta
                # Конвертиране към вътрешни типове за сравнение
                ta_internal = bulgarian_to_internal(ta) if use_bulgarian and ta else ta
                tb_internal = bulgarian_to_internal(tb) if use_bulgarian and tb else tb
                if ta_internal in ("float", "int", "number") and tb_internal in ("float", "int", "number"):
                    return "реално" if use_bulgarian else "float"
                if ta_internal in ("str", "string") or tb_internal in ("str", "string"):
                    return "низ" if use_bulgarian else "str"
                return None
        # неизвестни повиквания — не знаем типа
        return None
    return None


def typecheck_v3(prog: Program, strict_mode: bool = False, file_path: str | None = None, use_bulgarian: bool = True) -> list[TypecheckError]:
    """Типова проверка v3 с подобрени съобщения и позиционни данни.
    
    Args:
        prog: AST програма за проверка
        strict_mode: Строг режим за проверка
        file_path: Път до файла (за грешки)
        use_bulgarian: Използвай български имена на типове и съобщения
    
    Returns:
        Списък от TypecheckError обекти
    """
    errors: list[TypecheckError] = []

    def check_expr(e: Expr, context: str = ""):
        """Проверява израз за типови грешки."""
        _ = context  # Намеренно unused за бъдеща употреба
        if (
            isinstance(e, Call)
            and isinstance(e.func, str)
            and e.func.startswith("__binop__")
        ):
            t1 = _infer_type(e.args[0], strict_mode, use_bulgarian)
            t2 = _infer_type(e.args[1], strict_mode, use_bulgarian)

            if t1 is not None and t2 is not None and t1 != t2:
                # Извличане на оператор от функционното име
                op = e.func.replace("__binop__", "").replace("_", " ")
                
                # Нормализиране на типовете към български
                t1_bg = normalize_type_name(t1) if use_bulgarian else t1
                t2_bg = normalize_type_name(t2) if use_bulgarian else t2

                suggestion = None
                if not strict_mode:
                    suggestion = "Използвайте --strict-types за по-строги проверки"
                elif t1_bg in ("реално", "цяло") and t2_bg == "низ":
                    suggestion = f"Преобразувайте числото към текст: КъмНиз({e.args[0]})"
                elif t1_bg == "низ" and t2_bg in ("реално", "цяло"):
                    suggestion = f"Преобразувайте текста към число: Реално({e.args[1]})"
                elif t1_bg == "цяло" and t2_bg == "реално":
                    suggestion = f"Преобразувайте цялото число към реално: Реално({e.args[0]})"
                elif t1_bg == "реално" and t2_bg == "цяло":
                    suggestion = f"Преобразувайте реалното число към цяло: Цяло({e.args[1]})"

                error = TypecheckError(
                    message=f"Несъвместими типове за оператор '{op}': {t1_bg} vs {t2_bg}",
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
            # Проверка за типова анотация
            if hasattr(st, 'type_annotation') and st.type_annotation:
                expected_type = normalize_type_name(st.type_annotation.type_name)
                actual_type = _infer_type(st.value, strict_mode, use_bulgarian=True)
                
                if actual_type is not None:
                    actual_type_bg = normalize_type_name(actual_type)
                    if expected_type != actual_type_bg:
                        # Проверка за съвместимост (цяло <-> реално)
                        expected_internal = bulgarian_to_internal(expected_type)
                        actual_internal = bulgarian_to_internal(actual_type_bg)
                        
                        if expected_internal in ("int", "float", "number") and actual_internal in ("int", "float", "number"):
                            # Числени типове са съвместими в permissive режим
                            if strict_mode:
                                suggestion = f"Преобразувайте към {expected_type}: {expected_type}({st.value})"
                                error = TypecheckError(
                                    message=f"Типова несъвместимост: очаквах {expected_type}, получих {actual_type_bg}",
                                    file_path=file_path,
                                    line=getattr(st, 'line', None),
                                    column=getattr(st, 'col', None),
                                    error_type="TYPE_MISMATCH",
                                    suggestion=suggestion
                                )
                                errors.append(error)
                        else:
                            # Несъвместими типове
                            suggestion = f"Преобразувайте към {expected_type} или променете типовата анотация на {actual_type_bg}"
                            error = TypecheckError(
                                message=f"Типова несъвместимост: очаквах {expected_type}, получих {actual_type_bg}",
                                file_path=file_path,
                                line=getattr(st, 'line', None),
                                column=getattr(st, 'col', None),
                                error_type="TYPE_MISMATCH",
                                suggestion=suggestion
                            )
                            errors.append(error)
        elif isinstance(st, ExprStmt):
            check_expr(st.expr, context)

    return errors


def format_typecheck_errors(errors: list[TypecheckError]) -> str:
    """Форматира списък от грешки за показване на потребителя."""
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
