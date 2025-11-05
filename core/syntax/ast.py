from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class Node:
    line: int
    col: int


@dataclass
class Program(Node):
    body: List["Stmt"]


class Stmt(Node):
    pass


@dataclass
class ExprStmt(Stmt):
    expr: "Expr"


@dataclass
class Assign(Stmt):
    name: str
    value: "Expr"


class Expr(Node):
    pass


@dataclass
class Name(Expr):
    id: str


@dataclass
class Number(Expr):
    value: object


@dataclass
class String(Expr):
    value: str


@dataclass
class ListExpr(Expr):
    elements: List[Expr]


@dataclass
class DictExpr(Expr):
    entries: List[tuple["Expr", "Expr"]]


@dataclass
class Call(Expr):
    func: str
    args: List[Expr]


@dataclass
class AttributeAccess(Expr):
    """Достъп до атрибут: obj.attr"""

    obj: Expr
    attr: str


@dataclass
class While(Stmt):
    cond: Expr
    body: List[Stmt]


@dataclass
class If(Stmt):
    """IF условие: когато condition тогава ... [иначе ...] край"""

    condition: Expr
    then_body: List[Stmt]
    else_body: List[Stmt]


@dataclass
class Index(Expr):
    """Индексация: obj[index]"""

    obj: Expr
    index: Expr


@dataclass
class Slice(Expr):
    """Срез: obj[start:end:step]"""

    obj: Expr
    start: Optional[Expr] = None
    end: Optional[Expr] = None
    step: Optional[Expr] = None


@dataclass
class For(Stmt):
    """За цикъл: за variable в iterable { body }"""

    variable: str
    iterable: Expr
    body: List[Stmt]
