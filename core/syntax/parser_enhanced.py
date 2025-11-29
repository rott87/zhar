"""
Enhanced Parser за Core Syntax
==============================

Подобрен парсер с:
- По-добра обработка на функции и блокове
- Подобрена обработка на оператори и приоритети
- По-добри синтактични правила
"""

from __future__ import annotations

from typing import List, Optional

from .ast import *
from .lexer import Tok, tokenize
from .error_handler import ErrorHandler, ParseErrorCode, Span
from .parser import Parser as BaseParser, ParseError


class EnhancedParser(BaseParser):
    """Подобрен парсер с по-добра обработка на сложни конструкции."""

    def parse_function(self) -> Function:
        """Парсира дефиниция на функция с подобрена обработка на грешки.

        Синтаксис: функция име([параметри]) [-> тип] { тело }

        Returns:
            Function AST node
        """
        func_tok = self.expect("FUNC")
        func_line = func_tok.line
        func_col = func_tok.col

        # Име на функцията
        if self.cur().kind != "IDENT":
            if self.error_handler:
                span = Span.from_token(self.cur())
                self.error_handler.missing_token(
                    (self.cur().line, self.cur().col),
                    "IDENT (име на функция)",
                    suggestion="Добавете име на функцията след 'функция'",
                )
                # Опитваме се да продължим с dummy име
                name = "_unknown_function"
            else:
                raise ParseError(
                    f"Очаква се име на функция на ред {func_line}, колона {func_col}"
                )
        else:
            name_tok = self.expect("IDENT")
            name = name_tok.value

        # Параметри
        params: List[Parameter] = []

        if self.cur().kind != "(":
            if self.error_handler:
                span = Span.from_token(self.cur())
                self.error_handler.missing_token(
                    (self.cur().line, self.cur().col),
                    "(",
                    suggestion="Добавете '(' след името на функцията",
                )
            else:
                raise ParseError(
                    f"Очаква се '(' след името на функцията на ред {func_line}, колона {func_col}"
                )
        else:
            self.expect("(")

        # Парсиране на параметри
        if self.cur().kind != ")":
            while True:
                # Име на параметъра
                if self.cur().kind != "IDENT":
                    if self.error_handler:
                        span = Span.from_token(self.cur())
                        self.error_handler.missing_token(
                            (self.cur().line, self.cur().col),
                            "IDENT (име на параметър)",
                            suggestion="Добавете име на параметър",
                        )
                        break
                    else:
                        raise ParseError(
                            f"Очаква се име на параметър на ред {self.cur().line}, колона {self.cur().col}"
                        )

                param_name_tok = self.expect("IDENT")
                param_name = param_name_tok.value

                # Опционална type annotation
                param_type: Optional[TypeAnnotation] = None
                if self.cur().kind == ":":
                    self.expect(":")
                    param_type = self._parse_type_annotation()

                params.append(
                    Parameter(
                        param_name_tok.line, param_name_tok.col, param_name, param_type
                    )
                )

                # Проверка за следващ параметър
                if self.cur().kind == ",":
                    self.expect(",")
                elif self.cur().kind == ")":
                    break
                else:
                    if self.error_handler:
                        span = Span.from_token(self.cur())
                        self.error_handler.unexpected_token(
                            self.cur(),
                            expected=", или )",
                            suggestion="Добавете ',' за следващ параметър или ')' за край на параметрите",
                        )
                        break
                    else:
                        raise ParseError(
                            f"Очаква се ',' или ')' на ред {self.cur().line}, колона {self.cur().col}"
                        )

        # Затваряща скоба
        if self.cur().kind != ")":
            if self.error_handler:
                span = Span.from_token(self.cur())
                self.error_handler.missing_token(
                    (self.cur().line, self.cur().col),
                    ")",
                    suggestion="Добавете ')' след параметрите",
                )
            else:
                raise ParseError(
                    f"Очаква се ')' на ред {self.cur().line}, колона {self.cur().col}"
                )
        else:
            self.expect(")")

        # Опционален return type
        return_type: Optional[TypeAnnotation] = None
        if self.cur().kind == "->":
            self.expect("->")
            return_type = self._parse_type_annotation()

        # Тяло на функцията
        body: List[Stmt] = []

        if self.cur().kind == "{":
            self.expect("{")
            while self.cur().kind != "}" and self.cur().kind != "EOF":
                if self.cur().kind == "}":
                    break
                try:
                    stmt = self.statement()
                    if stmt:
                        body.append(stmt)
                except ParseError:
                    if self.cur().kind == "}":
                        break
                    if self.error_handler:
                        self._recover_from_error()  # type: ignore[attr-defined]
                        continue
                    raise
                # Опционален ; след statement
                if self.cur().kind == ";":
                    self.expect(";")

            if self.cur().kind != "}":
                if self.error_handler:
                    span = Span.from_token(self.cur())
                    self.error_handler.missing_token(
                        (self.cur().line, self.cur().col),
                        "}",
                        suggestion="Добавете '}' за затваряне на тялото на функцията",
                    )
                else:
                    raise ParseError(
                        f"Очаква се '}}' на ред {self.cur().line}, колона {self.cur().col}"
                    )
            else:
                self.expect("}")
        else:
            # Без скоби - парсираме до END или "край"
            while self.cur().kind != "END" and self.cur().kind != "EOF":
                if self.cur().kind == "IDENT" and self.cur().value in (
                    "end",
                    "край",
                    "край функция",
                ):
                    break
                try:
                    stmt = self.statement()
                    if stmt:
                        body.append(stmt)
                except ParseError:
                    if self.cur().kind == "END" or (
                        self.cur().kind == "IDENT"
                        and self.cur().value in ("end", "край", "край функция")
                    ):
                        break
                    if self.error_handler:
                        self._recover_from_error()  # type: ignore[attr-defined]
                        continue
                    raise
                if self.accept(";", None):
                    pass

            # Пропускаме END или "край"
            if self.cur().kind == "END":
                self.expect("END")
            elif self.cur().kind == "IDENT" and self.cur().value in (
                "end",
                "край",
                "край функция",
            ):
                self.expect("IDENT")

        # Създаваме Function node
        func = Function(func_line, func_col, name, params, body, return_type)

        # Добавяме span
        if body:
            last_stmt = body[-1]
            func.span = Span(  # type: ignore[attr-defined]
                start_line=func_line,
                start_col=func_col,
                end_line=last_stmt.line,
                end_col=last_stmt.col,
            )

        return func

    def _parse_type_annotation(self) -> TypeAnnotation:
        """Парсира type annotation.

        Returns:
            TypeAnnotation AST node
        """
        if self.cur().kind != "IDENT":
            if self.error_handler:
                span = Span.from_token(self.cur())
                self.error_handler.add_error(
                    ParseErrorCode.INVALID_TYPE_ANNOTATION,
                    span,
                    "Невалидна type annotation",
                    expected="IDENT (име на тип)",
                    suggestion="Добавете име на тип (например 'цяло', 'низ', 'списък')",
                )
                # Връщаме dummy тип
                return TypeAnnotation(self.cur().line, self.cur().col, "неизвестен")
            else:
                raise ParseError(
                    f"Очаква се име на тип на ред {self.cur().line}, колона {self.cur().col}"
                )

        type_name_tok = self.expect("IDENT")
        type_name = type_name_tok.value

        # Проверка за generic типове (списък<тип>, речник<K, V>)
        generic_args: Optional[List[TypeAnnotation]] = None
        is_dict = False
        key_type: Optional[TypeAnnotation] = None
        value_type: Optional[TypeAnnotation] = None

        if self.cur().kind == "<":
            self.expect("<")

            # Проверка за речник
            if type_name == "речник" or type_name == "dict":
                is_dict = True
                key_type = self._parse_type_annotation()

                if self.cur().kind == ",":
                    self.expect(",")
                    value_type = self._parse_type_annotation()
                else:
                    if self.error_handler:
                        span = Span.from_token(self.cur())
                        self.error_handler.missing_token(
                            (self.cur().line, self.cur().col),
                            ",",
                            suggestion="Добавете ',' и типа на стойността за речник",
                        )
                    else:
                        raise ParseError(
                            f"Очаква се ',' на ред {self.cur().line}, колона {self.cur().col}"
                        )
            else:
                # Generic тип (списък<тип>)
                generic_args = [self._parse_type_annotation()]

            if self.cur().kind != ">":
                if self.error_handler:
                    span = Span.from_token(self.cur())
                    self.error_handler.missing_token(
                        (self.cur().line, self.cur().col),
                        ">",
                        suggestion="Добавете '>' за затваряне на generic тип",
                    )
                else:
                    raise ParseError(
                        f"Очаква се '>' на ред {self.cur().line}, колона {self.cur().col}"
                    )
            else:
                self.expect(">")

        return TypeAnnotation(
            type_name_tok.line,
            type_name_tok.col,
            type_name,
            generic_args=generic_args,
            is_dict=is_dict,
            key_type=key_type,
            value_type=value_type,
        )
