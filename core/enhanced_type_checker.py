"""
Подобрен тип проверяващ с интеграция на TypeSystem
==================================================

Този модул предоставя подобрени статични проверки за коректност на типовете,
използвайки централизирана типова система.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from .syntax.ast import Assign, Call, Expr, ExprStmt, Name, Program
from .typecheck_v3 import TypecheckError, _infer_type
from .type_system import TypeSystem, get_type_system, TypeDefinition
from .type_unification import TypeUnifier, Type, GenericType, format_type
from .diagnostics import Diagnostic, DiagnosticCategory, DiagnosticSeverity, convert_to_diagnostics

# Глобална настройка за строг режим на типизация
# За release/3.0 използваме lenient режим (False)
# В бъдеще може да се активира strict режим (True)
STRICT_TYPES = False  # Lenient режим - не спира компилацията при липса на типова инференция


@dataclass
class TypeContext:
    """Контекст за типова проверка."""
    variables: Dict[str, Type]  # Променливи и техните типове
    functions: Dict[str, Type]  # Функции и техните типове
    current_scope: int  # Текущ scope level
    type_system: TypeSystem  # Типова система


class EnhancedTypeChecker:
    """Подобрен тип проверяващ с интеграция на TypeSystem."""
    
    def __init__(self, type_system: Optional[TypeSystem] = None, strict: bool = True):
        """Инициализира подобрен тип проверяващ.
        
        Args:
            type_system: Типова система (ако None, използва глобалната)
            strict: Строг режим за проверка
        """
        self.type_system = type_system or get_type_system()
        self.strict = strict
        self.errors: List[TypecheckError] = []
        self.unifier = TypeUnifier()
        self.context = TypeContext(
            variables={},
            functions={},
            current_scope=0,
            type_system=self.type_system
        )
    
    def check_program(self, prog: Program, file_path: Optional[str] = None) -> List[TypecheckError]:
        """Проверява програмата за типови грешки.
        
        Args:
            prog: AST програма
            file_path: Път до файла (за грешки)
            
        Returns:
            Списък от типови грешки
        """
        self.errors = []
        self.context = TypeContext(
            variables={},
            functions={},
            current_scope=0,
            type_system=self.type_system
        )
        
        # Проверка на всички statements
        for stmt in getattr(prog, "body", []) or []:
            self._check_stmt(stmt, file_path)
        
        return self.errors
    
    def check_program_diagnostics(self, prog: Program, file_path: Optional[str] = None) -> List[Diagnostic]:
        """Проверява програмата за типови грешки и връща Diagnostic обекти.
        
        Args:
            prog: AST програма
            file_path: Път до файла (за грешки)
            
        Returns:
            Списък от Diagnostic обекти
        """
        errors = self.check_program(prog, file_path)
        return convert_to_diagnostics(errors)
    
    def _check_stmt(self, stmt, file_path: Optional[str] = None):
        """Проверява statement за типови грешки."""
        if isinstance(stmt, Assign):
            self._check_assign(stmt, file_path)
        elif isinstance(stmt, ExprStmt):
            self._check_expr(stmt.expr, file_path)
        # TODO: Добави проверка за други statement типове
    
    def _check_assign(self, assign: Assign, file_path: Optional[str] = None):
        """Проверява присвояване за типови грешки."""
        # Инференс на типа на стойността
        value_type = _infer_type(
            assign.value,
            self.strict,
            use_bulgarian=True,
            unifier=self.unifier
        )
        
        if value_type is None:
            # Lenient режим: използвай fallback към "обект" тип
            if STRICT_TYPES and self.strict:
                self._error(
                    f"Не може да се инференцира тип на израз",
                    file_path,
                    getattr(assign, 'line', None),
                    getattr(assign, 'col', None),
                    "TYPE_INFERENCE_FAILED"
                )
                return
            # Fallback към "обект" тип в lenient режим
            value_type = "обект"
        
        # Проверка за типова анотация
        if hasattr(assign, 'target') and hasattr(assign.target, 'id'):
            var_name = assign.target.id
            
            if hasattr(assign, 'type_annotation') and assign.type_annotation:
                # Има типова анотация - провери съвместимост
                expected_type_str = assign.type_annotation.type_name
                expected_type = self._parse_type(expected_type_str)
                
                # Проверка за съвместимост
                if not self.type_system.can_assign(expected_type, value_type):
                    expected_bg = format_type(expected_type, True)
                    actual_bg = format_type(value_type, True)
                    
                    suggestion = f"Преобразувайте към {expected_bg} или променете типовата анотация"
                    
                    self._error(
                        f"Типова несъвместимост: очаквах {expected_bg}, получих {actual_bg}",
                        file_path,
                        getattr(assign, 'line', None),
                        getattr(assign, 'col', None),
                        "TYPE_MISMATCH",
                        suggestion
                    )
                else:
                    # Запази типа на променливата
                    self.context.variables[var_name] = expected_type
            else:
                # Няма типова анотация - използвай инференцирания тип
                self.context.variables[var_name] = value_type
    
    def _check_expr(self, expr: Expr, file_path: Optional[str] = None):
        """Проверява израз за типови грешки."""
        # Инференс на типа
        expr_type = _infer_type(
            expr,
            self.strict,
            use_bulgarian=True,
            unifier=self.unifier
        )
        
        # Проверка за binary операции
        if isinstance(expr, Call):
            self._check_call(expr, file_path)
    
    def _check_call(self, call: Call, file_path: Optional[str] = None):
        """Проверява извикване на функция за типови грешки."""
        # Извличане на име на функция
        func_name = None
        if isinstance(call.func, Name):
            func_name = call.func.id
        elif isinstance(call.func, str):
            func_name = call.func
        
        if not func_name:
            return
        
        # Проверка за binary операции
        if func_name.startswith("__binop__"):
            if len(call.args) != 2:
                self._error(
                    f"Бинарен оператор изисква 2 аргумента, получих {len(call.args)}",
                    file_path,
                    getattr(call, 'line', None),
                    getattr(call, 'col', None),
                    "TYPE_ERROR"
                )
                return
            
            arg1_type = _infer_type(call.args[0], self.strict, True, self.unifier)
            arg2_type = _infer_type(call.args[1], self.strict, True, self.unifier)
            
            if arg1_type is None or arg2_type is None:
                # Lenient режим: използвай fallback към "обект" тип
                if STRICT_TYPES and self.strict:
                    self._error(
                        "Не може да се инференцира тип на аргументи",
                        file_path,
                        getattr(call, 'line', None),
                        getattr(call, 'col', None),
                        "TYPE_INFERENCE_FAILED"
                    )
                    return
                # Fallback към "обект" тип в lenient режим
                if arg1_type is None:
                    arg1_type = "обект"
                if arg2_type is None:
                    arg2_type = "обект"
            
            # Унифициране на типовете
            unified = self.unifier.unify(arg1_type, arg2_type)
            if unified is None:
                # Несъвместими типове
                op = func_name.replace("__binop__", "").replace("_", " ")
                arg1_bg = format_type(arg1_type, True)
                arg2_bg = format_type(arg2_type, True)
                
                suggestion = self._suggest_type_conversion(arg1_type, arg2_type, op)
                
                self._error(
                    f"Несъвместими типове за оператор '{op}': {arg1_bg} vs {arg2_bg}",
                    file_path,
                    getattr(call, 'line', None),
                    getattr(call, 'col', None),
                    "TYPE_MISMATCH",
                    suggestion
                )
    
    def _suggest_type_conversion(self, t1: Type, t2: Type, op: str) -> Optional[str]:
        """Генерира предложение за конвертиране на типове."""
        t1_bg = format_type(t1, True)
        t2_bg = format_type(t2, True)
        
        # Числени типове
        if t1_bg in ("реално", "цяло") and t2_bg == "низ":
            return f"Преобразувайте числото към текст: низ({t1_bg})"
        elif t1_bg == "низ" and t2_bg in ("реално", "цяло"):
            return f"Преобразувайте текста към число: реално({t2_bg})"
        elif t1_bg == "цяло" and t2_bg == "реално":
            return f"Преобразувайте цялото число към реално: реално({t1_bg})"
        elif t1_bg == "реално" and t2_bg == "цяло":
            return f"Преобразувайте реалното число към цяло: цяло({t2_bg})"
        
        return None
    
    def _parse_type(self, type_str: str) -> Type:
        """Парсва тип от низ."""
        from .type_unification import parse_generic_type
        return parse_generic_type(type_str)
    
    def _error(
        self,
        message: str,
        file_path: Optional[str],
        line: Optional[int],
        column: Optional[int],
        error_type: str = "TYPE_ERROR",
        suggestion: Optional[str] = None
    ):
        """Добавя грешка."""
        self.errors.append(TypecheckError(
            message=message,
            file_path=file_path,
            line=line,
            column=column,
            error_type=error_type,
            suggestion=suggestion
        ))

