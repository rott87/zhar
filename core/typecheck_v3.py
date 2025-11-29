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
from typing import List

from .syntax.ast import (
    Assign,
    AttributeAccess,
    Call,
    Expr,
    ExprStmt,
    Name,
    Number,
    Program,
    String,
)
from .type_utils import (
    bulgarian_to_internal,
    internal_to_bulgarian,
    normalize_type_name,
)
from .type_unification import TypeUnifier, parse_generic_type, format_type, GenericType
from .type_system import get_type_system, TypeSystem
from .diagnostics import (
    Diagnostic,
    DiagnosticCategory,
    DiagnosticSeverity,
    convert_to_diagnostics,
)
from .function_type_inference import infer_function_types, FunctionTypeInferencer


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


def _infer_type(
    e: Expr,
    strict_mode: bool = False,
    use_bulgarian: bool = True,
    unifier: TypeUnifier | None = None,
) -> str | GenericType | None:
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

    # Проверка за списък литерали (за generics)
    if hasattr(e, "elements") and isinstance(getattr(e, "elements"), list):
        elements = getattr(e, "elements")
        if elements:
            # Инференс на типа на елементите
            first_type = _infer_type(elements[0], strict_mode, use_bulgarian, unifier)
            if first_type:
                # Унифицирай типовете на всички елементи
                if unifier:
                    unified_type = first_type
                    for elem in elements[1:]:
                        elem_type = _infer_type(
                            elem, strict_mode, use_bulgarian, unifier
                        )
                        if elem_type:
                            unified = unifier.unify(unified_type, elem_type)
                            if unified:
                                unified_type = unified  # type: ignore[assignment]
                            elif strict_mode:
                                return None  # Несъвместими типове в списък
                    # Върни generic тип Списък<T>
                    return GenericType("списък", [unified_type])
                else:
                    # Без унификатор - върни базов тип
                    return GenericType("списък", [first_type])
            return GenericType("списък", [])  # Празен списък
        else:
            # Празен списък - не можем да инференцираме типа
            return GenericType("списък", []) if strict_mode else "списък"

    # Проверка за type annotation в израза
    if hasattr(e, "type_annotation") and e.type_annotation:
        type_name = e.type_annotation.type_name
        if use_bulgarian:
            return normalize_type_name(type_name)
        else:
            return bulgarian_to_internal(type_name)

    if isinstance(e, Call):
        # Extract function name from func Expr (Name or AttributeAccess)
        fn = None
        if isinstance(e.func, Name):
            fn = e.func.id
        elif isinstance(e.func, AttributeAccess):
            # For attribute access, we can't easily get the function name
            # For now, return None (unknown type)
            return None
        elif isinstance(e.func, str):
            # Backward compatibility: support str func for now
            fn = e.func

        if fn and fn.startswith("__binop__"):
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
                ta_internal = bulgarian_to_internal(ta) if use_bulgarian and isinstance(ta, str) else ta
                tb_internal = bulgarian_to_internal(tb) if use_bulgarian and isinstance(tb, str) else tb
                if ta_internal in ("float", "int", "number") and tb_internal in (
                    "float",
                    "int",
                    "number",
                ):
                    return "реално" if use_bulgarian else "float"
                if ta_internal in ("str", "string") or tb_internal in ("str", "string"):
                    return "низ" if use_bulgarian else "str"
                return None
        # неизвестни повиквания — не знаем типа
        return None
    return None


def _is_core_module(file_path: str | None) -> bool:
    """Проверява дали файлът е core модул.

    Args:
        file_path: Път до файла

    Returns:
        True ако е core модул, False иначе
    """
    if not file_path:
        return False

    # Нормализирай пътя
    normalized_path = file_path.replace("\\", "/")

    # Проверка за core/ или std/ директория (работи за относителни и абсолютни пътища)
    if "/core/" in normalized_path or normalized_path.startswith("core/"):
        return True

    if "/std/" in normalized_path or normalized_path.startswith("std/"):
        return True

    return False


def typecheck_v3(
    prog: Program,
    strict_mode: bool = False,
    file_path: str | None = None,
    use_bulgarian: bool = True,
) -> list[TypecheckError]:
    """Типова проверка v3 с подобрени съобщения и позиционни данни.

    Args:
        prog: AST програма за проверка
        strict_mode: Строг режим за проверка (ако None, автоматично за core модули)
        file_path: Път до файла (за грешки)
        use_bulgarian: Използвай български имена на типове и съобщения

    Returns:
        Списък от TypecheckError обекти
    """
    # Автоматично strict режим за core модули
    if strict_mode is None or (strict_mode is False and _is_core_module(file_path)):
        strict_mode = True

    errors: list[TypecheckError] = []
    unifier = TypeUnifier()  # Унификатор за типове

    # Инференцираме типове на функции с новата логика
    function_signatures, function_diagnostics = infer_function_types(
        prog, strict_mode=strict_mode, file_path=file_path, use_bulgarian=use_bulgarian
    )

    # Конвертираме function diagnostics към TypecheckError за обратна съвместимост
    for diag in function_diagnostics:
        errors.append(
            TypecheckError(
                message=diag.message,
                file_path=diag.file_path,
                line=diag.line,
                column=diag.column,
                error_type=diag.code or "TYPE_ERROR",
                suggestion=diag.suggestion,
            )
        )

    def check_expr(e: Expr, context: str = ""):
        """Проверява израз за типови грешки."""
        _ = context  # Намеренно unused за бъдеща употреба
        # Extract function name from func Expr (Name or AttributeAccess)
        func_name = None
        if isinstance(e, Call):
            if isinstance(e.func, Name):
                func_name = e.func.id
            elif isinstance(e.func, AttributeAccess):
                # For attribute access, we can't easily get the function name
                # Skip type checking for now
                func_name = None
            elif isinstance(e.func, str):
                # Backward compatibility: support str func for now
                func_name = e.func

        if isinstance(e, Call) and func_name and func_name.startswith("__binop__"):
            t1 = _infer_type(e.args[0], strict_mode, use_bulgarian, unifier)
            t2 = _infer_type(e.args[1], strict_mode, use_bulgarian, unifier)

            # Унифицирай типовете
            if t1 is not None and t2 is not None:
                unified = unifier.unify(t1, t2)
                if unified is None:
                    # Несъвместими типове
                    # Извличане на оператор от функционното име
                    op = func_name.replace("__binop__", "").replace("_", " ")

                    # Нормализиране на типовете към български
                    t1_bg = format_type(t1, use_bulgarian)
                    t2_bg = format_type(t2, use_bulgarian)

                    if not strict_mode:
                        suggestion = "Използвайте --strict-types за по-строги проверки"
                    elif t1_bg in ("реално", "цяло") and t2_bg == "низ":
                        suggestion = (
                            f"Преобразувайте числото към текст: КъмНиз({e.args[0]})"
                        )
                    elif t1_bg == "низ" and t2_bg in ("реално", "цяло"):
                        suggestion = (
                            f"Преобразувайте текста към число: Реално({e.args[1]})"
                        )
                    elif t1_bg == "цяло" and t2_bg == "реално":
                        suggestion = f"Преобразувайте цялото число към реално: Реално({e.args[0]})"
                    elif t1_bg == "реално" and t2_bg == "цяло":
                        suggestion = (
                            f"Преобразувайте реалното число към цяло: Цяло({e.args[1]})"
                        )
                    else:
                        suggestion = None

                    error = TypecheckError(
                        message=f"Несъвместими типове за оператор '{op}': {t1_bg} vs {t2_bg}",
                        file_path=file_path,
                        line=getattr(e, 'line', None),
                        column=getattr(e, 'col', None),
                        error_type="TYPE_MISMATCH" if strict_mode else "TYPE_WARNING",
                        suggestion=suggestion,
                    )
                    errors.append(error)

        # Проверка за undefined variables (бъдещо разширение)
        if isinstance(e, Call):
            # Extract function name from func Expr (Name or AttributeAccess)
            func_name = None
            if isinstance(e.func, Name):
                func_name = e.func.id
            elif isinstance(e.func, AttributeAccess):
                # For attribute access, skip undefined variable check for now
                func_name = None
            elif isinstance(e.func, str):
                # Backward compatibility: support str func for now
                func_name = e.func

            if (
                func_name
                and func_name not in ["print", "покажи", "печат"]
                and not func_name.startswith("__")
            ):
                if strict_mode:
                    error = TypecheckError(
                        message=f"Неразпозната функция: '{func_name}'",
                        file_path=file_path,
                        line=getattr(e, 'line', None),
                        column=getattr(e, 'col', None),
                        error_type="UNDEFINED_FUNCTION",
                        suggestion="Декларирайте функцията или проверете правописа",
                    )
                    errors.append(error)

    # Проверяване на всички statements
    for i, st in enumerate(getattr(prog, "body", []) or []):
        context = f"statement {i+1}"

        if isinstance(st, Assign):
            check_expr(st.value, context)
            # Проверка за типова анотация
            if hasattr(st, 'type_annotation') and st.type_annotation:
                expected_type_str = st.type_annotation.type_name
                expected_type = parse_generic_type(expected_type_str)
                actual_type = _infer_type(
                    st.value, strict_mode, use_bulgarian=True, unifier=unifier
                )

                # Унифицирай очаквания и действителен тип
                if actual_type is not None:
                    unified = unifier.unify(expected_type, actual_type)
                    if unified is None:

                        # Несъвместими типове - създай грешка
                        expected_bg = format_type(expected_type, use_bulgarian)
                        actual_bg = format_type(actual_type, use_bulgarian)

                        # Проверка за съвместимост (цяло <-> реално)
                        expected_internal = (
                            bulgarian_to_internal(expected_bg)
                            if isinstance(expected_type, str)
                            else str(expected_type)
                        )
                        actual_internal = (
                            bulgarian_to_internal(actual_bg)
                            if isinstance(actual_type, str)
                            else str(actual_type)
                        )

                        if expected_internal in (
                            "int",
                            "float",
                            "number",
                        ) and actual_internal in ("int", "float", "number"):
                            # Числени типове са съвместими в permissive режим
                            if strict_mode:
                                suggestion = f"Преобразувайте към {expected_bg}: {expected_bg}({st.value})"
                                error = TypecheckError(
                                    message=f"Типова несъвместимост: очаквах {expected_bg}, получих {actual_bg}",
                                    file_path=file_path,
                                    line=getattr(st, 'line', None),
                                    column=getattr(st, 'col', None),
                                    error_type="TYPE_MISMATCH",
                                    suggestion=suggestion,
                                )
                                errors.append(error)
                        else:
                            # Несъвместими типове
                            suggestion = f"Преобразувайте към {expected_bg} или променете типовата анотация на {actual_bg}"
                            error = TypecheckError(
                                message=f"Типова несъвместимост: очаквах {expected_bg}, получих {actual_bg}",
                                file_path=file_path,
                                line=getattr(st, 'line', None),
                                column=getattr(st, 'col', None),
                                error_type="TYPE_MISMATCH",
                                suggestion=suggestion,
                            )
                            errors.append(error)
        elif isinstance(st, ExprStmt):
            check_expr(st.expr, context)

    return errors


def typecheck_v3_diagnostics(
    prog: Program,
    strict_mode: bool = False,
    file_path: str | None = None,
    use_bulgarian: bool = True,
) -> List[Diagnostic]:
    """Типова проверка v3 която връща Diagnostic обекти.

    Args:
        prog: AST програма за проверка
        strict_mode: Строг режим за проверка
        file_path: Път до файла (за грешки)
        use_bulgarian: Използвай български имена на типове и съобщения

    Returns:
        Списък от Diagnostic обекти
    """
    errors = typecheck_v3(
        prog, strict_mode=strict_mode, file_path=file_path, use_bulgarian=use_bulgarian
    )
    return convert_to_diagnostics(errors)


def format_typecheck_errors(errors: list[TypecheckError]) -> str:
    """Форматира списък от грешки за показване на потребителя.

    Подобрено форматиране с:
    - Цветно кодиране (ако е налично)
    - Групиране по тип на грешка
    - Подобрени съобщения за новите типове (записи, alias-и, generics)
    """
    if not errors:
        return ""

    result = []
    warnings = [e for e in errors if e.error_type == "TYPE_WARNING"]
    real_errors = [e for e in errors if e.error_type != "TYPE_WARNING"]

    # Групиране на грешките по тип
    error_groups: dict[str, list[TypecheckError]] = {}
    for error in real_errors:
        error_type = error.error_type
        if error_type not in error_groups:
            error_groups[error_type] = []
        error_groups[error_type].append(error)

    if real_errors:
        result.append("🚨 Типови грешки:")
        for error_type, group_errors in error_groups.items():
            # Добавяне на кратко описание на типа грешка
            type_descriptions = {
                "TYPE_MISMATCH": "Несъвместими типове",
                "TYPE_INFERENCE_FAILED": "Не може да се инференцира тип",
                "UNDEFINED_FUNCTION": "Недефинирана функция",
                "TYPE_ERROR": "Типова грешка",
            }
            description = type_descriptions.get(error_type, error_type)
            if len(group_errors) > 1:
                result.append(f"\n  {description} ({len(group_errors)} случая):")
            else:
                result.append(f"\n  {description}:")

            for error in group_errors:
                formatted = error.format()
                # Подобряване на форматирането за новите типове
                if "списък<" in formatted or "речник<" in formatted:
                    # Подчертаване на generic типове
                    formatted = formatted.replace("списък<", "списък<").replace(
                        "речник<", "речник<"
                    )
                result.append(f"    {formatted}")

    if warnings:
        result.append("\n⚠️  Предупреждения:")
        for warning in warnings:
            result.append(f"  {warning.format()}")

    return "\n".join(result)
