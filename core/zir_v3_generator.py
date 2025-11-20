"""
AST → IR v3 Generator
======================

Генератор за конвертиране на AST към IR v3.
"""

from __future__ import annotations

from typing import Any, Optional

from .syntax.ast import (
    Program, Stmt, Expr, ExprStmt, Function, Call, Name, String, Number,
    If, While, For, Assign, Return as ASTReturn, UnaryOp
)
from .zir_v3_builder import IRBuilder
from .zir_v3 import IRType, IRTypeKind, IROpcode, IROperand, ProgramIR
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
        main_func = self.builder.new_function("__main__", params=[])
        self.builder.program.entrypoint = "__main__"
        
        for stmt in ast.body:
            if self.builder.current_function != main_func:
                self.builder.current_function = main_func
                self.builder.current_block = main_func.entry_block
            self.visit_stmt(stmt)
        
        return self.builder.program
    
    def visit_stmt(self, stmt: Stmt) -> None:
        """Посещава statement и генерира IR."""
        if isinstance(stmt, ExprStmt):
            self.visit_expr_stmt(stmt)
        elif isinstance(stmt, Function):
            self.visit_function(stmt)
        elif isinstance(stmt, If):
            self.visit_if(stmt)
        elif isinstance(stmt, While):
            self.visit_while(stmt)
        elif isinstance(stmt, For):
            self.visit_for(stmt)
        elif isinstance(stmt, Assign):
            self.visit_assign(stmt)
        elif isinstance(stmt, ASTReturn):
            self.visit_return(stmt)
    
    def visit_expr_stmt(self, stmt: ExprStmt) -> None:
        """Посещава expression statement."""
        self.visit_expr(stmt.expr)
    
    def visit_expr(self, expr: Expr) -> Optional[IROperand]:
        """Посещава expression и генерира IR.
        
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
        elif isinstance(expr, UnaryOp):
            return self.visit_unary_op(expr)
        
        return None
    
    def visit_unary_op(self, expr: UnaryOp) -> IROperand:
        """Посещава unary operation."""
        operand_op = self.visit_expr(expr.operand)
        if operand_op is None:
            operand_op = self.builder.new_temp()
        
        op_map = {
            "не": IROpcode.UNARY_NOT,
            "-": IROpcode.UNARY_NEG,
            "!": IROpcode.UNARY_NOT,
        }
        
        opcode = op_map.get(expr.op, IROpcode.UNARY_NOT)
        
        result = self.builder.new_temp()
        self.builder.emit(opcode, args=[operand_op], result=result)
        return result
    
    def visit_string(self, expr: String) -> IROperand:
        """Посещава string literal."""
        const_op = self.builder.const_operand(expr.value, IRType(IRTypeKind.STRING))
        temp = self.builder.new_temp(IRType(IRTypeKind.STRING))
        
        self.builder.emit(IROpcode.LOAD_CONST, args=[const_op], result=temp)
        return temp
    
    def visit_number(self, expr: Number) -> IROperand:
        """Посещава number literal."""
        if isinstance(expr.value, int):
            ir_type = IRType(IRTypeKind.INT)
        elif isinstance(expr.value, float):
            ir_type = IRType(IRTypeKind.FLOAT)
        else:
            ir_type = IRType(IRTypeKind.ANY)
        
        const_op = self.builder.const_operand(expr.value, ir_type)
        temp = self.builder.new_temp(ir_type)
        
        self.builder.emit(IROpcode.LOAD_CONST, args=[const_op], result=temp)
        return temp
    
    def visit_name(self, expr: Name) -> IROperand:
        """Посещава name (променлива)."""
        name = expr.id
        
        if self.builder.current_function:
            for param in self.builder.current_function.params:
                if param.name == name:
                    param_op = self.builder.param_operand(name)
                    temp = self.builder.new_temp()
                    self.builder.emit(IROpcode.LOAD_LOCAL, args=[param_op], result=temp)
                    return temp
            
            for local in self.builder.current_function.locals:
                if local.name == name:
                    local_op = self.builder.local_operand(name)
                    temp = self.builder.new_temp()
                    self.builder.emit(IROpcode.LOAD_LOCAL, args=[local_op], result=temp)
                    return temp
        
        global_op = self.builder.global_operand(name)
        temp = self.builder.new_temp()
        self.builder.emit(IROpcode.LOAD_GLOBAL, args=[global_op], result=temp)
        return temp
    
    def visit_call(self, expr: Call) -> Optional[IROperand]:
        """Посещава function call."""
        if isinstance(expr.func, Name) and expr.func.id.startswith("__binop__"):
            return self.visit_binary_op(expr)
        
        func_op = None
        func_name = None
        
        if isinstance(expr.func, Name):
            func_name = expr.func.id
            
            if func_name == "печат":
                if expr.args:
                    arg_ops = []
                    for arg in expr.args:
                        arg_op = self.visit_expr(arg)
                        if arg_op:
                            arg_ops.append(arg_op)
                    
                    if arg_ops:
                        self.builder.emit(IROpcode.PRINT, args=arg_ops)
                return None
            
            func_op = IROperand("func", func_name, IRType(IRTypeKind.FUNCTION))
        else:
            func_op = self.visit_expr(expr.func)
            if func_op is None:
                func_op = self.builder.new_temp(IRType(IRTypeKind.FUNCTION))
        
        arg_ops = []
        for arg in expr.args:
            arg_op = self.visit_expr(arg)
            if arg_op:
                arg_ops.append(arg_op)
        
        result = self.builder.new_temp()
        self.builder.emit(IROpcode.CALL, args=[func_op] + arg_ops, result=result)
        return result
    
    def visit_binary_op(self, expr: Call) -> IROperand:
        """Посещава binary operation (представена като Call с __binop__)."""
        if not isinstance(expr.func, Name) or not expr.func.id.startswith("__binop__"):
            return self.visit_call(expr) or self.builder.new_temp()
        
        op_name = expr.func.id.replace("__binop__", "")
        
        if len(expr.args) < 2:
            return self.builder.new_temp()
        
        left_op = self.visit_expr(expr.args[0])
        right_op = self.visit_expr(expr.args[1])
        
        if left_op is None:
            left_op = self.builder.new_temp()
        if right_op is None:
            right_op = self.builder.new_temp()
        
        op_map = {
            "+": IROpcode.BINARY_ADD,
            "-": IROpcode.BINARY_SUB,
            "*": IROpcode.BINARY_MUL,
            "/": IROpcode.BINARY_DIV,
            "%": IROpcode.BINARY_MOD,
            "==": IROpcode.COMPARE_EQ,
            "!=": IROpcode.COMPARE_NE,
            "<": IROpcode.COMPARE_LT,
            "<=": IROpcode.COMPARE_LE,
            ">": IROpcode.COMPARE_GT,
            ">=": IROpcode.COMPARE_GE,
        }
        
        opcode = op_map.get(op_name, IROpcode.BINARY_ADD)
        
        result = self.builder.new_temp()
        self.builder.emit(opcode, args=[left_op, right_op], result=result)
        return result
    
    def visit_function(self, stmt: Function) -> None:
        """Посещава function definition."""
        params = []
        for param in stmt.params:
            param_name = param.name if hasattr(param, 'name') else str(param)
            param_type = IRType(IRTypeKind.ANY)
            params.append((param_name, param_type))
        
        func = self.builder.new_function(stmt.name, params=params)
        
        old_func = self.builder.current_function
        old_block = self.builder.current_block
        
        self.builder.current_function = func
        self.builder.current_block = func.entry_block
        
        for body_stmt in stmt.body:
            if self.builder.current_function != func:
                self.builder.current_function = func
                self.builder.current_block = func.entry_block
            self.visit_stmt(body_stmt)
        
        self._register_function_in_main(stmt.name)
        
        self.builder.current_function = old_func
        self.builder.current_block = old_block
    
    def _register_function_in_main(self, func_name: str) -> None:
        """Регистрира функцията в глобалния scope на __main__."""
        main_func = self.builder.program.functions.get("__main__")
        if not main_func:
            return
        
        saved_func = self.builder.current_function
        saved_block = self.builder.current_block
        
        self.builder.current_function = main_func
        self.builder.current_block = main_func.entry_block
        
        func_op = IROperand("func", func_name, IRType(IRTypeKind.FUNCTION))
        global_op = self.builder.global_operand(func_name)
        
        self.builder.emit(IROpcode.MAKE_FUNCTION, args=[func_op])
        self.builder.emit(IROpcode.STORE_GLOBAL, args=[func_op, global_op])
        
        self.builder.current_function = saved_func
        self.builder.current_block = saved_block
    
    def visit_if(self, stmt: If) -> None:
        """Посещава if statement."""
        if self.builder.current_block is None or self.builder.current_function is None:
            raise RuntimeError("Няма активен блок за if statement")
        
        cond_op = self.visit_expr(stmt.condition)
        if cond_op is None:
            cond_op = self.builder.new_temp(IRType(IRTypeKind.BOOL))
        
        func_name = self.builder.current_function.name
        then_block = self.builder.current_function.new_block(f"{func_name}_if_then")
        join_block = self.builder.current_function.new_block(f"{func_name}_if_join")
        
        self.builder.emit(IROpcode.JUMP_IF_FALSE, args=[cond_op])
        
        old_block = self.builder.current_block
        self.builder.set_block(then_block)
        for then_stmt in stmt.then_body:
            self.visit_stmt(then_stmt)
        self.builder.emit(IROpcode.JUMP, args=[])
        
        if stmt.else_body:
            else_block = self.builder.current_function.new_block(f"{func_name}_if_else")
            self.builder.set_block(else_block)
            for else_stmt in stmt.else_body:
                self.visit_stmt(else_stmt)
            self.builder.emit(IROpcode.JUMP, args=[])
        
        self.builder.set_block(join_block)
    
    def visit_while(self, stmt: While) -> None:
        """Посещава while statement."""
        if self.builder.current_block is None or self.builder.current_function is None:
            raise RuntimeError("Няма активен блок за while statement")
        
        func_name = self.builder.current_function.name
        
        loop_header = self.builder.current_function.new_block(f"{func_name}_while_header")
        loop_body = self.builder.current_function.new_block(f"{func_name}_while_body")
        loop_exit = self.builder.current_function.new_block(f"{func_name}_while_exit")
        
        self.builder.emit(IROpcode.JUMP, args=[])
        
        self.builder.set_block(loop_header)
        cond_op = self.visit_expr(stmt.cond)
        if cond_op is None:
            cond_op = self.builder.new_temp(IRType(IRTypeKind.BOOL))
        
        self.builder.emit(IROpcode.JUMP_IF_FALSE, args=[cond_op])
        
        self.builder.set_block(loop_body)
        for body_stmt in stmt.body:
            self.visit_stmt(body_stmt)
        self.builder.emit(IROpcode.JUMP, args=[])
        
        self.builder.set_block(loop_exit)
    
    def visit_for(self, stmt: For) -> None:
        """Посещава for statement."""
        if self.builder.current_block is None or self.builder.current_function is None:
            raise RuntimeError("Няма активен блок за for statement")
        
        iterable_op = self.visit_expr(stmt.iterable)
        if iterable_op is None:
            iterable_op = self.builder.new_temp()
        
        var_name = stmt.variable if isinstance(stmt.variable, str) else getattr(stmt.variable, 'id', 'i')
        var_op = self.builder.local_operand(var_name)
        
        for body_stmt in stmt.body:
            self.visit_stmt(body_stmt)
    
    def visit_assign(self, stmt: Assign) -> None:
        """Посещава assignment statement."""
        value_op = self.visit_expr(stmt.value)
        if value_op is None:
            value_op = self.builder.new_temp()
        
        var_name = stmt.name
        
        if self.builder.current_function:
            local_op = self.builder.local_operand(var_name)
            self.builder.emit(IROpcode.STORE_LOCAL, args=[value_op, local_op])
        else:
            global_op = self.builder.global_operand(var_name)
            self.builder.emit(IROpcode.STORE_GLOBAL, args=[value_op, global_op])
    
    def visit_return(self, stmt: ASTReturn) -> None:
        """Посещава return statement."""
        if stmt.value:
            value_op = self.visit_expr(stmt.value)
            if value_op:
                self.builder.emit(IROpcode.RETURN, args=[value_op])
            else:
                self.builder.emit(IROpcode.RETURN, args=[])
        else:
            self.builder.emit(IROpcode.RETURN, args=[])
