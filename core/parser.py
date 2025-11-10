from __future__ import annotations

from .lexer import Tok
from .zhar_ast import (
    Assignment,
    BinaryOp,
    Call,
    For,
    Function,
    If,
    Import,
    Index,
    Let,
    Name,
    Number,
    Print,
    Program,
    Return,
    Slice,
    Statement,
    String,
    UnaryOp,
    While,
)


class Parser:
    def __init__(self, tokens: list[Tok]):
        self.toks = tokens
        self.i = 0

    def _at(self, k: str) -> bool:
        return self.i < len(self.toks) and self.toks[self.i].kind == k

    def _sym(self, ch: str) -> Tok:
        if not (self._at("SYM") and self.toks[self.i].value == ch):
            error = SyntaxError(f"Очаквах символ {ch!r} при токен {self.i}")
            # Автоматично докладване на грешки
            try:
                from zhar_lib import report_error
                report_error(error, {"component": "Parser", "operation": "_sym", "expected": ch, "token_index": self.i})
            except Exception:
                pass
            raise error
        t = self.toks[self.i]
        self.i += 1
        return t

    def _take(self, k: str) -> Tok:
        if not self._at(k):
            error = SyntaxError(f"Очаквах {k} при токен {self.i}")
            # Автоматично докладване на грешки
            try:
                from zhar_lib import report_error
                report_error(error, {"component": "Parser", "operation": "_take", "expected": k, "token_index": self.i})
            except Exception:
                pass
            raise error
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
        """Safely get the current token, raising an error if None."""
        token = self._peek()
        if token is None:
            raise SyntaxError(f"Неочакван край на токените при индекс {self.i}")
        return token

    def parse(self) -> Program:
        stmts = []
        while self.i < len(self.toks):
            stmts.append(self.statement())
            if self._at("SYM") and self.toks[self.i].value == ";":
                self.i += 1
        return Program(stmts)

    def statement(self) -> Statement:
        if self._at("KW_PRINT"):
            return self.print_stmt()
        elif self._at("KW_IF"):
            return self.if_stmt()
        elif self._at("KW_WHILE"):
            return self.while_stmt()
        elif self._at("KW_FUNC"):
            return self.function_def()
        elif self._at("KW_RETURN"):
            return self.return_stmt()
        elif self._at("KW_IMPORT"):
            return self.import_stmt()
        elif self._at("KW_LET"):
            return self.let_stmt()
        elif self._at("KW_FOR"):
            return self.for_stmt()
        elif self._at("ID"):
            return self.assignment_or_call()
        raise SyntaxError("Очаквах израз")

    def print_stmt(self) -> Print:
        self._take("KW_PRINT")
        self._sym("(")
        expr = self.expr()
        self._sym(")")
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
            while self._at("SYM") and self._peek_safe().value == ",":
                self._sym(",")
                params.append(self._take("ID").value)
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
        """Импортиране: импортирай "модул" [като псевдоним]"""
        self._take("KW_IMPORT")
        if not self._at("STR"):
            raise SyntaxError("Очаквах string literal за модул при импортиране")
        module = self._take("STR").value
        # Премахваме кавичките
        if len(module) >= 2 and module[0] == module[-1] and module[0] in ('"', "'"):
            module = module[1:-1]
        alias = None
        if self._at("KW_AS"):
            self._take("KW_AS")
            if not self._at("ID"):
                raise SyntaxError("Очаквах identifier за псевдоним след 'като'")
            alias = self._take("ID").value
        return Import(module, alias)

    def let_stmt(self) -> Let:
        """Декларация: нека име = стойност"""
        self._take("KW_LET")
        if not self._at("ID"):
            raise SyntaxError("Очаквах identifier след 'нека'")
        name = self._take("ID").value
        if not (self._at("OP") and self._peek_safe().value == "="):
            raise SyntaxError("Очаквах '=' след identifier в 'нека' statement")
        self._take("OP")
        value = self.expr()
        return Let(name, value)

    def for_stmt(self) -> For:
        """Цикъл: за променлива в итеруем ... край"""
        self._take("KW_FOR")
        if not self._at("ID"):
            raise SyntaxError("Очаквах identifier след 'за'")
        variable = self._take("ID").value
        if not self._at("KW_IN"):
            raise SyntaxError("Очаквах 'в' след identifier в 'за' statement")
        self._take("KW_IN")
        iterable = self.expr()
        body = []
        while not self._at("KW_END"):
            if self.i >= len(self.toks):
                raise SyntaxError("Незавършен 'за' цикъл (липсва 'край')")
            body.append(self.statement())
        self._take("KW_END")
        return For(variable, iterable, body)

    def assignment_or_call(self) -> Statement:
        name = self._take("ID").value
        if self._at("OP") and self._peek_safe().value == "=":
            self._take("OP")
            return Assignment(name, self.expr())
        elif self._at("SYM") and self._peek_safe().value == "(":
            self._sym("(")
            args = []
            if not self._at("SYM") or self._peek_safe().value != ")":
                args.append(self.expr())
                while self._at("SYM") and self._peek_safe().value == ",":
                    self._sym(",")
                    args.append(self.expr())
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
        while self._at("OP") and self._peek_safe().value in ["==", "!="]:
            op = self._take("OP").value
            right = self.comparison()
            left = BinaryOp(left, op, right)
        return left

    def comparison(self):
        left = self.term()
        while self._at("OP") and self._peek_safe().value in ["<", "<=", ">", ">="]:
            op = self._take("OP").value
            right = self.term()
            left = BinaryOp(left, op, right)
        return left

    def term(self):
        left = self.factor()
        while self._at("OP") and self._peek_safe().value in ["+", "-"]:
            op = self._take("OP").value
            right = self.factor()
            left = BinaryOp(left, op, right)
        return left

    def factor(self):
        left = self.unary()
        while self._at("OP") and self._peek_safe().value in ["*", "/", "%"]:
            op = self._take("OP").value
            right = self.unary()
            left = BinaryOp(left, op, right)
        return left

    def unary(self):
        if self._at("OP") and self._peek_safe().value == "-":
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
        while self._at("SYM") and self._peek_safe().value == "[":
            self._sym("[")
            if self._at("SYM") and self._peek_safe().value == ":":
                # [:end] или [:end:step]
                start = None
                self._sym(":")
                if self._at("SYM") and self._peek_safe().value in [":", "]"]:
                    end = None
                else:
                    end = self.expr()

                step = None
                if self._at("SYM") and self._peek_safe().value == ":":
                    self._sym(":")
                    if not (self._at("SYM") and self._peek_safe().value == "]"):
                        step = self.expr()

                self._sym("]")
                expr = Slice(expr, start, end, step)
            else:
                # [index] или [start:end] или [start:end:step]
                first = self.expr()
                if self._at("SYM") and self._peek_safe().value == ":":
                    # Срез
                    start = first
                    self._sym(":")
                    if self._at("SYM") and self._peek_safe().value in [":", "]"]:
                        end = None
                    else:
                        end = self.expr()

                    step = None
                    if self._at("SYM") and self._peek_safe().value == ":":
                        self._sym(":")
                        if not (self._at("SYM") and self._peek_safe().value == "]"):
                            step = self.expr()

                    self._sym("]")
                    expr = Slice(expr, start, end, step)
                else:
                    # Индекс
                    self._sym("]")
                    expr = Index(expr, first)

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
            if self._at("SYM") and self._peek_safe().value == "(":
                self._sym("(")
                args = []
                if not self._at("SYM") or self._peek_safe().value != ")":
                    args.append(self.expr())
                    while self._at("SYM") and self._peek_safe().value == ",":
                        self._sym(",")
                        args.append(self.expr())
                self._sym(")")
                return Call(name, args)
            return Name(name)
        if self._at("SYM") and self._peek_safe().value == "(":
            self._sym("(")
            expr = self.expr()
            self._sym(")")
            return expr
        raise SyntaxError("Очаквах израз")
