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
    IRType, IRTypeKind, IROpcode, IROperand,
    FunctionIR, BasicBlockIR, ProgramIR
)
from .zir_v3_builder import IRBuilder
from .semantic_analyzer import SemanticResult
from .diagnostics import Diagnostic, DiagnosticCategory, DiagnosticSeverity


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
        self.diagnostics: List[Diagnostic] = []  # Диагностики от IR генерацията
        self._symbol_table = semantic_result.symbol_table if semantic_result else None
        self._type_env = semantic_result.type_env if semantic_result else None
    
    def generate(self, ast: Program) -> ProgramIR:
        """
        Генерира IR v3 от AST програма.
        
        Args:
            ast: AST програма
            
        Returns:
            ProgramIR
        """
        # Изчистваме диагностиките преди нова генерация
        self.diagnostics.clear()
        
        # Създай __main__ функция
        main_func = self.builder.new_function(self._main_function_name)
        self.builder.program.entrypoint = self._main_function_name
        
        # Обходи всички statements в програмата
        for stmt in ast.body:
            self.visit_stmt(stmt)
        
        return self.builder.program
    
    def get_diagnostics(self) -> List[Diagnostic]:
        """Връща списък от диагностики от IR генерацията.
        
        Returns:
            Списък от Diagnostic обекти
        """
        return self.diagnostics.copy()
    
    def _add_diagnostic(self, message: str, line: Optional[int] = None, 
                       column: Optional[int] = None, code: Optional[str] = None,
                       suggestion: Optional[str] = None) -> None:
        """Добавя диагностика от IR генерацията.
        
        Args:
            message: Съобщение за диагностиката
            line: Номер на ред (опционално)
            column: Номер на колона (опционално)
            code: Код на диагностиката (опционално)
            suggestion: Препоръка (опционално)
        """
        diagnostic = Diagnostic(
            message=message,
            category=DiagnosticCategory.IR,
            severity=DiagnosticSeverity.ERROR,
            line=line,
            column=column,
            code=code or "IR_ERROR",
            suggestion=suggestion
        )
        self.diagnostics.append(diagnostic)
    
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
        """Обхожда Function дефиниция.
        
        Гарантира:
        - Уникално име/ID на функцията
        - Правилна типова сигнатура (параметри + return type)
        - Регистрация в program.functions
        """
        # Проверка за дублиране на име
        if stmt.name in self.builder.program.functions:
            self._add_diagnostic(
                f"Функция '{stmt.name}' вече е дефинирана",
                stmt.line,
                stmt.col,
                "DUPLICATE_FUNCTION",
                f"Променете името на функцията или премахнете дублиращата дефиниция"
            )
            return  # Пропускаме дублиращата функция
        
        # Определяме типовете на параметрите
        params = []
        for param in stmt.params:
            param_type = self._get_param_type(param)
            params.append((param.name, param_type))
        
        # Определяме return type
        return_type = self._get_return_type(stmt)
        
        # Създаваме функцията
        func = self.builder.new_function(stmt.name, params)
        
        # Задаваме return type
        func.return_type = return_type
        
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
        
        # Проверка че функцията е регистрирана правилно
        if stmt.name not in self.builder.program.functions:
            self._add_diagnostic(
                f"Функция '{stmt.name}' не беше регистрирана правилно",
                stmt.line,
                stmt.col,
                "FUNCTION_REGISTRATION_ERROR"
            )
    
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
        # Опитваме се да вземем типа от semantic резултата
        ir_type = IRType(IRTypeKind.ANY)
        
        if self._symbol_table:
            # SymbolTable използва get_symbol метод
            symbol = self._symbol_table.get_symbol(expr.id) if hasattr(self._symbol_table, 'get_symbol') else None
            if symbol and hasattr(symbol, 'type'):
                # Конвертираме типа от semantic към IRType
                ir_type = self._semantic_type_to_ir_type(symbol.type)
        
        # Проверяваме дали е параметър на текущата функция
        if self.builder.current_function:
            for param in self.builder.current_function.params:
                if param.name == expr.id:
                    # Локален параметър
                    return IROperand(kind="param", value=param.index, ir_type=param.ir_type)
            
            # Проверяваме дали е локална променлива
            for local in self.builder.current_function.locals:
                if local.name == expr.id:
                    return IROperand(kind="local", value=local.index, ir_type=local.ir_type)
        
        # Глобална променлива
        global_op = IROperand(kind="global", value=expr.id, ir_type=ir_type)
        return global_op
    
    def visit_call(self, expr: Call) -> IROperand:
        """Обхожда Call израз (напр. печат "Здравей" или сума(1, 2)).
        
        Гарантира правилно извикване на функции от program.functions.
        """
        # Оценяваме аргументите
        args = []
        for arg_expr in expr.args:
            arg_op = self.visit_expr(arg_expr)
            args.append(arg_op)
        
        # Специален случай: печат е built-in
        if isinstance(expr.func, Name) and expr.func.id == "печат":
            # Генерираме PRINT инструкция
            if args:
                self.builder.emit(IROpcode.PRINT, args)
            else:
                self.builder.emit(IROpcode.PRINT, [])
            # PRINT не връща стойност
            return IROperand(kind="const", value=None, ir_type=IRType(IRTypeKind.VOID))
        
        # Оценяваме функцията
        func_name = None
        if isinstance(expr.func, Name):
            func_name = expr.func.id
            
            # Специален случай: binary операции (__binop__+)
            if func_name.startswith("__binop__"):
                return self._visit_binary_op(expr, func_name, args)
        else:
            # Неподдържан тип на функция - опитваме се да го оценим
            func_op = self.visit_expr(expr.func)
            result_type = IRType(IRTypeKind.ANY)
            result_op = self.builder.new_temp(result_type)
            call_args = [func_op] + args
            self.builder.emit(IROpcode.CALL, call_args, result=result_op)
            return result_op
        
        # Проверка дали функцията съществува в program.functions
        if func_name not in self.builder.program.functions:
            self._add_diagnostic(
                f"Функция '{func_name}' не е дефинирана",
                expr.line if hasattr(expr, 'line') else None,
                expr.col if hasattr(expr, 'col') else None,
                "UNDEFINED_FUNCTION",
                f"Декларирайте функцията '{func_name}' преди извикването"
            )
            # Все пак генерираме CALL за да не спрем компилацията
            func_op = IROperand(kind="global", value=func_name, ir_type=IRType(IRTypeKind.FUNCTION))
            result_type = IRType(IRTypeKind.ANY)
            result_op = self.builder.new_temp(result_type)
            call_args = [func_op] + args
            self.builder.emit(IROpcode.CALL, call_args, result=result_op)
            return result_op
        
        # Функцията съществува - извличаме нейната сигнатура
        func_ir = self.builder.program.functions[func_name]
        
        # Проверка на броя аргументи
        if len(args) != len(func_ir.params):
            self._add_diagnostic(
                f"Неправилен брой аргументи за '{func_name}': "
                f"очаквани {len(func_ir.params)}, получени {len(args)}",
                expr.line if hasattr(expr, 'line') else None,
                expr.col if hasattr(expr, 'col') else None,
                "ARGUMENT_COUNT_MISMATCH"
            )
        
        # Създаваме операнд за функцията
        func_op = IROperand(kind="func", value=func_name, ir_type=IRType(IRTypeKind.FUNCTION))
        
        # Използваме return type от функцията
        result_type = func_ir.return_type
        
        # Създаваме временна за резултата
        result_op = self.builder.new_temp(result_type)
        
        # Генерираме CALL инструкция
        call_args = [func_op] + args
        self.builder.emit(IROpcode.CALL, call_args, result=result_op)
        
        return result_op
    
    def _visit_binary_op(self, expr: Call, func_name: str, args: List[IROperand]) -> IROperand:
        """Обработва binary операция (напр. __binop__+).
        
        Args:
            expr: Call израз
            func_name: Име на функцията (напр. "__binop__+")
            args: Аргументи (трябва да са 2)
            
        Returns:
            IROperand с резултата от операцията
        """
        if len(args) != 2:
            self._add_diagnostic(
                f"Binary операция изисква 2 аргумента, получени {len(args)}",
                expr.line if hasattr(expr, 'line') else None,
                expr.col if hasattr(expr, 'col') else None,
                "INVALID_BINARY_OP"
            )
            return self.builder.new_temp(IRType(IRTypeKind.ANY))
        
        # Извличаме оператора
        op_name = func_name.replace("__binop__", "").replace("_", "")
        
        # Мапване на оператори към IROpcode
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
        
        opcode = op_map.get(op_name)
        if opcode is None:
            self._add_diagnostic(
                f"Неподдържан binary оператор: {op_name}",
                expr.line if hasattr(expr, 'line') else None,
                expr.col if hasattr(expr, 'col') else None,
                "UNSUPPORTED_OPERATOR"
            )
            return self.builder.new_temp(IRType(IRTypeKind.ANY))
        
        # Определяме типа на резултата
        left_type = args[0].ir_type
        right_type = args[1].ir_type
        
        # За сравнения резултатът е bool
        if opcode in (IROpcode.COMPARE_EQ, IROpcode.COMPARE_NE, IROpcode.COMPARE_LT,
                      IROpcode.COMPARE_LE, IROpcode.COMPARE_GT, IROpcode.COMPARE_GE):
            result_type = IRType(IRTypeKind.BOOL)
        else:
            # За аритметични операции - опитваме се да унифицираме типовете
            if left_type.kind == right_type.kind:
                result_type = left_type
            elif left_type.kind in (IRTypeKind.INT, IRTypeKind.FLOAT) and \
                 right_type.kind in (IRTypeKind.INT, IRTypeKind.FLOAT):
                # Ако единият е float, резултатът е float
                result_type = IRType(IRTypeKind.FLOAT)
            else:
                result_type = IRType(IRTypeKind.ANY)
        
        # Създаваме временна за резултата
        result_op = self.builder.new_temp(result_type)
        
        # Генерираме binary операция
        self.builder.emit(opcode, args, result=result_op)
        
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
            # Опитваме се да вземем от semantic резултата
            if self._type_env and expr.id in self._type_env:
                type_name = self._type_env[expr.id]
                return self._semantic_type_to_ir_type(type_name)
            return IRType(IRTypeKind.ANY)
        elif isinstance(expr, Call):
            # Опитваме се да вземем return type от semantic резултата
            if isinstance(expr.func, Name):
                func_name = expr.func.id
                # Проверяваме дали функцията е в program.functions
                if func_name in self.builder.program.functions:
                    return self.builder.program.functions[func_name].return_type
            return IRType(IRTypeKind.ANY)
        
        return IRType(IRTypeKind.ANY)
    
    def _semantic_type_to_ir_type(self, type_name: str) -> IRType:
        """Конвертира тип от semantic системата към IRType.
        
        Args:
            type_name: Име на типа от semantic системата (напр. "цяло", "реално")
            
        Returns:
            IRType обект
        """
        return self._bulgarian_type_to_ir_type(type_name)
    
    def _get_param_type(self, param) -> IRType:
        """Връща типа на параметър."""
        if hasattr(param, 'type_annotation') and param.type_annotation:
            # Има типова анотация
            type_name = param.type_annotation.type_name
            return self._bulgarian_type_to_ir_type(type_name)
        else:
            # Няма типова анотация - използваме ANY (lenient режим)
            return IRType(IRTypeKind.ANY)
    
    def _get_return_type(self, func: Function) -> IRType:
        """Връща return type на функция.
        
        Args:
            func: Function AST node
            
        Returns:
            IRType за return type
        """
        if func.return_type:
            # Има return type annotation
            return self._bulgarian_type_to_ir_type(func.return_type.type_name)
        else:
            # Няма return type annotation - опитваме се да инференцираме от return statements
            # За сега връщаме VOID ако няма return statements, иначе ANY
            has_return = any(isinstance(stmt, Return) for stmt in func.body)
            if has_return:
                # Има return statement - опитваме се да инференцираме типа
                # За сега връщаме ANY (в бъдеще може да се използва function_type_inference)
                return IRType(IRTypeKind.ANY)
            else:
                # Няма return statement - функцията връща void
                return IRType(IRTypeKind.VOID)
    
    def _bulgarian_type_to_ir_type(self, type_name: str) -> IRType:
        """Конвертира българско име на тип към IRType.
        
        Args:
            type_name: Българско име на тип (напр. "цяло", "реално", "низ")
            
        Returns:
            IRType обект
        """
        type_map = {
            "цяло": IRTypeKind.INT,
            "реално": IRTypeKind.FLOAT,
            "низ": IRTypeKind.STRING,
            "булев": IRTypeKind.BOOL,
            "обект": IRTypeKind.ANY,
            "нищо": IRTypeKind.VOID,
            "void": IRTypeKind.VOID,
            # Алтернативни имена
            "int": IRTypeKind.INT,
            "float": IRTypeKind.FLOAT,
            "str": IRTypeKind.STRING,
            "bool": IRTypeKind.BOOL,
            "any": IRTypeKind.ANY,
        }
        kind = type_map.get(type_name, IRTypeKind.ANY)
        return IRType(kind)

