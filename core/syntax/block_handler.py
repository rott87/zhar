"""
Block Handler за Core Syntax
============================

Подобрена обработка на блокове с:
- Вложени блокове
- Правилна обработка на скоби
- Error recovery за незатворени блокове
"""

from __future__ import annotations

from typing import List, Optional
from .ast import Stmt, Block
from .error_handler import ErrorHandler, ParseError, ParseErrorCode, Span
from .parser import Parser


class BlockHandler:
    """Handler за обработка на блокове."""

    def __init__(self, parser: Parser):
        """Инициализира block handler.

        Args:
            parser: Парсерът
        """
        self.parser = parser
        self.error_handler = parser.error_handler

    def parse_block(self, require_braces: bool = False) -> Block:
        """Парсира блок от statements.

        Args:
            require_braces: Дали скобите са задължителни

        Returns:
            Block AST node
        """
        start_line = self.parser.cur().line
        start_col = self.parser.cur().col

        body: List[Stmt] = []

        # Проверяваме дали има отваряща скоба
        has_braces = self.parser.cur().kind == "{"

        if require_braces and not has_braces:
            if self.error_handler:
                span = Span.from_token(self.parser.cur())
                self.error_handler.missing_token(
                    (self.parser.cur().line, self.parser.cur().col),
                    "{",
                    suggestion="Добавете '{' за начало на блок",
                )
            else:
                raise ParseError(  # type: ignore[misc, call-arg]
                    f"Очаква се '{{' на ред {start_line}, колона {start_col}"  # type: ignore[arg-type]
                )

        if has_braces:
            self.parser.expect("{")

        # Парсираме statements до затваряща скоба или END
        while True:
            # Проверка за край на блока
            if has_braces:
                if self.parser.cur().kind == "}":
                    break
            else:
                # Без скоби - проверяваме за END или ключови думи
                if self.parser.cur().kind == "END":
                    break
                if self.parser.cur().kind == "IDENT":
                    end_keywords = (
                        "end",
                        "край",
                        "край ако",
                        "край функция",
                        "край докато",
                        "край за",
                    )
                    if self.parser.cur().value in end_keywords:
                        break

            # Проверка за EOF
            if self.parser.cur().kind == "EOF":
                if has_braces:
                    if self.error_handler:
                        span = Span.from_token(self.parser.cur())
                        self.error_handler.add_error(
                            ParseErrorCode.MISSING_BLOCK_END,
                            span,
                            "Липсва затваряща скоба '}'",
                            suggestion="Добавете '}' за затваряне на блока",
                        )
                    else:
                        raise ParseError(  # type: ignore[misc, call-arg]
                            f"Незатворен блок - липсва '}}' на ред {start_line}, колона {start_col}"  # type: ignore[arg-type]
                        )
                break

            # Парсираме statement
            try:
                stmt = self.parser.statement()
                if stmt:
                    body.append(stmt)
            except ParseError:  # type: ignore[misc]
                if self.error_handler:
                    self.parser._recover_from_error()  # type: ignore[attr-defined]
                    continue
                raise

            # Опционален ; след statement
            if self.parser.cur().kind == ";":
                self.parser.expect(";")

        # Затваряща скоба
        if has_braces:
            if self.parser.cur().kind != "}":
                if self.error_handler:
                    span = Span.from_token(self.parser.cur())
                    self.error_handler.missing_token(
                        (self.parser.cur().line, self.parser.cur().col),
                        "}",
                        suggestion="Добавете '}' за затваряне на блока",
                    )
                else:
                    raise ParseError(  # type: ignore[misc, call-arg]
                        f"Очаква се '}}' на ред {self.parser.cur().line}, колона {self.parser.cur().col}"  # type: ignore[arg-type]
                    )
            else:
                self.parser.expect("}")
        else:
            # Пропускаме END или ключова дума
            if self.parser.cur().kind == "END":
                self.parser.expect("END")
            elif self.parser.cur().kind == "IDENT":
                end_keywords = (
                    "end",
                    "край",
                    "край ако",
                    "край функция",
                    "край докато",
                    "край за",
                )
                if self.parser.cur().value in end_keywords:
                    self.parser.expect("IDENT")

        # Създаваме Block node
        end_line = self.parser.cur().line if body else start_line
        end_col = self.parser.cur().col if body else start_col

        block = Block(start_line, start_col, body)
        block.span = Span(start_line, start_col, end_line, end_col)  # type: ignore[attr-defined]

        return block

    def parse_nested_blocks(self, depth: int = 0) -> List[Block]:
        """Парсира вложени блокове.

        Args:
            depth: Дълбочина на вложеност

        Returns:
            Списък от блокове
        """
        blocks: List[Block] = []

        while self.parser.cur().kind == "{":
            block = self.parse_block(require_braces=True)
            blocks.append(block)

            # Проверка за следващ вложен блок
            if self.parser.cur().kind == "{":
                nested = self.parse_nested_blocks(depth + 1)
                blocks.extend(nested)
            else:
                break

        return blocks
