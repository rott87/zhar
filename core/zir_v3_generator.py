"""
AST → IR v3 Generator
======================

Генератор за конвертиране на AST към IR v3.
Поддържа минимален подмножество на езика в първа фаза.
"""

from __future__ import annotations

from typing import Any, Optional

from .syntax.ast import (
    Program, Stmt, Expr, ExprStmt, Function, Call, Name, String, Number
)
from .zir_v3_builder import IRBuilder
from .zir_v3 import IRType, IRTypeKind, IROpcode, IROperand
from .semantic_analyzer import SemanticResult


class IRGeneratorV3:
    """Генератор за конвертиране на AST към IR v3."""
    
    def __init__(self, builder: Optional[IRBuilder] = None, 
                 semantic_result: Optional[SemanticResult] = None):
        """Инициализира IR генератор.
        
        Args:
            builder: IRBuilder (ако None, създава нов)
            semantic_result: Резултат от semantic анализ (опционално)
        """
        self.builder = builder or IRBuilder()
        self.semantic_result = semantic_result
    
    def generate(self, ast: Program) -> ProgramIR:
        """Генерира IR v3 от AST програма.
        
        Args:
            ast: AST програма
            
        Returns:
            ProgramIR с генерирания IR
        """
        # Създай главна функция __main__
        main_func = self.builder.new_function("__main__", params=[])
        self.builder.program.entrypoint = "__main__"
        
        # Обхождай топ-ниво statements
        for stmt in ast.body:
            self.visit_stmt(stmt)
        
        return self.builder.program
    
    def visit_stmt(self, stmt: Stmt) -> None:
        """Посещава statement и генерира IR.
        
        Args:
            stmt: Statement за обработка
        """
        if isinstance(stmt, ExprStmt):
            self.visit_expr_stmt(stmt)
        elif isinstance(stmt, Function):
            self.visit_function(stmt)
        # TODO: Добави други statement типове (Assign, If, While, и т.н.)
    
    def visit_expr_stmt(self, stmt: ExprStmt) -> None:
        """Посещава expression statement.
        
        Args:
            stmt: Expression statement
        """
        # Генерирай IR за израза (резултатът се игнорира)
        self.visit_expr(stmt.expr)
    
    def visit_expr(self, expr: Expr) -> Optional[IROperand]:
        """Посещава expression и генерира IR.
        
        Args:
            expr: Expression за обработка
            
        Returns:
            IROperand с резултата от израза (ако има)
        """
        if isinstance(expr, Call):
            return self.visit_call(expr)
        elif isinstance(expr, String):
            return self.visit_string(expr)
        elif isinstance(expr, Number):
            return self.visit_number(expr)
        elif isinstance(expr, Name):
            return self.visit_name(expr)
        # TODO: Добави други expression типове
        
        return None
    
    def visit_string(self, expr: String) -> IROperand:
        """Посещава string literal.
        
        Args:
            expr: String expression
            
        Returns:
            IROperand за константата
        """
        const_op = self.builder.const_operand(expr.value, IRType(IRTypeKind.STRING))
        temp = self.builder.new_temp(IRType(IRTypeKind.STRING))
        
        self.builder.emit(
            IROpcode.LOAD_CONST,
            args=[const_op],
            result=temp
        )
        
        return temp
    
    def visit_number(self, expr: Number) -> IROperand:
        """Посещава number literal.
        
        Args:
            expr: Number expression
            
        Returns:
            IROperand за константата
        """
        # Определи дали е int или float
        value = expr.value
        if isinstance(value, int):
            ir_type = IRType(IRTypeKind.INT)
        elif isinstance(value, float):
            ir_type = IRType(IRTypeKind.FLOAT)
        else:
            ir_type = IRType(IRTypeKind.ANY)
        
        const_op = self.builder.const_operand(value, ir_type)
        temp = self.builder.new_temp(ir_type)
        
        self.builder.emit(
            IROpcode.LOAD_CONST,
            args=[const_op],
            result=temp
        )
        
        return temp
    
    def visit_name(self, expr: Name) -> IROperand:
        """Посещава name (променлива).
        
        Args:
            expr: Name expression
            
        Returns:
            IROperand за променливата
        """
        name = expr.id
        
        # Проверка дали е локална променлива (параметър или локална)
        if self.builder.current_function:
            for param in self.builder.current_function.params:
                if param.name == name:
                    return self.builder.param_operand(name)
            for local in self.builder.current_function.locals:
                if local.name == name:
                    return self.builder.local_operand(name)
        
        # Иначе е глобална променлива
        global_op = self.builder.global_operand(name)
        temp = self.builder.new_temp()
        
        self.builder.emit(
            IROpcode.LOAD_GLOBAL,
            args=[global_op],
            result=temp
        )
        
        return temp
    
    def visit_call(self, expr: Call) -> Optional[IROperand]:
        """Посещава function call.
        
        Args:
            expr: Call expression
            
        Returns:
            IROperand с резултата от извикването (ако има)
        """
        # Обработка на функцията/обекта, който се извиква
        func_op = None
        func_name = None
        
        if isinstance(expr.func, Name):
            func_name = expr.func.id
            
            # Проверка дали е built-in функция
            if func_name == "печат":
                # Built-in печат
                if expr.args:
                    # Генерирай IR за аргументите
                    arg_ops = []
                    for arg in expr.args:
                        arg_op = self.visit_expr(arg)
                        if arg_op:
                            arg_ops.append(arg_op)
                    
                    # Генерирай PRINT (built-in)
                    if arg_ops:
                        self.builder.emit(
                            IROpcode.PRINT,
                            args=arg_ops
                        )
                return None  # печат не връща стойност
            
            # Обикновена функция - създай func операнд
            func_op = IROperand("func", func_name, IRType(IRTypeKind.FUNCTION))
        else:
            # Извикване на израз (не име) - генерирай IR за израза
            func_op = self.visit_expr(expr.func)
            if func_op is None:
                func_op = self.builder.new_temp(IRType(IRTypeKind.FUNCTION))
        
        # Генерирай IR за аргументите
        arg_ops = []
        for arg in expr.args:
            arg_op = self.visit_expr(arg)
            if arg_op:
                arg_ops.append(arg_op)
        
        # Генерирай CALL
        result = self.builder.new_temp()  # Временен резултат
        self.builder.emit(
            IROpcode.CALL,
            args=[func_op] + arg_ops,
            result=result
        )
        
        return result
    
    def visit_function(self, stmt: Function) -> None:
        """Посещава function definition.
        
        Args:
            stmt: Function statement
        """
        # Създай параметри (засега всички са ANY тип)
        params = []
        for param in stmt.params:
            param_name = param.name if hasattr(param, 'name') else str(param)
            param_type = IRType(IRTypeKind.ANY)  # Засега всички са ANY
            params.append((param_name, param_type))
        
        # Създай функцията в IR
        func = self.builder.new_function(stmt.name, params=params)
        
        # Запази текущия контекст
        old_func = self.builder.current_function
        old_block = self.builder.current_block
        
        # Задай новата функция като текуща
        self.builder.current_function = func
        self.builder.current_block = func.entry_block
        
        # Обхождай тялото на функцията
        for body_stmt in stmt.body:
            self.visit_stmt(body_stmt)
        
        # Възстанови стария контекст
        self.builder.current_function = old_func
        self.builder.current_block = old_block

