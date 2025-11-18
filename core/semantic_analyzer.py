"""
Semantic Analyzer за ЖАР 0.1 MVP
================================

Пълна semantic проверка за MVP конструкции:
- Проверка на типове
- Проверка на обхвати (scopes)
- Проверка на дефиниции (undeclared variables)
- Type inference
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Any
from enum import Enum

from .syntax.ast import (
    Program, Stmt, Expr, Assign, Function, If, While, For,
    Return, Call, Name, Number, String, ListExpr, DictExpr,
    BinaryOp, UnaryOp, TypeAnnotation
)
from .error_handler import ErrorHandler, ParseErrorCode, Span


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
    """Обхват (scope) за semantic анализ."""
    
    level: int
    symbols: Dict[str, Symbol] = field(default_factory=dict)
    parent: Optional["Scope"] = None
    
    def add_symbol(self, symbol: Symbol) -> None:
        """Добавя символ в обхвата."""
        symbol.scope_level = self.level
        self.symbols[symbol.name] = symbol
    
    def get_symbol(self, name: str) -> Optional[Symbol]:
        """Връща символ от обхвата или родителските обхвати."""
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.get_symbol(name)
        return None
    
    def has_symbol(self, name: str) -> bool:
        """Проверява дали символът съществува в обхвата."""
        return self.get_symbol(name) is not None


class SemanticAnalyzer:
    """Semantic analyzer за ЖАР 0.1 MVP."""
    
    def __init__(self, error_handler: Optional[ErrorHandler] = None):
        """Инициализира semantic analyzer.
        
        Args:
            error_handler: Error handler за грешки
        """
        self.error_handler = error_handler
        self.current_scope: Optional[Scope] = None
        self.scope_stack: List[Scope] = []
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def analyze(self, program: Program) -> Dict[str, Any]:
        """Анализира програма.
        
        Args:
            program: Program AST node
            
        Returns:
            Резултат от анализа (symbols, errors, warnings)
        """
        self.errors.clear()
        self.warnings.clear()
        
        # Създаваме глобален обхват
        global_scope = Scope(level=0)
        self.current_scope = global_scope
        self.scope_stack = [global_scope]
        
        # Анализираме всички statements
        for stmt in program.body:
            self._analyze_statement(stmt)
        
        return {
            "symbols": self._collect_symbols(),
            "errors": self.errors.copy(),
            "warnings": self.warnings.copy(),
            "scope_count": len(self.scope_stack)
        }
    
    def _analyze_statement(self, stmt: Stmt) -> None:
        """Анализира statement.
        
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
        """Анализира присвояване.
        
        Args:
            assign: Assign AST node
        """
        # Анализираме израза
        expr_type = self._analyze_expression(assign.value)
        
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
        """Анализира функция.
        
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
        
        # Добавяме параметрите в обхвата на функцията
        for param in func.params:
            param_symbol = Symbol(
                name=param.name,
                kind=SymbolKind.PARAMETER,
                type=param.type_annotation.type_name if param.type_annotation else None,
                defined_at=param.get_span() if hasattr(param, 'get_span') else None
            )
            function_scope.add_symbol(param_symbol)
        
        # Анализираме тялото на функцията
        for stmt in func.body:
            self._analyze_statement(stmt)
        
        # Връщаме се към предишния обхват
        self.current_scope = old_scope
        self.scope_stack.pop()
    
    def _analyze_if(self, if_stmt: If) -> None:
        """Анализира if statement.
        
        Args:
            if_stmt: If AST node
        """
        # Анализираме условието
        condition_type = self._analyze_expression(if_stmt.condition)
        
        # Проверяваме дали условието е булево
        if condition_type and condition_type != "булев":
            self._add_warning(
                f"Условието в 'ако' не е булево, а '{condition_type}'",
                if_stmt.get_span() if hasattr(if_stmt, 'get_span') else None
            )
        
        # Анализираме then body
        for stmt in if_stmt.then_body:
            self._analyze_statement(stmt)
        
        # Анализираме else body
        for stmt in if_stmt.else_body:
            self._analyze_statement(stmt)
    
    def _analyze_while(self, while_stmt: While) -> None:
        """Анализира while statement.
        
        Args:
            while_stmt: While AST node
        """
        # Анализираме условието
        condition_type = self._analyze_expression(while_stmt.cond)
        
        # Проверяваме дали условието е булево
        if condition_type and condition_type != "булев":
            self._add_warning(
                f"Условието в 'докато' не е булево, а '{condition_type}'",
                while_stmt.get_span() if hasattr(while_stmt, 'get_span') else None
            )
        
        # Анализираме тялото
        for stmt in while_stmt.body:
            self._analyze_statement(stmt)
    
    def _analyze_for(self, for_stmt: For) -> None:
        """Анализира for statement.
        
        Args:
            for_stmt: For AST node
        """
        # Анализираме итерируемия обект
        iterable_type = self._analyze_expression(for_stmt.iterable)
        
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
        # Типът зависи от типа на итерируемия обект
        element_type = self._get_element_type(iterable_type)
        var_symbol = Symbol(
            name=for_stmt.variable,
            kind=SymbolKind.VARIABLE,
            type=element_type,
            defined_at=for_stmt.get_span() if hasattr(for_stmt, 'get_span') else None
        )
        loop_scope.add_symbol(var_symbol)
        
        # Анализираме тялото
        for stmt in for_stmt.body:
            self._analyze_statement(stmt)
        
        # Връщаме се към предишния обхват
        self.current_scope = old_scope
        self.scope_stack.pop()
    
    def _analyze_return(self, return_stmt: Return) -> None:
        """Анализира return statement.
        
        Args:
            return_stmt: Return AST node
        """
        if return_stmt.value:
            self._analyze_expression(return_stmt.value)
    
    def _analyze_expression(self, expr: Expr) -> Optional[str]:
        """Анализира expression и връща типа му.
        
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
            # Проверяваме дали променливата е дефинирана
            symbol = self.current_scope.get_symbol(expr.id)
            if not symbol:
                self._add_error(
                    f"Недефинирана променлива: '{expr.id}'",
                    expr.get_span() if hasattr(expr, 'get_span') else None
                )
                return None
            return symbol.type
        
        elif isinstance(expr, ListExpr):
            # Проверяваме типовете на елементите
            element_types = []
            for element in expr.elements:
                elem_type = self._analyze_expression(element)
                if elem_type:
                    element_types.append(elem_type)
            
            # Ако всички елементи са от един тип, връщаме списък<тип>
            if element_types and all(t == element_types[0] for t in element_types):
                return f"списък<{element_types[0]}>"
            return "списък"
        
        elif isinstance(expr, DictExpr):
            # Проверяваме типовете на ключовете и стойностите
            key_types = []
            value_types = []
            for key, value in expr.entries:
                key_type = self._analyze_expression(key)
                value_type = self._analyze_expression(value)
                if key_type:
                    key_types.append(key_type)
                if value_type:
                    value_types.append(value_type)
            
            # Ако всички ключове и стойности са от един тип
            if key_types and value_types:
                if all(t == key_types[0] for t in key_types) and all(t == value_types[0] for t in value_types):
                    return f"речник<{key_types[0]}, {value_types[0]}>"
            return "речник"
        
        elif isinstance(expr, BinaryOp):
            # Анализираме операндите
            left_type = self._analyze_expression(expr.left) if hasattr(expr, 'left') else None
            right_type = self._analyze_expression(expr.right) if hasattr(expr, 'right') else None
            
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
        
        elif isinstance(expr, UnaryOp):
            # Анализираме операнда
            operand_type = self._analyze_expression(expr.operand) if hasattr(expr, 'operand') else None
            
            if expr.op == "не":
                return "булев"
            elif expr.op == "-":
                # Унарен минус - запазва типа
                return operand_type
            
            return None
        
        elif isinstance(expr, Call):
            # Анализираме функцията
            func_type = self._analyze_expression(expr.func) if hasattr(expr, 'func') else None
            
            # Анализираме аргументите
            for arg in expr.args:
                self._analyze_expression(arg)
            
            # За сега връщаме None (може да се подобри с function signatures)
            return None
        
        return None
    
    def _get_element_type(self, iterable_type: Optional[str]) -> Optional[str]:
        """Връща типа на елементите на итерируем обект.
        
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
    
    def _collect_symbols(self) -> List[Dict[str, Any]]:
        """Събира всички символи от всички обхвати.
        
        Returns:
            Списък от символи
        """
        symbols = []
        for scope in self.scope_stack:
            for symbol in scope.symbols.values():
                symbols.append({
                    "name": symbol.name,
                    "kind": symbol.kind.value,
                    "type": symbol.type,
                    "scope_level": symbol.scope_level
                })
        return symbols
    
    def _add_error(self, message: str, span: Optional[Span] = None) -> None:
        """Добавя грешка.
        
        Args:
            message: Съобщение за грешката
            span: Позиция на грешката
        """
        self.errors.append(message)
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

