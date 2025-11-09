from __future__ import annotations
from typing import Union

from .lexer import Tok
from .zhar_ast import (
    Program, Statement,
    Number, String, Name, BinaryOp, UnaryOp,
    Assignment, Print, If, While, Function, Return, Call,
    Index, Slice, Import, Let, For
)


class Parser:
    def __init__(self, tokens: list[Tok]):
        self.toks = tokens
        self.i = 0

    def _at(self, k: str) -> bool:
        return self.i < len(self.toks) and self.toks[self.i].kind == k

    def _sym(self, ch: str) -> Tok:
        if not (self._at("SYM") and self.toks[self.i].value == ch):
            raise SyntaxError(f"Очаквах символ {ch!r} при токен {self.i}")
        t = self.toks[self.i]
        self.i += 1
        return t

    def _take(self, k: str) -> Tok:
        if not self._at(k):
            raise SyntaxError(f"Очаквах {k} при токен {self.i}")
        t = self.toks[self.i]
        self.i += 1
        return t

    def _peek(self) -> Tok | None:
        return self.toks[self.i] if self.i < len(self.toks) else None

    def _peek_value(self) -> str:
        """Safely get the value of the current token, or empty string if None."""
        token = self._peek()
        return token.value if token else ""
    
    def _peek_safe(self) -> Tok:
        """Safely get the current token, raises if None."""
        if self.i >= len(self.toks):
            raise SyntaxError(f"Очаквах токен при позиция {self.i}")
        return self.toks[self.i]

    def parse(self) -> Program:
        stmts = []
        while self.i < len(self.toks):
            stmts.append(self.statement())
            if self._at("SYM") and self.toks[self.i].value == ";":
                self.i += 1
        return Program(stmts)

    def statement(self) -> Statement:
        if self._at("KW_PRINT") or self._at("KW_SHOW"):
            return self.print_stmt()
        elif self._at("KW_IF") or self._at("KW_WHEN"):
            return self.if_stmt()
        elif self._at("KW_WHILE") or self._at("KW_LOOP"):
            return self.while_stmt()
        elif self._at("KW_FOR"):
            return self.for_stmt()
        elif self._at("KW_FUNC"):
            return self.function_def()
        elif self._at("KW_RETURN"):
            return self.return_stmt()
        elif self._at("KW_IMPORT"):
            return self.import_stmt()
        elif self._at("KW_LET"):
            return self.let_stmt()
        elif self._at("ID"):
            result = self.assignment_or_call()
            # Call е Expression, не Statement - трябва да го обвием
            if isinstance(result, Call):
                # За сега, Call като statement е просто израз statement
                # В бъдеще може да създадем CallStatement
                return Assignment("_", result)  # Временна заглушка
            return result
        raise SyntaxError("Очаквах израз")

    def print_stmt(self) -> Print:
        # Поддръжка за KW_PRINT и KW_SHOW
        if self._at("KW_PRINT"):
            self._take("KW_PRINT")
        else:
            self._take("KW_SHOW")
        
        # Поддръжка за печат(expr) и печат expr
        peek_token = self._peek()
        if self._at("SYM") and peek_token and peek_token.value == "(":
            self._sym("(")
            expr = self.expr()
            self._sym(")")
        else:
            # Без скоби
            expr = self.expr()
        return Print(expr)

    def if_stmt(self) -> If:
        self._take("KW_IF")
        condition = self.expr()
        then_body = []
        while not self._at("KW_END") and not self._at("KW_ELSE"):
            then_body.append(self.statement())
        else_body = []
        if self._at("KW_ELSE"):
            self._take("KW_ELSE")
            while not self._at("KW_END"):
                else_body.append(self.statement())
        self._take("KW_END")
        return If(condition, then_body, else_body if else_body else None)

    def while_stmt(self) -> While:
        self._take("KW_WHILE")
        condition = self.expr()
        body = []
        while not self._at("KW_END"):
            body.append(self.statement())
        self._take("KW_END")
        return While(condition, body)

    def function_def(self) -> Function:
        self._take("KW_FUNC")
        name = self._take("ID").value
        self._sym("(")
        params = []
        if self._at("ID"):
            params.append(self._take("ID").value)
            peek_token = self._peek()
            while self._at("SYM") and peek_token and peek_token.value == ",":
                self._sym(",")
                params.append(self._take("ID").value)
                peek_token = self._peek()
        self._sym(")")
        body = []
        while not self._at("KW_END"):
            body.append(self.statement())
        self._take("KW_END")
        return Function(name, params, body)

    def return_stmt(self) -> Return:
        self._take("KW_RETURN")
        value = self.expr() if not self._at("KW_END") else None
        return Return(value)
    
    def import_stmt(self) -> Import:
        """Парсира: импортирай "модул" или импортирай "модул" като псевдоним"""
        self._take("KW_IMPORT")
        # Очакваме string literal
        if self._at("STR"):
            module_tok = self._take("STR")
            module_name = module_tok.value.strip('"\'')
        else:
            # Или identifier
            module_tok = self._take("ID")
            module_name = module_tok.value if module_tok else ""
        
        alias = None
        if self._at("KW_AS"):
            self._take("KW_AS")
            alias_tok = self._take("ID")
            alias = alias_tok.value if alias_tok else None
        
        return Import(module_name, alias)
    
    def let_stmt(self) -> Let:
        """Парсира: нека име = стойност"""
        self._take("KW_LET")
        name_tok = self._take("ID")
        name = name_tok.value if name_tok else ""
        # = е OP токен, не SYM
        peek_token = self._peek()
        if self._at("OP") and peek_token and peek_token.value == "=":
            self._take("OP")
        else:
            raise SyntaxError("Очаквах = след име")
        value = self.expr()
        return Let(name, value)
    
    def for_stmt(self) -> For:
        """Парсира: за променлива в итеруем тогава ... край"""
        self._take("KW_FOR")
        var_tok = self._take("ID")
        self._take("KW_IN")
        iterable = self.expr()
        body = []
        while not self._at("KW_END"):
            body.append(self.statement())
        self._take("KW_END")
        return For(var_tok.value, iterable, body)

    def assignment_or_call(self) -> Union[Assignment, Call]:
        name = self._take("ID").value
        peek_token = self._peek()
        if self._at("OP") and peek_token and peek_token.value == "=":
            self._take("OP")
            return Assignment(name, self.expr())
        elif self._at("SYM") and peek_token and peek_token.value == "(":
            self._sym("(")
            args = []
            peek_token = self._peek()
            if not self._at("SYM") or not peek_token or peek_token.value != ")":
                args.append(self.expr())
                peek_token = self._peek()
                while self._at("SYM") and peek_token and peek_token.value == ",":
                    self._sym(",")
                    args.append(self.expr())
                    peek_token = self._peek()
            self._sym(")")
            return Call(name, args)
        raise SyntaxError("Очаквах = или (")

    def expr(self):
        return self.logic_or()

    def logic_or(self):
        left = self.logic_and()
        while self._at("KW_OR"):
            op = self._take("KW_OR").value
            right = self.logic_and()
            left = BinaryOp(left, op, right)
        return left

    def logic_and(self):
        left = self.equality()
        while self._at("KW_AND"):
            op = self._take("KW_AND").value
            right = self.equality()
            left = BinaryOp(left, op, right)
        return left

    def equality(self):
        left = self.comparison()
        peek_token = self._peek()
        while self._at("OP") and peek_token and peek_token.value in ["==", "!="]:
            op = self._take("OP").value
            right = self.comparison()
            left = BinaryOp(left, op, right)
            peek_token = self._peek()
        return left

    def comparison(self):
        left = self.term()
        peek_token = self._peek()
        while self._at("OP") and peek_token and peek_token.value in ["<", "<=", ">", ">="]:
            op = self._take("OP").value
            right = self.term()
            left = BinaryOp(left, op, right)
            peek_token = self._peek()
        return left

    def term(self):
        left = self.factor()
        peek_token = self._peek()
        while self._at("OP") and peek_token and peek_token.value in ["+", "-"]:
            op = self._take("OP").value
            right = self.factor()
            left = BinaryOp(left, op, right)
            peek_token = self._peek()
        return left

    def factor(self):
        left = self.unary()
        peek_token = self._peek()
        while self._at("OP") and peek_token and peek_token.value in ["*", "/", "%"]:
            op = self._take("OP").value
            right = self.unary()
            left = BinaryOp(left, op, right)
            peek_token = self._peek()
        return left

    def unary(self):
        peek_token = self._peek()
        if self._at("OP") and peek_token and peek_token.value == "-":
            op = self._take("OP").value
            expr = self.unary()
            return UnaryOp(op, expr)
        elif self._at("KW_NOT"):
            op = self._take("KW_NOT").value
            expr = self.unary()
            return UnaryOp(op, expr)
        return self.primary()

    def primary(self):
        expr = self._base_primary()

        # Обработка на индексация/срезове
        peek_token = self._peek()
        while self._at("SYM") and peek_token and peek_token.value == "[":
            self._sym("[")
            peek_token = self._peek()
            if self._at("SYM") and peek_token and peek_token.value == ":":
                # [:end] или [:end:step]
                start = None
                self._sym(":")
                peek_token = self._peek()
                if self._at("SYM") and peek_token and peek_token.value in [":", "]"]:
                    end = None
                else:
                    end = self.expr()

                step = None
                peek_token = self._peek()
                if self._at("SYM") and peek_token and peek_token.value == ":":
                    self._sym(":")
                    peek_token = self._peek()
                    if not (self._at("SYM") and peek_token and peek_token.value == "]"):
                        step = self.expr()

                self._sym("]")
                expr = Slice(expr, start, end, step)
            else:
                # [index] или [start:end] или [start:end:step]
                first = self.expr()
                peek_token = self._peek()
                if self._at("SYM") and peek_token and peek_token.value == ":":
                    # Срез
                    start = first
                    self._sym(":")
                    peek_token = self._peek()
                    if self._at("SYM") and peek_token and peek_token.value in [":", "]"]:
                        end = None
                    else:
                        end = self.expr()

                    step = None
                    peek_token = self._peek()
                    if self._at("SYM") and peek_token and peek_token.value == ":":
                        self._sym(":")
                        peek_token = self._peek()
                        if not (self._at("SYM") and peek_token and peek_token.value == "]"):
                            step = self.expr()

                    self._sym("]")
                    expr = Slice(expr, start, end, step)
                else:
                    # Индекс
                    self._sym("]")
                    expr = Index(expr, first)
            
            peek_token = self._peek()

        return expr

    def _base_primary(self):
        if self._at("STR"):
            t = self._take("STR")
            return String(t.value[1:-1])
        if self._at("NUM"):
            t = self._take("NUM")
            return Number(float(t.value))
        if self._at("ID"):
            name = self._take("ID").value
            peek_token = self._peek()
            if self._at("SYM") and peek_token and peek_token.value == "(":
                self._sym("(")
                args = []
                peek_token = self._peek()
                if not self._at("SYM") or not peek_token or peek_token.value != ")":
                    args.append(self.expr())
                    peek_token = self._peek()
                    while self._at("SYM") and peek_token and peek_token.value == ",":
                        self._sym(",")
                        args.append(self.expr())
                        peek_token = self._peek()
                self._sym(")")
                return Call(name, args)
            return Name(name)
        peek_token = self._peek()
        if self._at("SYM") and peek_token and peek_token.value == "(":
            self._sym("(")
            expr = self.expr()
            self._sym(")")
            return expr
        raise SyntaxError("Очаквах израз")
