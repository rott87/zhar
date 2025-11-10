from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Node:
    pass


@dataclass
class Expression(Node):
    pass


@dataclass
class Statement(Node):
    pass


@dataclass
class Program(Node):
    statements: list[Statement]


@dataclass
class Number(Expression):
    value: float


@dataclass
class String(Expression):
    value: str


@dataclass
class Name(Expression):
    value: str


@dataclass
class BinaryOp(Expression):
    left: Expression
    op: str
    right: Expression


@dataclass
class UnaryOp(Expression):
    op: str
    expr: Expression


@dataclass
class Assignment(Statement):
    name: str
    value: Expression


@dataclass
class Print(Statement):
    expr: Expression


@dataclass
class If(Statement):
    condition: Expression
    then_body: list[Statement]
    else_body: list[Statement] | None = None


@dataclass
class While(Statement):
    condition: Expression
    body: list[Statement]


@dataclass
class Function(Statement):
    name: str
    params: list[str]
    body: list[Statement]


@dataclass
class Return(Statement):
    value: Expression | None = None


@dataclass
class Call(Expression):
    name: str
    args: list[Expression]


@dataclass
class Index(Expression):
    """Индексация: obj[index]."""

    obj: Expression
    index: Expression


@dataclass
class Slice(Expression):
    """Срез: obj[start:end:step]."""

    obj: Expression
    start: Expression | None = None
    end: Expression | None = None
    step: Expression | None = None


@dataclass
class Import(Statement):
    """Импортиране: импортирай "модул" или импортирай "модул" като псевдоним."""

    module: str
    alias: str | None = None


@dataclass
class Let(Statement):
    """Декларация: нека име = стойност."""

    name: str
    value: Expression


@dataclass
class For(Statement):
    """Цикъл: за променлива в итеруем тогава ... край."""

    variable: str
    iterable: Expression
    body: list[Statement]
