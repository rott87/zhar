from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Union

from .objects import BUILTIN_CLASSES, ZharClass, ZharObject
from .syntax.ast import AttributeAccess


# AST Класове
@dataclass
class Node:
    line: int
    col: int


@dataclass
class Expr(Node):
    pass


@dataclass
class Stmt(Node):
    pass


@dataclass
class Program(Node):
    statements: List[Stmt]


@dataclass
class Number(Expr):
    value: float


@dataclass
class String(Expr):
    value: str


@dataclass
class Name(Expr):
    value: str


@dataclass
class BinaryOp(Expr):
    left: Expr
    op: str
    right: Expr


@dataclass
class UnaryOp(Expr):
    op: str
    expr: Expr


@dataclass
class Assignment(Stmt):
    name: str
    value: Expr


@dataclass
class Print(Stmt):
    args: List[Expr]


@dataclass
class If(Stmt):
    condition: Expr
    then_body: List[Stmt]
    else_body: Optional[List[Stmt]] = None


@dataclass
class While(Stmt):
    condition: Expr
    body: List[Stmt]


@dataclass
class Function(Stmt):
    name: str
    params: List[str]
    body: List[Stmt]


@dataclass
class Return(Stmt):
    value: Optional[Expr] = None


@dataclass
class Call(Expr):
    name: str
    args: List[Expr]


# Лексически анализатор
@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int


class Lexer:
    KEYWORDS = {
        "печат": "PRINT",
        "функция": "FUNCTION",
        "край": "END",
        "ако": "IF",
        "иначе": "ELSE",
        "докато": "WHILE",
        "връщай": "RETURN",
        "и": "AND",
        "или": "OR",
        "не": "NOT",
    }

    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
        self.current_char = self.text[0] if text else None

    def error(self):
        raise Exception(
            f"Невалиден символ на ред {self.line}, колона {self.col}: {self.current_char}"
        )

    def advance(self):
        self.pos += 1
        if self.pos >= len(self.text):
            self.current_char = None
        else:
            if self.current_char == "\n":
                self.line += 1
                self.col = 1
            else:
                self.col += 1
            self.current_char = self.text[self.pos]

    def skip_whitespace(self):
        while self.current_char and self.current_char.isspace():
            self.advance()

    def skip_comment(self):
        while self.current_char and self.current_char != "\n":
            self.advance()

    def number(self):
        result = ""
        while self.current_char and (
            self.current_char.isdigit() or self.current_char == "."
        ):
            result += self.current_char
            self.advance()
        return float(result)

    def identifier(self):
        result = ""
        while self.current_char and (
            self.current_char.isalnum() or self.current_char == "_"
        ):
            result += self.current_char
            self.advance()
        return self.KEYWORDS.get(result, result)

    def get_next_token(self):
        while self.current_char:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char == "#":
                self.skip_comment()
                continue

            if self.current_char.isdigit():
                return Token("NUMBER", str(self.number()), self.line, self.col)

            if self.current_char.isalpha() or self.current_char == "_":
                value = self.identifier()
                if value in self.KEYWORDS.values():
                    return Token(value, value, self.line, self.col)
                return Token("IDENT", value, self.line, self.col)

            if self.current_char in "+-*/%":
                op = self.current_char
                self.advance()
                return Token("OP", op, self.line, self.col)

            if self.current_char in "<>=!":
                op = self.current_char
                self.advance()
                if self.current_char == "=":
                    op += self.current_char
                    self.advance()
                return Token("OP", op, self.line, self.col)

            if self.current_char in "()":
                tok = Token("PAREN", self.current_char, self.line, self.col)
                self.advance()
                return tok

            self.error()

        return Token("EOF", "", self.line, self.col)


# Парсер
class Parser:
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def error(self):
        raise Exception(
            f"Синтаксична грешка на ред {self.current_token.line}, колона {self.current_token.col}"
        )

    def eat(self, token_type: str):
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error()

    def program(self) -> Program:
        statements = []
        while self.current_token.type != "EOF":
            statements.append(self.statement())
        return Program(1, 1, statements)

    def statement(self) -> Stmt:  # type: ignore[return]
        token = self.current_token

        if token.type == "PRINT":
            return self.print_statement()  # type: ignore[attr-defined, no-any-return]
        elif token.type == "IF":
            return self.if_statement()  # type: ignore[attr-defined, no-any-return]
        elif token.type == "WHILE":
            return self.while_statement()  # type: ignore[attr-defined, no-any-return]
        elif token.type == "FUNCTION":
            return self.function_declaration()  # type: ignore[attr-defined, no-any-return]
        elif token.type == "RETURN":
            return self.return_statement()  # type: ignore[attr-defined, no-any-return]
        elif token.type == "IDENT":
            return self.assignment_or_call()  # type: ignore[attr-defined, no-any-return]
        else:
            self.error()

    # Имплементация на останалите методи за парсване...


# Интерпретатор
class Interpreter:
    def __init__(self):
        self.variables = {}
        # Добавяме вградените класове като променливи
        for class_name, cls in BUILTIN_CLASSES.items():
            self.variables[class_name] = cls
        # Добавяме вградени функции
        self.variables["печат"] = print

    def visit(self, node):
        method_name = f"visit_{type(node).__name__.lower()}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"Няма visitor метод за {type(node).__name__}")

    def visit_number(self, node: Number):
        return node.value

    def visit_string(self, node: String):
        return node.value

    def visit_name(self, node):
        # Проверяваме и двата типа Name структури
        name = getattr(node, "id", None) or getattr(node, "value", None)
        if name in self.variables:
            return self.variables[name]
        else:
            raise NameError(f"Неизвестно име: {name} @ {node.line}:{node.col}")

    def visit_attributeaccess(self, node):
        # Получаваме обекта
        obj = self.visit(node.obj)

        # Проверяваме дали е ZharObject
        if isinstance(obj, ZharObject):
            return obj.get_attr(node.attr)
        # Ако не е ZharObject, опитваме стандартен Python атрибут
        elif hasattr(obj, node.attr):
            return getattr(obj, node.attr)
        else:
            raise AttributeError(f"Обектът {obj} няма атрибут '{node.attr}'")

    def visit_binaryop(self, node: BinaryOp):
        left = self.visit(node.left)
        right = self.visit(node.right)

        if node.op == "+":
            return left + right
        elif node.op == "-":
            return left - right
        elif node.op == "*":
            return left * right
        elif node.op == "/":
            return left / right
        elif node.op == "%":
            return left % right
        elif node.op == "==":
            return left == right
        elif node.op == "!=":
            return left != right
        elif node.op == "<":
            return left < right
        elif node.op == ">":
            return left > right
        elif node.op == "<=":
            return left <= right
        elif node.op == ">=":
            return left >= right

    def visit_assign(self, node):
        self.variables[node.name] = self.visit(node.value)

    def visit_assignment(self, node: Assignment):
        self.variables[node.name] = self.visit(node.value)

    def visit_call(self, node):
        func_name = node.func
        args = [self.visit(arg) for arg in node.args]

        if func_name == "печат":
            print(*args)
        elif func_name in self.variables:
            # Функция/клас от променливите
            func = self.variables[func_name]
            if callable(func):
                return func(*args)
            else:
                raise TypeError(f"'{func_name}' не е функция")
        else:
            raise NameError(f"Неизвестна функция: {func_name}")

    def visit_print(self, node: Print):
        values = [self.visit(arg) for arg in node.args]
        print(*values)

    def visit_if(self, node: If):
        # Поддръжка и за condition и за cond атрибути
        cond = getattr(node, 'cond', None) or getattr(node, 'condition', None)
        if self.visit(cond):
            then_body = (
                getattr(node, 'then_body', None) or getattr(node, 'body', None) or []
            )
            for stmt in then_body:
                self.visit(stmt)
        else:
            else_body = getattr(node, 'else_body', None)
            if else_body:
                for stmt in else_body:
                    self.visit(stmt)

    def visit_while(self, node: While):
        # Поддръжка и за condition и за cond атрибути
        cond = getattr(node, 'cond', None) or getattr(node, 'condition', None)
        while self.visit(cond):
            body = getattr(node, 'body', None) or []
            for stmt in body:
                self.visit(stmt)

    def visit_assign(self, node):  # type: ignore[no-redef]
        # Изчисляваме стойността
        value = self.visit(node.value)
        # Присвояваме я на променливата
        self.variables[node.name] = value
        return value

    def visit_call(self, node):  # type: ignore[no-redef]
        # Проверяваме дали е binop оператор
        from .syntax.ast import Name

        if isinstance(node.func, Name) and node.func.id.startswith("__binop__"):
            # Извличаме оператора
            op = node.func.id[9:]  # Премахваме "__binop__" префикса
            if len(node.args) != 2:
                raise TypeError(f"Binop оператор '{op}' изисква 2 аргумента")

            left = self.visit(node.args[0])
            right = self.visit(node.args[1])

            # Изпълняваме операцията
            if op == "+":
                return left + right
            elif op == "-":
                return left - right
            elif op == "*":
                return left * right
            elif op == "/":
                return left / right
            elif op == "%":
                return left % right
            elif op == "==":
                return left == right
            elif op == "!=":
                return left != right
            elif op == "<":
                return left < right
            elif op == "<=":
                return left <= right
            elif op == ">":
                return left > right
            elif op == ">=":
                return left >= right
            elif op == "и":
                return left and right
            elif op == "или":
                return left or right
            else:
                raise NameError(f"Неподдържан binop оператор: {op}")

        # Получаваме функцията/класа
        if isinstance(node.func, str):
            func = self.variables.get(node.func)
        elif isinstance(node.func, Name):
            func_name = node.func.id
            func = self.variables.get(func_name)
            if func is None:
                raise NameError(f"Неизвестно име: {func_name} @ {node.line}:{node.col}")
        else:
            func = self.visit(node.func)

        # Обработваме аргументите
        kwargs = {}
        args = []

        for arg in node.args:
            # Проверяваме дали е keyword argument (= операция)
            if (
                hasattr(arg, "func")
                and arg.func == "__binop__="
                and len(arg.args) == 2
                and hasattr(arg.args[0], "id")
            ):
                # Извличаме името на параметъра и стойността
                param_name = arg.args[0].id
                param_value = self.visit(arg.args[1])
                kwargs[param_name] = param_value
            else:
                args.append(self.visit(arg))

        # Ако е ZharClass, създаваме инстанция
        from .objects import ZharClass

        if isinstance(func, ZharClass):
            return func(**kwargs) if kwargs else func(*args)

        # Ако е обикновена функция
        elif callable(func):
            return func(*args, **kwargs) if kwargs else func(*args)
        else:
            raise TypeError(f"'{func}' не може да се извиква")

    def visit_program(self, node):
        result = None
        # Проверяваме и двата типа Program структури
        statements = getattr(node, "statements", None) or getattr(node, "body", [])
        for stmt in statements:
            result = self.visit(stmt)
        return result

    def visit_exprstmt(self, node):
        return self.visit(node.expr)

    def interpret(self, tree):
        return self.visit(tree)


# Alias за обратна съвместимост със старите тестове
# Някои тестове очакват BGInterpreter вместо Interpreter
BGInterpreter = Interpreter
