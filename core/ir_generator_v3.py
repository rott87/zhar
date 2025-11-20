"""
IR Generator v3 - AST → IR v3
=============================

Генерира IR v3 от AST програми.

ЕПИК 2.2: IRGeneratorV3 клас за конвертиране на AST към IR v3.
"""

from __future__ import annotations

from typing import Any, List, Optional, Tuple

from .syntax.ast import (
    Program, Stmt, Expr, ExprStmt, Assign, Function, Call, Name,
    Number, String, If, While, For, Return
)
from .zir_v3 import (
    IRBuilder, IRType, IRTypeKind, IROpcode, IROperand,
    FunctionIR, BasicBlockIR
)
from .semantic_analyzer import SemanticResult


class IRGeneratorV3:
    """Генератор на IR v3 от AST."""
    
    def __init__(self, builder: Optional[IRBuilder] = None, 
                 semantic_result: Optional[SemanticResult] = None):
        """
        Инициализира IR генератор.
        
        Args:
            builder: IRBuilder (ако None, създава нов)
            semantic_result: Semantic резултат (за типове и символи)
        """
        self.builder = builder or IRBuilder()
        self.semantic_result = semantic_result
        self._main_function_name = "__main__"
    
    def generate(self, ast: Program) -> ProgramIR:
        """
        Генерира IR v3 от AST програма.
        
        Args:
            ast: AST програма
            
        Returns:
            ProgramIR
        """
        # Създай __main__ функция
        main_func = self.builder.new_function(self._main_function_name)
        self.builder.program.entrypoint = self._main_function_name
        
        # Обходи всички statements в програмата
        for stmt in ast.body:
            self.visit_stmt(stmt)
        
        return self.builder.program
    
    def visit_stmt(self, stmt: Stmt) -> None:
        """Обхожда statement и генерира IR."""
        if isinstance(stmt, ExprStmt):
            self.visit_expr_stmt(stmt)
        elif isinstance(stmt, Assign):
            self.visit_assign(stmt)
        elif isinstance(stmt, Function):
            self.visit_function(stmt)
        elif isinstance(stmt, If):
            self.visit_if(stmt)
        elif isinstance(stmt, While):
            self.visit_while(stmt)
        elif isinstance(stmt, For):
            self.visit_for(stmt)
        elif isinstance(stmt, Return):
            self.visit_return(stmt)
        else:
            # Неподдържан statement тип
            pass
    
    def visit_expr_stmt(self, stmt: ExprStmt) -> None:
        """Обхожда ExprStmt (напр. печат "Здравей")."""
        # Оценяваме израза и игнорираме резултата
        self.visit_expr(stmt.expr)
    
    def visit_assign(self, stmt: Assign) -> None:
        """Обхожда Assign (напр. нека x = 10)."""
        # Оценяваме стойността
        value_op = self.visit_expr(stmt.value)
        
        # Определяме типа
        value_type = self._infer_type(stmt.value)
        
        # Запазваме в глобална променлива (засега)
        global_op = IROperand(kind="global", value=stmt.name, ir_type=value_type)
        self.builder.emit(IROpcode.STORE_GLOBAL, [value_op, global_op])
    
    def visit_function(self, stmt: Function) -> None:
        """Обхожда Function дефиниция."""
        # Определяме типовете на параметрите
        params = []
        for param in stmt.params:
            param_type = self._get_param_type(param)
            params.append((param.name, param_type))
        
        # Създаваме функцията
        func = self.builder.new_function(stmt.name, params)
        
        # Запазваме старата функция и блок
        old_func = self.builder.current_function
        old_block = self.builder.current_block
        
        # Задаваме новата функция като текуща
        self.builder.current_function = func
        self.builder.current_block = func.entry_block
        
        # Обхождаме тялото
        for body_stmt in stmt.body:
            self.visit_stmt(body_stmt)
        
        # Възстановяваме старата функция
        self.builder.current_function = old_func
        self.builder.current_block = old_block
    
    def visit_if(self, stmt: If) -> None:
        """Обхожда If statement (ЕПИК 4.1 - засега placeholder)."""
        # TODO: Имплементирай basic blocks за if/else
        # За сега просто обхождаме then_body
        for then_stmt in stmt.then_body:
            self.visit_stmt(then_stmt)
        if stmt.else_body:
            for else_stmt in stmt.else_body:
                self.visit_stmt(else_stmt)
    
    def visit_while(self, stmt: While) -> None:
        """Обхожда While statement (ЕПИК 4.2 - засега placeholder)."""
        # TODO: Имплементирай basic blocks за while
        # За сега просто обхождаме body
        for body_stmt in stmt.body:
            self.visit_stmt(body_stmt)
    
    def visit_for(self, stmt: For) -> None:
        """Обхожда For statement (ЕПИК 4.2 - засега placeholder)."""
        # TODO: Имплементирай basic blocks за for
        # За сега просто обхождаме body
        for body_stmt in stmt.body:
            self.visit_stmt(body_stmt)
    
    def visit_return(self, stmt: Return) -> None:
        """Обхожда Return statement."""
        if stmt.value:
            value_op = self.visit_expr(stmt.value)
            self.builder.emit(IROpcode.RETURN, [value_op])
        else:
            self.builder.emit(IROpcode.RETURN, [])
    
    def visit_expr(self, expr: Expr) -> IROperand:
        """Обхожда израз и връща операнд."""
        if isinstance(expr, Number):
            return self.visit_number(expr)
        elif isinstance(expr, String):
            return self.visit_string(expr)
        elif isinstance(expr, Name):
            return self.visit_name(expr)
        elif isinstance(expr, Call):
            return self.visit_call(expr)
        else:
            # Неподдържан израз тип - връщаме временна с ANY тип
            any_type = IRType(IRTypeKind.ANY)
            return self.builder.new_temp(any_type)
    
    def visit_number(self, expr: Number) -> IROperand:
        """Обхожда Number израз."""
        value = expr.value
        # Определяме типа (int или float)
        if isinstance(value, int):
            ir_type = IRType(IRTypeKind.INT)
        elif isinstance(value, float):
            ir_type = IRType(IRTypeKind.FLOAT)
        else:
            ir_type = IRType(IRTypeKind.ANY)
        
        const_op = IROperand(kind="const", value=value, ir_type=ir_type)
        return const_op
    
    def visit_string(self, expr: String) -> IROperand:
        """Обхожда String израз."""
        ir_type = IRType(IRTypeKind.STRING)
        const_op = IROperand(kind="const", value=expr.value, ir_type=ir_type)
        return const_op
    
    def visit_name(self, expr: Name) -> IROperand:
        """Обхожда Name израз (променлива)."""
        # Засега приемаме, че е глобална променлива
        # В бъдеще ще проверяваме в semantic резултата
        ir_type = IRType(IRTypeKind.ANY)  # TODO: вземи от semantic резултата
        global_op = IROperand(kind="global", value=expr.id, ir_type=ir_type)
        return global_op
    
    def visit_call(self, expr: Call) -> IROperand:
        """Обхожда Call израз (напр. печат "Здравей" или сума(1, 2))."""
        # Оценяваме аргументите
        args = []
        for arg_expr in expr.args:
            arg_op = self.visit_expr(arg_expr)
            args.append(arg_op)
        
        # Оценяваме функцията
        func_op = self.visit_expr(expr.func)
        
        # Специален случай: печат е built-in
        if isinstance(expr.func, Name) and expr.func.id == "печат":
            # Генерираме PRINT инструкция
            if args:
                self.builder.emit(IROpcode.PRINT, args)
            else:
                self.builder.emit(IROpcode.PRINT, [])
            # PRINT не връща стойност
            return IROperand(kind="const", value=None, ir_type=IRType(IRTypeKind.VOID))
        
        # Обикновено извикване на функция
        # Създаваме временна за резултата
        result_type = IRType(IRTypeKind.ANY)  # TODO: вземи от semantic резултата
        result_op = self.builder.new_temp(result_type)
        
        # Генерираме CALL инструкция
        call_args = [func_op] + args
        self.builder.emit(IROpcode.CALL, call_args, result=result_op)
        
        return result_op
    
    def _infer_type(self, expr: Expr) -> IRType:
        """Опитва се да определи типа на израз."""
        if isinstance(expr, Number):
            if isinstance(expr.value, int):
                return IRType(IRTypeKind.INT)
            elif isinstance(expr.value, float):
                return IRType(IRTypeKind.FLOAT)
        elif isinstance(expr, String):
            return IRType(IRTypeKind.STRING)
        elif isinstance(expr, Name):
            # TODO: вземи от semantic резултата
            return IRType(IRTypeKind.ANY)
        elif isinstance(expr, Call):
            # TODO: вземи return type от semantic резултата
            return IRType(IRTypeKind.ANY)
        
        return IRType(IRTypeKind.ANY)
    
    def _get_param_type(self, param) -> IRType:
        """Връща типа на параметър."""
        if hasattr(param, 'type_annotation') and param.type_annotation:
            # Има типова анотация
            type_name = param.type_annotation.type_name
            type_map = {
                "цяло": IRTypeKind.INT,
                "реално": IRTypeKind.FLOAT,
                "низ": IRTypeKind.STRING,
                "булев": IRTypeKind.BOOL,
                "обект": IRTypeKind.ANY,
            }
            kind = type_map.get(type_name, IRTypeKind.ANY)
            return IRType(kind)
        else:
            # Няма типова анотация - използваме ANY (lenient режим)
            return IRType(IRTypeKind.ANY)

