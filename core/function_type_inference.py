"""
Function Type Inference
========================

Подобрена логика за инференция на типове при функции:
- Инференция на return type от return statements
- Инференция на типове на параметри от употреба
- Обработка на вложени функции
- Обработка на функции връщащи функции/closures
- Обработка на смесени типове

Стратегия: "Python 1.0 стил със силна типизация"
- Декларативни типове по подразбиране (когато са налични)
- По-силен inference с ограничения (когато типовете не са декларирани)
"""

from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass

from .syntax.ast import (
    Program,
    Stmt,
    Expr,
    Function,
    Return,
    Call,
    Name,
    Assign,
    Number,
    String,
    ListExpr,
    DictExpr,
    Parameter,
)
from .type_unification import TypeUnifier, GenericType, format_type
from .diagnostics import Diagnostic, DiagnosticCategory, DiagnosticSeverity


@dataclass
class FunctionSignature:
    """Сигнатура на функция с типове на параметри и return type."""

    name: str
    param_types: List[Optional[str]]  # Типове на параметрите (None = неизвестен)
    return_type: Optional[str] = None  # Return type (None = неизвестен)
    has_return_annotation: bool = False  # Дали има return type annotation
    inferred_return_type: Optional[str] = None  # Инференциран return type

    def __str__(self) -> str:
        """Форматира сигнатурата като низ."""
        params_str = ", ".join(f"{t or '?'}" for t in self.param_types)
        return_type_str = self.return_type or self.inferred_return_type or "?"
        return f"{self.name}({params_str}) -> {return_type_str}"


class FunctionTypeInferencer:
    """Инференция на типове за функции."""

    def __init__(self, strict_mode: bool = False, use_bulgarian: bool = True):
        """Инициализира function type inferencer.

        Args:
            strict_mode: Строг режим (задължителни типове)
            use_bulgarian: Използвай български имена на типове
        """
        self.strict_mode = strict_mode
        self.use_bulgarian = use_bulgarian
        self.unifier = TypeUnifier()
        self.function_signatures: Dict[str, FunctionSignature] = {}
        self.diagnostics: List[Diagnostic] = []

    def infer_function_signature(
        self,
        func: Function,
        file_path: Optional[str] = None,
        parent_params: Optional[Dict[str, str]] = None,
    ) -> FunctionSignature:
        """Инференцира сигнатура на функция.

        Args:
            func: Function AST node
            file_path: Път до файла (за грешки)
            parent_params: Типове на параметрите на родителската функция (за closures)

        Returns:
            FunctionSignature с инференцираните типове
        """
        # Извличаме типовете на параметрите от annotations
        param_types = []
        for param in func.params:
            if param.type_annotation:
                param_types.append(param.type_annotation.type_name)
            else:
                # Няма annotation - опитваме се да инференцираме от употреба
                # За сега оставяме None (неизвестен)
                param_types.append(None)  # type: ignore[arg-type]

        # Извличаме return type от annotation
        return_type = None
        has_return_annotation = False
        if func.return_type:
            return_type = func.return_type.type_name
            has_return_annotation = True

        # Създаваме dictionary от параметри -> типове за контекст
        # Включваме и параметрите на родителската функция (за closures)
        param_types_dict = {}
        if parent_params:
            param_types_dict.update(parent_params)

        for i, param in enumerate(func.params):
            if param.type_annotation:
                param_types_dict[param.name] = param.type_annotation.type_name
            elif i < len(param_types):
                # Използваме инференцирания тип ако има такъв
                if param_types[i]:
                    param_types_dict[param.name] = param_types[i]

        # Инференцираме return type от return statements с контекст
        inferred_return_type = self._infer_return_type(func.body, param_types_dict)

        # Проверка дали функцията връща друга функция (closure)
        if inferred_return_type is None:
            # Проверяваме дали има return statement с име на функция
            for stmt in func.body:
                if isinstance(stmt, Return) and stmt.value:
                    if isinstance(stmt.value, Name):
                        # Ако връща име на функция, опитваме се да намерим нейната сигнатура
                        func_name = stmt.value.id
                        # Проверяваме дали е вложена функция в същото тяло
                        for body_stmt in func.body:
                            if (
                                isinstance(body_stmt, Function)
                                and body_stmt.name == func_name
                            ):
                                # Намерихме вложена функция - инференцираме нейната сигнатура
                                nested_sig = self.infer_function_signature(
                                    body_stmt, file_path, param_types_dict
                                )
                                # Return type е функция - за сега връщаме "обект" или None
                                # В бъдеще може да се поддържа function type
                                inferred_return_type = (
                                    "обект" if self.use_bulgarian else "object"
                                )
                                break

        signature = FunctionSignature(
            name=func.name,
            param_types=param_types,  # type: ignore[arg-type]
            return_type=return_type,
            has_return_annotation=has_return_annotation,
            inferred_return_type=inferred_return_type,
        )

        # Проверка за несъвместимост между деклариран и инференциран return type
        if has_return_annotation and inferred_return_type:
            if return_type != inferred_return_type:
                # Генерираме Diagnostic грешка
                self._add_type_error(
                    f"Return type несъвместимост: деклариран '{return_type}', "
                    f"инференциран '{inferred_return_type}'",
                    file_path,
                    func.line,
                    func.col,
                    "RETURN_TYPE_MISMATCH",
                    f"Променете return type на '{inferred_return_type}' или коригирайте return statements",
                )

        # Запазваме сигнатурата
        self.function_signatures[func.name] = signature

        return signature

    def _infer_return_type(
        self, body: List[Stmt], param_types: Dict[str, str]
    ) -> Optional[str]:
        """Инференцира return type от тялото на функцията.

        Args:
            body: Тяло на функцията (списък от statements)
            param_types: Dictionary от име на параметър -> тип (за контекст)

        Returns:
            Инференциран return type или None
        """
        return_types: List[str] = []

        def infer_with_context(expr: Expr) -> Optional[str]:
            """Инференцира тип на израз с контекст от параметрите."""
            # Ако е Name и е параметър, използваме неговия тип
            if isinstance(expr, Name) and expr.id in param_types:
                return param_types[expr.id]

            # Иначе използваме стандартната логика (lazy import за да избегнем circular import)
            from .typecheck_v3 import _infer_type

            return _infer_type(expr, self.strict_mode, self.use_bulgarian, self.unifier)  # type: ignore[return-value]

        def find_returns(stmts: List[Stmt]) -> None:
            """Рекурсивно намира всички return statements."""
            for stmt in stmts:
                if isinstance(stmt, Return):
                    if stmt.value:
                        # Инференцираме типа на return value с контекст
                        return_type = self._infer_expr_type_with_context(
                            stmt.value, param_types
                        )
                        if return_type:
                            # Конвертираме GenericType към низ ако е необходимо
                            if isinstance(return_type, GenericType):
                                return_types.append(
                                    format_type(return_type, self.use_bulgarian)
                                )
                            else:
                                return_types.append(return_type)
                    else:
                        # Return без стойност = void
                        return_types.append("нищо" if self.use_bulgarian else "void")
                elif isinstance(stmt, Function):
                    # Пропускаме вложени функции
                    pass
                elif hasattr(stmt, 'body') and isinstance(stmt.body, list):
                    # Рекурсивно обработваме вложени statements (if, while, for)
                    find_returns(stmt.body)

        find_returns(body)

        # Ако няма return statements, функцията връща None (void)
        if not return_types:
            return None  # Не връщаме "нищо" по подразбиране - може да няма return statement

        # Унифицираме всички return типове
        if len(return_types) == 1:
            return return_types[0]

        # Множество return типове - опитваме се да ги унифицираме
        unified_type = return_types[0]
        for rt in return_types[1:]:
            unified = self.unifier.unify(unified_type, rt)
            if unified:
                unified_type = unified  # type: ignore[assignment]
            else:
                # Несъвместими типове - връщаме None или "обект"
                if self.strict_mode:
                    return None  # Не можем да инференцираме
                else:
                    return "обект" if self.use_bulgarian else "object"

        return unified_type

    def _infer_expr_type_with_context(
        self, expr: Expr, param_types: Dict[str, str]
    ) -> Optional[str]:
        """Инференцира тип на израз с контекст от параметрите.

        Args:
            expr: Expression за инференция
            param_types: Dictionary от име на параметър -> тип

        Returns:
            Инференциран тип или None
        """
        # Ако е Name и е параметър, използваме неговия тип
        if isinstance(expr, Name) and expr.id in param_types:
            return param_types[expr.id]

        # Ако е Call с binary операция
        if isinstance(expr, Call) and isinstance(expr.func, Name):
            func_name = expr.func.id
            if func_name.startswith("__binop__"):
                # Инференцираме типовете на аргументите с контекст
                ta = (
                    self._infer_expr_type_with_context(expr.args[0], param_types)
                    if len(expr.args) > 0
                    else None
                )
                tb = (
                    self._infer_expr_type_with_context(expr.args[1], param_types)
                    if len(expr.args) > 1
                    else None
                )

                if ta and tb:
                    # Ако типовете са еднакви, връщаме същия тип
                    if ta == tb:
                        return ta

                    # Унифицираме типовете
                    unified = self.unifier.unify(ta, tb)
                    if unified:
                        return unified  # type: ignore[return-value]

                    # За числени операции - проверяваме дали и двата са числени
                    numeric_types = {"цяло", "реално", "int", "float", "number"}
                    if ta in numeric_types and tb in numeric_types:
                        # Ако единият е реално, резултатът е реално
                        if ta == "реално" or tb == "реално":
                            return "реално" if self.use_bulgarian else "float"
                        # Иначе резултатът е цяло (ако и двата са цяло)
                        if ta == "цяло" and tb == "цяло":
                            return "цяло" if self.use_bulgarian else "int"
                        # Fallback към реално за други числени комбинации
                        return "реално" if self.use_bulgarian else "float"

                    # За низови операции
                    if ta == "низ" or tb == "низ":
                        return "низ" if self.use_bulgarian else "str"

                    # За смесени типове в strict режим - грешка
                    if self.strict_mode:
                        return None  # Не можем да инференцираме
                    else:
                        # В permissive режим връщаме "обект"
                        return "обект" if self.use_bulgarian else "object"

        # Fallback към стандартната логика (lazy import за да избегнем circular import)
        from .typecheck_v3 import _infer_type

        return _infer_type(expr, self.strict_mode, self.use_bulgarian, self.unifier)  # type: ignore[return-value]

    def infer_call_return_type(
        self, call: Call, file_path: Optional[str] = None
    ) -> Optional[str]:
        """Инференцира return type на извикване на функция.

        Args:
            call: Call AST node
            file_path: Път до файла (за грешки)

        Returns:
            Return type на функцията или None
        """
        # Извличаме името на функцията
        func_name = None
        if isinstance(call.func, Name):
            func_name = call.func.id
        elif isinstance(call.func, str):
            func_name = call.func

        if not func_name:
            return None

        # Проверяваме дали имаме сигнатура за тази функция
        if func_name in self.function_signatures:
            signature = self.function_signatures[func_name]
            return signature.return_type or signature.inferred_return_type

        # Неизвестна функция - връщаме None
        return None

    def check_function_call(
        self, call: Call, file_path: Optional[str] = None
    ) -> List[Diagnostic]:
        """Проверява извикване на функция за типови грешки.

        Args:
            call: Call AST node
            file_path: Път до файла (за грешки)

        Returns:
            Списък от Diagnostic обекти
        """
        diagnostics: List[Diagnostic] = []

        # Извличаме името на функцията
        func_name = None
        if isinstance(call.func, Name):
            func_name = call.func.id
        elif isinstance(call.func, str):
            func_name = call.func

        if not func_name or func_name not in self.function_signatures:
            # Неизвестна функция - не можем да проверим
            return diagnostics

        signature = self.function_signatures[func_name]

        # Проверка на броя аргументи
        if len(call.args) != len(signature.param_types):
            self._add_type_error(
                f"Неправилен брой аргументи за '{func_name}': "
                f"очаквани {len(signature.param_types)}, получени {len(call.args)}",
                file_path,
                call.line if hasattr(call, 'line') else None,
                call.col if hasattr(call, 'col') else None,
                "ARGUMENT_COUNT_MISMATCH",
            )
            return self.diagnostics

        # Проверка на типовете на аргументите
        for i, (arg, expected_type) in enumerate(zip(call.args, signature.param_types)):
            if expected_type is None:
                # Няма деклариран тип - пропускаме проверката
                continue

            # Инференцираме типа на аргумента (lazy import за да избегнем circular import)
            from .typecheck_v3 import _infer_type

            arg_type = _infer_type(
                arg, self.strict_mode, self.use_bulgarian, self.unifier
            )

            if arg_type and expected_type:
                # Конвертираме към низ ако е необходимо
                if isinstance(arg_type, GenericType):
                    arg_type_str = format_type(arg_type, self.use_bulgarian)
                else:
                    arg_type_str = arg_type

                # Проверка за съвместимост
                if arg_type_str != expected_type:
                    # Опитваме се да унифицираме
                    unified = self.unifier.unify(arg_type_str, expected_type)
                    if not unified:
                        # Несъвместими типове
                        self._add_type_error(
                            f"Типова несъвместимост за аргумент {i+1} на '{func_name}': "
                            f"очакван '{expected_type}', получен '{arg_type_str}'",
                            file_path,
                            arg.line if hasattr(arg, 'line') else None,
                            arg.col if hasattr(arg, 'col') else None,
                            "ARGUMENT_TYPE_MISMATCH",
                            f"Преобразувайте към '{expected_type}' или променете типа на параметъра",
                        )

        return self.diagnostics

    def _add_type_error(
        self,
        message: str,
        file_path: Optional[str],
        line: Optional[int],
        column: Optional[int],
        code: str,
        suggestion: Optional[str] = None,
    ) -> None:
        """Добавя типова грешка като Diagnostic.

        Args:
            message: Съобщение за грешката
            file_path: Път до файла
            line: Номер на ред
            column: Номер на колона
            code: Код на грешката
            suggestion: Препоръка за поправка
        """
        diagnostic = Diagnostic(
            message=message,
            category=DiagnosticCategory.TYPE,
            severity=DiagnosticSeverity.ERROR,
            file_path=file_path,
            line=line,
            column=column,
            code=code,
            suggestion=suggestion,
        )
        self.diagnostics.append(diagnostic)

    def get_diagnostics(self) -> List[Diagnostic]:
        """Връща списък от диагностики.

        Returns:
            Списък от Diagnostic обекти
        """
        return self.diagnostics.copy()

    def clear_diagnostics(self) -> None:
        """Изчиства диагностиките."""
        self.diagnostics.clear()


def infer_function_types(
    prog: Program,
    strict_mode: bool = False,
    file_path: Optional[str] = None,
    use_bulgarian: bool = True,
) -> Tuple[Dict[str, FunctionSignature], List[Diagnostic]]:
    """Инференцира типове за всички функции в програмата.

    Args:
        prog: AST програма
        strict_mode: Строг режим
        file_path: Път до файла
        use_bulgarian: Използвай български имена на типове

    Returns:
        Tuple от (function signatures dict, diagnostics list)
    """
    inferencer = FunctionTypeInferencer(
        strict_mode=strict_mode, use_bulgarian=use_bulgarian
    )

    # Първо обхождаме всички функции и инференцираме техните сигнатури
    def process_functions(
        stmts: List[Stmt], parent_params: Optional[Dict[str, str]] = None
    ) -> None:
        """Рекурсивно обработва функции в statements."""
        for stmt in stmts:
            if isinstance(stmt, Function):
                # Инференцираме сигнатурата с контекст от родителската функция
                signature = inferencer.infer_function_signature(
                    stmt, file_path, parent_params
                )
                # Създаваме dictionary от параметри за вложените функции
                nested_params = {}
                if parent_params:
                    nested_params.update(parent_params)
                for i, param in enumerate(stmt.params):
                    if param.type_annotation:
                        nested_params[param.name] = param.type_annotation.type_name
                    elif i < len(signature.param_types) and signature.param_types[i]:
                        nested_params[param.name] = signature.param_types[i]  # type: ignore[assignment]
                # Обработваме вложени функции рекурсивно с контекст
                process_functions(stmt.body, nested_params)

    process_functions(prog.body)

    # След това проверяваме всички извиквания на функции
    def check_calls(stmts: List[Stmt]) -> None:
        """Рекурсивно проверява извиквания на функции."""
        for stmt in stmts:
            if isinstance(stmt, Function):
                # Проверяваме извикванията в тялото на функцията
                check_calls(stmt.body)
            elif isinstance(stmt, Assign):
                # Проверяваме извикванията в присвояванията
                if isinstance(stmt.value, Call):
                    inferencer.check_function_call(stmt.value, file_path)
            elif isinstance(stmt, Expr):
                # Проверяваме извикванията в изразите
                if isinstance(stmt, Call):  # type: ignore[unreachable]
                    inferencer.check_function_call(stmt, file_path)  # type: ignore[unreachable]

    check_calls(prog.body)

    return inferencer.function_signatures, inferencer.get_diagnostics()
