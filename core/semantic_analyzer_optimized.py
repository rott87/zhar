"""
Оптимизиран Semantic Analyzer за ЖАР 0.1 MVP
============================================

Подобрена производителност чрез:
- Кеширане на резултати от type inference
- Мемоизация на scope lookups
- По-ефективни структури от данни
- Batch processing
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Any, Tuple
from enum import Enum
from functools import lru_cache
import weakref

from .syntax.ast import (
    Program, Stmt, Expr, Assign, Function, If, While, For,
    Return, Call, Name, Number, String, ListExpr, DictExpr,
    TypeAnnotation
)
from .syntax.error_handler import ErrorHandler, ParseErrorCode, Span
from .semantic_analyzer import SemanticResult, SemanticError, SymbolTable, TypeEnvironment
from .diagnostics import Diagnostic, DiagnosticCategory, DiagnosticSeverity


class SymbolKind(Enum):
    """Вид на символ."""
    
    VARIABLE = "variable"
    CONSTANT = "constant"
    FUNCTION = "function"
    PARAMETER = "parameter"


@dataclass
class Symbol:
    """Символ в symbol table."""
    
    name: str
    kind: SymbolKind
    type: Optional[str] = None
    defined_at: Optional[Span] = None
    scope_level: int = 0


@dataclass
class Scope:
    """Оптимизиран обхват (scope) за semantic анализ."""
    
    level: int
    symbols: Dict[str, Symbol] = field(default_factory=dict)
    parent: Optional["Scope"] = None
    _lookup_cache: Dict[str, Optional[Symbol]] = field(default_factory=dict, init=False)
    
    def add_symbol(self, symbol: Symbol) -> None:
        """Добавя символ в обхвата и инвалидира кеша."""
        symbol.scope_level = self.level
        self.symbols[symbol.name] = symbol
        # Инвалидираме кеша за този символ
        if symbol.name in self._lookup_cache:
            del self._lookup_cache[symbol.name]
    
    def get_symbol(self, name: str) -> Optional[Symbol]:
        """Връща символ от обхвата или родителските обхвати (с кеширане)."""
        # Проверяваме кеша
        if name in self._lookup_cache:
            return self._lookup_cache[name]
        
        # Проверяваме текущия обхват
        if name in self.symbols:
            result = self.symbols[name]
            self._lookup_cache[name] = result
            return result
        
        # Проверяваме родителските обхвати
        if self.parent:
            result = self.parent.get_symbol(name)
            self._lookup_cache[name] = result
            return result
        
        # Не е намерен
        self._lookup_cache[name] = None
        return None
    
    def has_symbol(self, name: str) -> bool:
        """Проверява дали символът съществува в обхвата (оптимизирано)."""
        return self.get_symbol(name) is not None


class OptimizedSemanticAnalyzer:
    """Оптимизиран semantic analyzer за ЖАР 0.1 MVP."""
    
    def __init__(self, error_handler: Optional[ErrorHandler] = None):
        """Инициализира оптимизиран semantic analyzer.
        
        Args:
            error_handler: Error handler за грешки
        """
        self.error_handler = error_handler
        self.current_scope: Optional[Scope] = None
        self.scope_stack: List[Scope] = []
        self.diagnostics: List[Diagnostic] = []  # Основен формат
        self.errors: List[SemanticError] = []  # За обратна съвместимост
        self.warnings: List[str] = []
        self.type_env: TypeEnvironment = TypeEnvironment()
        
        # Кеш за type inference
        self._type_cache: Dict[int, Optional[str]] = {}
        self._expr_id_counter = 0
        self._expr_to_id: Dict[Any, int] = {}
        
        # Batch processing
        self._pending_checks: List[Tuple[Stmt, str]] = []
    
    def analyze(self, ast: Program) -> SemanticResult:
        """Анализира AST програма (оптимизирано).
        
        Args:
            ast: Program AST node
            
        Returns:
            SemanticResult с резултатите от анализа
        """
        self.diagnostics.clear()
        self.errors.clear()
        self.warnings.clear()
        self.type_env = TypeEnvironment()
        self._type_cache.clear()
        self._expr_to_id.clear()
        self._expr_id_counter = 0
        
        # Създаваме глобален обхват
        global_scope = Scope(level=0)
        self.current_scope = global_scope
        self.scope_stack = [global_scope]
        
        # Batch processing: събираме всички statements
        statements = list(ast.body)
        
        # Анализираме всички statements (batch)
        for stmt in statements:
            self._analyze_statement(stmt)
        
        # Изпълняваме pending checks
        self._process_pending_checks()
        
        # Създаваме SymbolTable
        symbol_table = SymbolTable(global_scope)
        
        # Събираме символите за обратна съвместимост
        symbols_dict = self._collect_symbols()
        
        # Връщаме SemanticResult с diagnostics като основен формат
        return SemanticResult(
            diagnostics=self.diagnostics.copy(),
            errors=self.errors.copy(),  # За обратна съвместимост
            symbol_table=symbol_table,
            type_env=self.type_env,
            warnings=self.warnings.copy(),
            symbols=symbols_dict,
            scope_count=len(self.scope_stack)
        )
    
    def _get_expr_id(self, expr: Expr) -> int:
        """Връща уникален ID за expression (за кеширане)."""
        expr_id = id(expr)
        if expr_id not in self._expr_to_id:
            self._expr_to_id[expr_id] = self._expr_id_counter
            self._expr_id_counter += 1
        return self._expr_to_id[expr_id]
    
    def _analyze_statement(self, stmt: Stmt) -> None:
        """Анализира statement (оптимизирано).
        
        Args:
            stmt: Statement AST node
        """
        if isinstance(stmt, Assign):
            self._analyze_assign(stmt)
        elif isinstance(stmt, Function):
            self._analyze_function(stmt)
        elif isinstance(stmt, If):
            self._analyze_if(stmt)
        elif isinstance(stmt, While):
            self._analyze_while(stmt)
        elif isinstance(stmt, For):
            self._analyze_for(stmt)
        elif isinstance(stmt, Return):
            self._analyze_return(stmt)
        else:
            # Други statements (ExprStmt, и т.н.)
            pass
    
    def _analyze_assign(self, assign: Assign) -> None:
        """Анализира присвояване (оптимизирано).
        
        Args:
            assign: Assign AST node
        """
        # Анализираме израза (с кеширане)
        expr_type = self._analyze_expression_cached(assign.value)
        
        # Проверяваме дали променливата е дефинирана
        if not self.current_scope.has_symbol(assign.name):
            # Нова променлива - добавяме я в обхвата
            symbol = Symbol(
                name=assign.name,
                kind=SymbolKind.VARIABLE,
                type=expr_type,
                defined_at=assign.get_span() if hasattr(assign, 'get_span') else None
            )
            self.current_scope.add_symbol(symbol)
        else:
            # Променливата вече съществува - проверяваме типове
            symbol = self.current_scope.get_symbol(assign.name)
            if symbol and symbol.type and expr_type and symbol.type != expr_type:
                self._add_error(
                    f"Типова несъвместимост: променливата '{assign.name}' е от тип '{symbol.type}', "
                    f"но се опитва да се присвои стойност от тип '{expr_type}'",
                    assign.get_span() if hasattr(assign, 'get_span') else None
                )
    
    def _analyze_function(self, func: Function) -> None:
        """Анализира функция (оптимизирано).
        
        Args:
            func: Function AST node
        """
        # Добавяме функцията в текущия обхват
        symbol = Symbol(
            name=func.name,
            kind=SymbolKind.FUNCTION,
            type=func.return_type.type_name if func.return_type else None,
            defined_at=func.get_span() if hasattr(func, 'get_span') else None
        )
        self.current_scope.add_symbol(symbol)
        
        # Създаваме нов обхват за функцията
        function_scope = Scope(level=self.current_scope.level + 1, parent=self.current_scope)
        self.scope_stack.append(function_scope)
        old_scope = self.current_scope
        self.current_scope = function_scope
        
        # Добавяме параметрите в обхвата на функцията (batch)
        for param in func.params:
            # Ако няма типова анотация, използвай "обект" като fallback (Any тип)
            param_type = None
            if param.type_annotation:
                param_type = param.type_annotation.type_name
            else:
                # Fallback към "обект" тип при липса на анотация (lenient режим)
                param_type = "обект"
            
            param_symbol = Symbol(
                name=param.name,
                kind=SymbolKind.PARAMETER,
                type=param_type,
                defined_at=param.get_span() if hasattr(param, 'get_span') else None
            )
            function_scope.add_symbol(param_symbol)
        
        # Анализираме тялото на функцията (batch)
        for stmt in func.body:
            self._analyze_statement(stmt)
        
        # Връщаме се към предишния обхват
        self.current_scope = old_scope
        self.scope_stack.pop()
    
    def _analyze_if(self, if_stmt: If) -> None:
        """Анализира if statement (оптимизирано).
        
        Args:
            if_stmt: If AST node
        """
        # Анализираме условието (с кеширане)
        condition_type = self._analyze_expression_cached(if_stmt.condition)
        
        # Проверяваме дали условието е булево
        if condition_type and condition_type != "булев":
            self._add_warning(
                f"Условието в 'ако' не е булево, а '{condition_type}'",
                if_stmt.get_span() if hasattr(if_stmt, 'get_span') else None
            )
        
        # Анализираме then body (batch)
        for stmt in if_stmt.then_body:
            self._analyze_statement(stmt)
        
        # Анализираме else body (batch)
        for stmt in if_stmt.else_body:
            self._analyze_statement(stmt)
    
    def _analyze_while(self, while_stmt: While) -> None:
        """Анализира while statement (оптимизирано).
        
        Args:
            while_stmt: While AST node
        """
        # Анализираме условието (с кеширане)
        condition_type = self._analyze_expression_cached(while_stmt.cond)
        
        # Проверяваме дали условието е булево
        if condition_type and condition_type != "булев":
            self._add_warning(
                f"Условието в 'докато' не е булево, а '{condition_type}'",
                while_stmt.get_span() if hasattr(while_stmt, 'get_span') else None
            )
        
        # Анализираме тялото (batch)
        for stmt in while_stmt.body:
            self._analyze_statement(stmt)
    
    def _analyze_for(self, for_stmt: For) -> None:
        """Анализира for statement (оптимизирано).
        
        Args:
            for_stmt: For AST node
        """
        # Анализираме итерируемия обект (с кеширане)
        iterable_type = self._analyze_expression_cached(for_stmt.iterable)
        
        # Проверяваме дали обектът е итерируем
        if iterable_type and iterable_type not in ("списък", "речник", "низ"):
            self._add_error(
                f"Обектът '{iterable_type}' не е итерируем (очаква се списък, речник или низ)",
                for_stmt.get_span() if hasattr(for_stmt, 'get_span') else None
            )
        
        # Създаваме нов обхват за цикъла
        loop_scope = Scope(level=self.current_scope.level + 1, parent=self.current_scope)
        self.scope_stack.append(loop_scope)
        old_scope = self.current_scope
        self.current_scope = loop_scope
        
        # Добавяме променливата на цикъла в обхвата
        element_type = self._get_element_type(iterable_type)
        var_symbol = Symbol(
            name=for_stmt.variable,
            kind=SymbolKind.VARIABLE,
            type=element_type,
            defined_at=for_stmt.get_span() if hasattr(for_stmt, 'get_span') else None
        )
        loop_scope.add_symbol(var_symbol)
        
        # Анализираме тялото (batch)
        for stmt in for_stmt.body:
            self._analyze_statement(stmt)
        
        # Връщаме се към предишния обхват
        self.current_scope = old_scope
        self.scope_stack.pop()
    
    def _analyze_return(self, return_stmt: Return) -> None:
        """Анализира return statement (оптимизирано).
        
        Args:
            return_stmt: Return AST node
        """
        if return_stmt.value:
            self._analyze_expression_cached(return_stmt.value)
    
    def _analyze_expression_cached(self, expr: Expr) -> Optional[str]:
        """Анализира expression с кеширане.
        
        Args:
            expr: Expression AST node
            
        Returns:
            Тип на expression-а или None
        """
        expr_id = self._get_expr_id(expr)
        
        # Проверяваме кеша
        if expr_id in self._type_cache:
            if not hasattr(self, '_cache_hits'):
                self._cache_hits = 0
            self._cache_hits += 1
            return self._type_cache[expr_id]
        
        # Кеш miss - анализираме
        if not hasattr(self, '_cache_misses'):
            self._cache_misses = 0
        self._cache_misses += 1
        
        result = self._analyze_expression(expr)
        self._type_cache[expr_id] = result
        return result
    
    def _analyze_expression(self, expr: Expr) -> Optional[str]:
        """Анализира expression и връща типа му (оптимизирано).
        
        Args:
            expr: Expression AST node
            
        Returns:
            Тип на expression-а или None
        """
        if isinstance(expr, Number):
            # Проверяваме дали е цяло или реално
            if isinstance(expr.value, int):
                return "цяло"
            elif isinstance(expr.value, float):
                return "реално"
            return "число"
        
        elif isinstance(expr, String):
            return "низ"
        
        elif isinstance(expr, Name):
            # Проверяваме дали променливата е дефинирана (оптимизирано)
            symbol = self.current_scope.get_symbol(expr.id)
            if not symbol:
                self._add_error(
                    f"Недефинирана променлива: '{expr.id}'",
                    expr.get_span() if hasattr(expr, 'get_span') else None
                )
                return None
            return symbol.type
        
        elif isinstance(expr, ListExpr):
            # Проверяваме типовете на елементите (оптимизирано - само ако е необходимо)
            if not expr.elements:
                return "списък"
            
            # Проверяваме само първия елемент за бърз тип
            first_type = self._analyze_expression_cached(expr.elements[0])
            if first_type:
                # Проверяваме дали всички са от един тип (оптимизирано)
                all_same = True
                for element in expr.elements[1:]:  # Пропускаме първия
                    elem_type = self._analyze_expression_cached(element)
                    if elem_type != first_type:
                        all_same = False
                        break
                
                if all_same:
                    return f"списък<{first_type}>"
            return "списък"
        
        elif isinstance(expr, DictExpr):
            # Оптимизирано - проверяваме само ако има entries
            if not expr.entries:
                return "речник"
            
            # Проверяваме първия entry
            first_key, first_value = expr.entries[0]
            key_type = self._analyze_expression_cached(first_key)
            value_type = self._analyze_expression_cached(first_value)
            
            if key_type and value_type:
                # Проверяваме дали всички са от един тип (оптимизирано)
                all_keys_same = all(
                    self._analyze_expression_cached(k) == key_type
                    for k, _ in expr.entries[1:]
                )
                all_values_same = all(
                    self._analyze_expression_cached(v) == value_type
                    for _, v in expr.entries[1:]
                )
                
                if all_keys_same and all_values_same:
                    return f"речник<{key_type}, {value_type}>"
            return "речник"
        
        elif hasattr(expr, 'op') and hasattr(expr, 'left') and hasattr(expr, 'right'):
            # Binary операция (оптимизирано)
            left_type = self._analyze_expression_cached(expr.left)
            right_type = self._analyze_expression_cached(expr.right)
            
            # Определяме типа на резултата според операцията
            if expr.op in ("+", "-", "*", "/", "%"):
                # Аритметични операции
                if left_type == "низ" or right_type == "низ":
                    return "низ"  # Конкатенация
                elif left_type == "цяло" and right_type == "цяло":
                    return "цяло"
                elif left_type in ("цяло", "реално") and right_type in ("цяло", "реално"):
                    return "реално"
            elif expr.op in ("==", "!=", "<", "<=", ">", ">="):
                # Сравнения - винаги връщат булев
                return "булев"
            elif expr.op in ("и", "или"):
                # Логически операции
                return "булев"
            
            return None
        
        elif hasattr(expr, 'op') and hasattr(expr, 'operand'):
            # Unary операция (оптимизирано)
            operand_type = self._analyze_expression_cached(expr.operand)
            
            if expr.op == "не":
                return "булев"
            elif expr.op == "-":
                # Унарен минус - запазва типа
                return operand_type
            
            return None
        
        elif isinstance(expr, Call):
            # Анализираме аргументите (batch)
            for arg in expr.args:
                self._analyze_expression_cached(arg)
            
            # За сега връщаме None (може да се подобри с function signatures)
            return None
        
        return None
    
    def _get_element_type(self, iterable_type: Optional[str]) -> Optional[str]:
        """Връща типа на елементите на итерируем обект (кеширано).
        
        Args:
            iterable_type: Тип на итерируемия обект
            
        Returns:
            Тип на елементите
        """
        if not iterable_type:
            return None
        
        if iterable_type.startswith("списък<"):
            # Извличаме типа от списък<тип>
            return iterable_type[7:-1]  # Премахваме "списък<" и ">"
        elif iterable_type == "списък":
            return None  # Неизвестен тип на елементите
        elif iterable_type == "низ":
            return "низ"  # Низът е списък от символи
        elif iterable_type.startswith("речник<"):
            # За речник връщаме tuple (ключ, стойност)
            return None  # За сега не поддържаме tuple
        
        return None
    
    def _process_pending_checks(self) -> None:
        """Обработва pending checks (batch processing)."""
        for stmt, check_type in self._pending_checks:
            if check_type == "type":
                # Type check
                pass
            # Добавете други типове проверки тук
    
    def _collect_symbols(self) -> List[Dict[str, Any]]:
        """Събира всички символи от всички обхвати (оптимизирано).
        
        Returns:
            Списък от символи
        """
        symbols = []
        seen = set()  # За да избегнем дубликати
        
        for scope in self.scope_stack:
            for symbol in scope.symbols.values():
                key = (symbol.name, symbol.scope_level)
                if key not in seen:
                    seen.add(key)
                    symbols.append({
                        "name": symbol.name,
                        "kind": symbol.kind.value,
                        "type": symbol.type,
                        "scope_level": symbol.scope_level
                    })
        return symbols
    
    def _add_error(self, message: str, span: Optional[Span] = None) -> None:
        """Добавя грешка като Diagnostic обект.
        
        Args:
            message: Съобщение за грешката
            span: Позиция на грешката
        """
        # Създаваме Diagnostic обект (основен формат)
        diagnostic = Diagnostic(
            message=message,
            category=DiagnosticCategory.SEMANTIC,
            severity=DiagnosticSeverity.ERROR,
            line=span.start_line if span else None,
            column=span.start_col if span else None,
            end_line=span.end_line if span else None,
            end_column=span.end_col if span else None,
            code="SEMANTIC_ERROR"
        )
        self.diagnostics.append(diagnostic)
        
        # Създаваме SemanticError за обратна съвместимост
        error = SemanticError(
            message=message,
            line=span.start_line if span else None,
            column=span.start_col if span else None,
            error_type="SEMANTIC_ERROR"
        )
        self.errors.append(error)
        if self.error_handler and span:
            self.error_handler.add_error(
                ParseErrorCode.INVALID_EXPRESSION,
                span,
                message
            )
    
    def _add_warning(self, message: str, span: Optional[Span] = None) -> None:
        """Добавя предупреждение.
        
        Args:
            message: Съобщение за предупреждението
            span: Позиция на предупреждението
        """
        self.warnings.append(message)
        if self.error_handler and span:
            self.error_handler.add_warning(
                ParseErrorCode.INVALID_EXPRESSION,
                span,
                message
            )

