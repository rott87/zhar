from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Union


class Node:
    ...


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
    statements: List[Statement]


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
    then_body: List[Statement]
    else_body: Optional[List[Statement]] = None


@dataclass
class While(Statement):
    condition: Expression
    body: List[Statement]


@dataclass
class Function(Statement):
    name: str
    params: List[str]
    body: List[Statement]


@dataclass
class Return(Statement):
    value: Optional[Expression] = None


@dataclass
class Call(Expression):
    name: str
    args: List[Expression]


@dataclass
class Index(Expression):
    """Индексация: obj[index]"""

    obj: Expression
    index: Expression


@dataclass
class Slice(Expression):
    """Срез: obj[start:end:step]"""

    obj: Expression
    start: Optional[Expression] = None
    end: Optional[Expression] = None
    step: Optional[Expression] = None
