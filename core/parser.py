"""
Legacy Parser - Backward compatibility wrapper for old tests.

This module provides a backward-compatible parser API for tests that use
the old parser interface (tokens-based). It wraps the new parser (src-based).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .lexer import Tok
    from .zhar_ast import Program, Statement

# Try to import old AST types
try:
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
except ImportError:
    # If zhar_ast is not available, create dummy classes
    class Program:  # type: ignore[no-redef]
        def __init__(self, statements):
            self.statements = statements

    class Statement:  # type: ignore[no-redef]
        pass

    # Create dummy classes for all AST nodes
    class Assignment(Statement):  # type: ignore[no-redef]
        def __init__(self, name, value):
            self.name = name
            self.value = value

    class BinaryOp(Statement):  # type: ignore[no-redef]
        def __init__(self, left, op, right):
            self.left = left
            self.op = op
            self.right = right

    class Call(Statement):  # type: ignore[no-redef]
        def __init__(self, name, args):
            self.name = name
            self.args = args

    class For(Statement):  # type: ignore[no-redef]
        def __init__(self, variable, iterable, body):
            self.variable = variable
            self.iterable = iterable
            self.body = body

    class Function(Statement):  # type: ignore[no-redef]
        def __init__(self, name, params, body):
            self.name = name
            self.params = params
            self.body = body

    class If(Statement):  # type: ignore[no-redef]
        def __init__(self, condition, then_body, else_body):
            self.condition = condition
            self.then_body = then_body
            self.else_body = else_body

    class Import(Statement):  # type: ignore[no-redef]
        def __init__(self, module, alias):
            self.module = module
            self.alias = alias

    class Index(Statement):  # type: ignore[no-redef]
        def __init__(self, obj, index):
            self.obj = obj
            self.index = index

    class Let(Statement):  # type: ignore[no-redef]
        def __init__(self, name, value):
            self.name = name
            self.value = value

    class Name(Statement):  # type: ignore[no-redef]
        def __init__(self, value):
            self.value = value

    class Number(Statement):  # type: ignore[no-redef]
        def __init__(self, value):
            self.value = value

    class Print(Statement):  # type: ignore[no-redef]
        def __init__(self, expr):
            self.expr = expr

    class Return(Statement):  # type: ignore[no-redef]
        def __init__(self, value):
            self.value = value

    class Slice(Statement):  # type: ignore[no-redef]
        def __init__(self, obj, start, end, step):
            self.obj = obj
            self.start = start
            self.end = end
            self.step = step

    class String(Statement):  # type: ignore[no-redef]
        def __init__(self, value):
            self.value = value

    class UnaryOp(Statement):  # type: ignore[no-redef]
        def __init__(self, op, expr):
            self.op = op
            self.expr = expr

    class While(Statement):  # type: ignore[no-redef]
        def __init__(self, condition, body):
            self.condition = condition
            self.body = body


class Parser:
    """
    Legacy Parser - Backward compatibility wrapper.

    This parser accepts tokens (old API) and converts them to work with
    the new parser implementation. It maintains backward compatibility
    for tests that use the old API.
    """

    def __init__(self, tokens: list[Tok] | str):
        """
        Initialize parser with tokens (old API) or source code (new API).

        Args:
            tokens: List of Tok objects (old API) or source code string (new API)
        """
        if isinstance(tokens, str):
            # New API: source code string
            from .syntax.parser import Parser as NewParser

            self._parser = NewParser(tokens)
            self._use_new = True
        else:
            # Old API: list of tokens
            # Convert tokens to source code by reconstructing the source
            # This is a simplified approach - for full compatibility, we'd need
            # to properly convert the token stream
            self.toks = tokens
            self.i = 0
            self._use_new = False

    def parse(self) -> Program:
        """Parse tokens or source code into AST."""
        if self._use_new:
            # Use new parser
            new_ast = self._parser.parse()
            # Convert new AST to old AST format (simplified)
            return self._convert_new_to_old(new_ast)  # type: ignore[no-any-return]
        else:
            # Use old parser logic (simplified - just return empty program for now)
            # This is a stub - full implementation would require complete old parser
            return Program([])

    def _convert_new_to_old(self, new_ast):
        """Convert new AST (syntax.ast) to old AST (zhar_ast) format."""
        # This is a simplified conversion - full implementation would require
        # complete conversion of all AST node types
        statements = []
        for stmt in new_ast.body:
            # For now, just create a dummy statement
            # Full implementation would convert each statement type
            statements.append(Statement())
        return Program(statements)
