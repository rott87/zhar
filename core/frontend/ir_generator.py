"""
IR Generator - генерира типизиран IR от AST
"""

from typing import Optional, Any

from ..syntax.ast import (
    Program, Stmt, Expr, ExprStmt, Assign, If, While, For, Function, Return,
    Number, String, Name, UnaryOp, Call, ListExpr, DictExpr, AttributeAccess,
    Index, ObservedBlock,
)
from ..static_type_checker import StaticTypeChecker
from .typed_ir import (
    TypedIR, TypedIRProgram, TypedIRInstruction, TypedIRFunction,
    IRType, TypeAnnotation,
)


class TypedIRGenerator:
    """Генерира типизиран IR от AST."""
    
    def __init__(self, type_checker: StaticTypeChecker):
        """
        Инициализира IR generator.
        
        Args:
            type_checker: Статичен тип проверяващ (за типова информация)
        """
        self.type_checker = type_checker
        self.program = TypedIRProgram([], {}, [], [])
        self.current_function: Optional[TypedIRFunction] = None
    
    def generate(self, ast: Program) -> TypedIR:
        """
        Генерира типизиран IR от AST програма.
        
        Args:
            ast: AST програма
            
        Returns:
            Типизиран IR
        """
        # Генерирай statements
        for stmt in ast.body:
            self._generate_stmt(stmt)
        
        # Добави HALT инструкция
        self.program.main_chunk.append(
            TypedIRInstruction(IRType.HALT, source_line=ast.line)
        )
        
        return TypedIR(self.program)
    
    def _generate_stmt(self, stmt: Stmt) -> None:
        """Генерира IR инструкции за statement."""
        if isinstance(stmt, ExprStmt):
            self._generate_expr(stmt.expr)
            # Pop резултата (игнорираме го)
            self._emit(IRType.POP_TOP, source_line=stmt.line)
        
        elif isinstance(stmt, Assign):
            self._generate_expr(stmt.value)
            name_idx = self._add_name(stmt.name)
            self._emit(IRType.STORE_VAR, name_idx, source_line=stmt.line)
            
            # Запази типова информация
            if stmt.type_annotation:
                type_ann = self._type_annotation_from_ast(stmt.type_annotation)
                self.program.global_types[stmt.name] = type_ann
        
        # Print се обработва като ExprStmt с Call към "печат"
        # За сега пропускаме специална обработка
        
        elif isinstance(stmt, If):
            self._generate_if(stmt)
        
        elif isinstance(stmt, While):
            self._generate_while(stmt)
        
        elif isinstance(stmt, For):
            self._generate_for(stmt)
        
        elif isinstance(stmt, Function):
            self._generate_function(stmt)
        
        elif isinstance(stmt, Return):
            if stmt.value:
                self._generate_expr(stmt.value)
            self._emit(IRType.RETURN, source_line=stmt.line)
        
        elif isinstance(stmt, ObservedBlock):
            for inner in stmt.body:
                self._generate_stmt(inner)
    
    def _generate_expr(self, expr: Expr) -> Optional[TypeAnnotation]:
        """Генерира IR инструкции за expression и връща типова информация."""
        if isinstance(expr, Number):
            const_idx = self._add_const(expr.value)
            self._emit(IRType.PUSH_NUMBER, const_idx, source_line=expr.line)
            return TypeAnnotation("число", is_const=True)
        
        elif isinstance(expr, String):
            const_idx = self._add_const(expr.value)
            self._emit(IRType.PUSH_STRING, const_idx, source_line=expr.line)
            return TypeAnnotation("низ", is_const=True)
        
        # Boolean и NoneLiteral може да се обработват като специални случаи
        # За сега ги пропускаме
        
        elif isinstance(expr, Name):
            name_idx = self._add_name(expr.id)
            self._emit(IRType.LOAD_VAR, name_idx, source_line=expr.line)
            
            # Вземи типова информация от type checker
            type_info = self._get_type_info(expr.id)
            return type_info
        
        # Binary операции се обработват като Call с оператор като име
        # Виж _generate_call() за обработка
        
        elif isinstance(expr, UnaryOp):
            return self._generate_unary_op(expr)
        
        elif isinstance(expr, Call):
            return self._generate_call(expr)
        
        elif isinstance(expr, ListExpr):
            return self._generate_list(expr)
        
        elif isinstance(expr, DictExpr):
            return self._generate_dict(expr)
        
        elif isinstance(expr, AttributeAccess):
            return self._generate_attribute_access(expr)
        
        elif isinstance(expr, Index):
            return self._generate_index_access(expr)
        
        else:
            # Непознат expression тип
            return None
    
    # BinaryOp се обработва като Call - пропускаме специална обработка
    
    def _generate_unary_op(self, expr: UnaryOp) -> Optional[TypeAnnotation]:
        """Генерира IR за unary операция."""
        operand_type = self._generate_expr(expr.operand)
        
        if expr.op == "не":
            self._emit(IRType.NOT, source_line=expr.line)
            return TypeAnnotation("булев")
        elif expr.op == "-":
            self._emit(IRType.UNARY_MINUS, source_line=expr.line)
            return operand_type  # Типът остава същият
        
        return None
    
    def _generate_call(self, expr: Call) -> Optional[TypeAnnotation]:
        """Генерира IR за function call."""
        # Проверка дали е binary операция (оператор като име на функция)
        # Парсерът генерира Call(Name("__binop__+"), [left, right]) за binary операции
        if isinstance(expr.func, Name) and len(expr.args) == 2:
            op_name = expr.func.id
            
            # Проверка за __binop__ префикс
            if op_name.startswith("__binop__"):
                op_name = op_name[9:]  # Премахни "__binop__" префикса
            
            op_map = {
                "+": IRType.ADD,
                "-": IRType.SUB,
                "*": IRType.MUL,
                "/": IRType.DIV,
                "%": IRType.MOD,
                "==": IRType.EQ,
                "!=": IRType.NE,
                "<": IRType.LT,
                "<=": IRType.LE,
                ">": IRType.GT,
                ">=": IRType.GE,
                "и": IRType.AND,
                "или": IRType.OR,
            }
            
            if op_name in op_map:
                # Binary операция - генерирай левия и десния операнд
                left_type = self._generate_expr(expr.args[0])
                right_type = self._generate_expr(expr.args[1])
                
                # Генерирай операцията
                ir_op = op_map[op_name]
                self._emit(ir_op, source_line=expr.line)
                
                # Определи типа на резултата
                if op_name in ("==", "!=", "<", "<=", ">", ">=", "и", "или"):
                    return TypeAnnotation("булев")
                elif op_name in ("+", "-", "*", "/", "%"):
                    # Аритметични операции - типът зависи от операндите
                    if left_type and left_type.type_name == "число" and right_type and right_type.type_name == "число":
                        return TypeAnnotation("число")
                    elif left_type and left_type.type_name == "низ" and right_type and right_type.type_name == "низ" and op_name == "+":
                        return TypeAnnotation("низ")
                    # По подразбиране връщаме число
                    return TypeAnnotation("число")
        
        # Проверка дали е unary операция
        if isinstance(expr.func, Name) and len(expr.args) == 1:
            op_name = expr.func.id
            if op_name == "__unary__-":
                operand_type = self._generate_expr(expr.args[0])
                self._emit(IRType.UNARY_MINUS, source_line=expr.line)
                return operand_type  # Типът остава същият
        
        # Обикновен function call
        # Генерирай аргументите
        for arg in expr.args:
            self._generate_expr(arg)
        
        # Генерирай функцията
        func_type = self._generate_expr(expr.func)
        
        # CALL инструкция
        self._emit(IRType.CALL, len(expr.args), source_line=expr.line)
        
        # Типът на резултата зависи от функцията
        # За сега връщаме None (неизвестен тип)
        return None
    
    def _generate_list(self, expr: ListExpr) -> Optional[TypeAnnotation]:
        """Генерира IR за list expression."""
        # Генерирай елементите
        for element in expr.elements:
            self._generate_expr(element)
        
        # BUILD_LIST инструкция
        self._emit(IRType.BUILD_LIST, len(expr.elements), source_line=expr.line)
        
        return TypeAnnotation("списък")
    
    def _generate_dict(self, expr: DictExpr) -> Optional[TypeAnnotation]:
        """Генерира IR за dict expression."""
        # Генерирай key-value двойките
        for key, value in expr.entries:
            self._generate_expr(key)
            self._generate_expr(value)
        
        # BUILD_DICT инструкция
        self._emit(IRType.BUILD_DICT, len(expr.entries), source_line=expr.line)
        
        return TypeAnnotation("речник")
    
    def _generate_attribute_access(self, expr: AttributeAccess) -> Optional[TypeAnnotation]:
        """Генерира IR за attribute access."""
        self._generate_expr(expr.obj)
        # GET_ATTR инструкция (ще трябва да се добави в IRType)
        # За сега използваме placeholder
        return None
    
    def _generate_index_access(self, expr: Index) -> Optional[TypeAnnotation]:
        """Генерира IR за index access."""
        self._generate_expr(expr.obj)
        self._generate_expr(expr.index)
        # LOAD_SUBSCR инструкция (ще трябва да се добави в IRType)
        # За сега използваме placeholder
        return None
    
    def _generate_if(self, stmt: If) -> None:
        """Генерира IR за if statement."""
        self._generate_expr(stmt.condition)
        jump_false_pos = len(self.program.main_chunk)
        self._emit(IRType.JUMP_IF_FALSE, None, source_line=stmt.line)
        
        # Then блок
        for then_stmt in stmt.then_body:
            self._generate_stmt(then_stmt)
        
        jump_end_pos = len(self.program.main_chunk)
        self._emit(IRType.JUMP, None, source_line=stmt.line)
        
        # Patch jump_false
        self.program.main_chunk[jump_false_pos].arg = len(self.program.main_chunk)
        
        # Else блок (ако има)
        if stmt.else_body:
            for else_stmt in stmt.else_body:
                self._generate_stmt(else_stmt)
        
        # Patch jump_end
        self.program.main_chunk[jump_end_pos].arg = len(self.program.main_chunk)
    
    def _generate_while(self, stmt: While) -> None:
        """Генерира IR за while statement."""
        loop_start = len(self.program.main_chunk)
        
        self._generate_expr(stmt.condition)
        jump_false_pos = len(self.program.main_chunk)
        self._emit(IRType.JUMP_IF_FALSE, None, source_line=stmt.line)
        
        # Body
        for body_stmt in stmt.body:
            self._generate_stmt(body_stmt)
        
        # Jump back to start
        self._emit(IRType.JUMP, loop_start, source_line=stmt.line)
        
        # Patch jump_false
        loop_end = len(self.program.main_chunk)
        self.program.main_chunk[jump_false_pos].arg = loop_end
    
    def _generate_for(self, stmt: For) -> None:
        """Генерира IR за for statement."""
        self._generate_expr(stmt.iterable)
        self._emit(IRType.GET_ITER, source_line=stmt.line)
        
        loop_start = len(self.program.main_chunk)
        for_iter_pos = len(self.program.main_chunk)
        self._emit(IRType.FOR_ITER, None, source_line=stmt.line)
        
        # Store loop variable
        name_idx = self._add_name(stmt.variable)
        self._emit(IRType.STORE_VAR, name_idx, source_line=stmt.line)
        
        # Body
        for body_stmt in stmt.body:
            self._generate_stmt(body_stmt)
        
        # Jump back
        self._emit(IRType.JUMP, loop_start, source_line=stmt.line)
        
        # Patch FOR_ITER
        loop_end = len(self.program.main_chunk)
        self.program.main_chunk[for_iter_pos].arg = loop_end
    
    def _generate_function(self, stmt: Function) -> None:
        """Генерира IR за function definition."""
        # Генерирай параметрите
        params = []
        for param in stmt.params:
            param_name = param.name if hasattr(param, 'name') else param
            # Ако има типова анотация, използвай я; иначе fallback към "обект" (Any тип)
            if hasattr(param, 'type_annotation') and param.type_annotation:
                param_type = TypeAnnotation(param.type_annotation.type_name)
            else:
                # Fallback към "обект" тип при липса на анотация (lenient режим)
                param_type = TypeAnnotation("обект")
            params.append((param_name, param_type))
        
        # Запази текущите constants и names за функцията
        old_constants = list(self.program.constants)
        old_names = list(self.program.names)
        
        # Генерирай body
        func_instructions = []
        old_chunk = self.program.main_chunk
        self.program.main_chunk = func_instructions
        
        # Изчисти constants и names за функцията (ще се попълнят от body)
        func_constants_start = len(self.program.constants)
        func_names_start = len(self.program.names)
        
        for body_stmt in stmt.body:
            self._generate_stmt(body_stmt)
        
        # Извлечи constants и names, добавени в функцията
        func_constants = self.program.constants[func_constants_start:]
        func_names = self.program.names[func_names_start:]
        
        # Връщане към основния chunk и възстановяване на constants/names
        self.program.main_chunk = old_chunk
        # Запазваме constants и names, защото могат да се използват и в основния chunk
        
        # Създай функция
        return_type = TypeAnnotation("число")  # TODO: вземи от return type annotation
        func = TypedIRFunction(
            name=stmt.name,
            params=params,
            return_type=return_type,
            instructions=func_instructions,
        )
        
        # Запази constants и names за функцията
        func.constants = func_constants
        func.names = func_names
        
        self.program.functions[stmt.name] = func
        
        # Генерирай инструкции за регистриране на функцията в глобалния scope
        # Функцията ще се компилира в Code обект в бекенда
        # Временно решение: добави placeholder инструкция, която бекендът ще замени
        # с MAKE_FUNCTION + STORE_NAME
        name_idx = self._add_name(stmt.name)
        # Използваме специален аргумент за да маркираме, че това е функция
        self._emit(IRType.LOAD_CONST, f"__FUNCTION__{stmt.name}", source_line=stmt.line)
        self._emit(IRType.STORE_VAR, name_idx, source_line=stmt.line)
    
    def _emit(self, op: IRType, arg: Optional[Any] = None, source_line: Optional[int] = None) -> None:
        """Добавя IR инструкция."""
        instr = TypedIRInstruction(op, arg, source_line=source_line)
        self.program.main_chunk.append(instr)
    
    def _add_const(self, value: Any) -> int:
        """Добавя константа и връща индекса."""
        if value in self.program.constants:
            return self.program.constants.index(value)
        self.program.constants.append(value)
        return len(self.program.constants) - 1
    
    def _add_name(self, name: str) -> int:
        """Добавя име и връща индекса."""
        if name in self.program.names:
            return self.program.names.index(name)
        self.program.names.append(name)
        return len(self.program.names) - 1
    
    def _get_type_info(self, name: str) -> TypeAnnotation:
        """Връща типова информация за променлива."""
        # Проверка в global_types
        if name in self.program.global_types:
            return self.program.global_types[name]
        
        # Проверка в type_checker
        if hasattr(self.type_checker, 'type_env') and name in self.type_checker.type_env:
            type_info = self.type_checker.type_env[name]
            return TypeAnnotation(type_info.type_name, is_inferred=type_info.is_inferred)
        
        # По подразбиране неизвестен тип
        return TypeAnnotation("неизвестен")
    
    def _type_annotation_from_ast(self, ann) -> TypeAnnotation:
        """Конвертира AST type annotation към TypeAnnotation."""
        # TODO: Имплементирай пълна конверсия
        return TypeAnnotation("число")

