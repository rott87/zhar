from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .error_handler import Span


@dataclass
class Node:
    """Базов клас за всички AST nodes."""

    line: int
    col: int

    def get_span(self) -> Span:
        """Връща span на node-а."""
        # Fallback към line/col
        return Span(self.line, self.col, self.line, self.col)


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
    type_annotation: Optional["TypeAnnotation"] = None  # Опционална type annotation


@dataclass
class IndexAssign(Stmt):
    """Indexed assignment: obj[index] = value"""

    obj: "Expr"
    index: "Expr"
    value: "Expr"


@dataclass
class AttributeAssign(Stmt):
    """Attribute assignment: obj.attr = value"""

    obj: "Expr"
    attr: str
    value: "Expr"


@dataclass
class Import(Stmt):
    """Import statement: импортирай "module" [като alias]"""

    module: str
    alias: Optional[str] = None


class Expr(Node):
    pass


@dataclass
class UnaryOp(Expr):
    """Unary operator: не expr, -expr, и т.н."""

    op: str  # "не", "-", "!", и т.н.
    operand: Expr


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
    func: Expr  # Changed from str to Expr to support AttributeAccess, Name, etc.
    args: List[Expr]


@dataclass
class AttributeAccess(Expr):
    """Достъп до атрибут: obj.attr"""

    obj: Expr
    attr: str


@dataclass
class ObjectLiteral(Expr):
    """Object literal: ClassName { field: value, ... }"""

    class_name: str
    fields: List[tuple[str, Expr]]  # List of (field_name, value) pairs


@dataclass
class While(Stmt):
    cond: Expr
    body: List[Stmt]


@dataclass
class Block(Stmt):
    """Block statement: { statements }"""

    body: List[Stmt]


@dataclass
class ObservedBlock(Stmt):
    """наблюдавай ["tag"] [с контекст expr] { ... }"""

    tag: Optional[str]
    context_expr: Optional[Expr]
    body: List[Stmt]


@dataclass
class Continue(Stmt):
    """Continue statement: продължи"""

    pass


@dataclass
class Break(Stmt):
    """Break statement: прекъсни"""

    pass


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


@dataclass
class TypeAnnotation(Node):
    """Type annotation: цяло, низ, списък<цяло>, и т.н."""

    type_name: str  # Име на типа (например "цяло", "низ")
    generic_args: Optional[List["TypeAnnotation"]] = (
        None  # За generic типове (списък<цяло>)
    )
    is_dict: bool = False  # За речник<K, V>
    key_type: Optional["TypeAnnotation"] = None  # За речник<K, V>
    value_type: Optional["TypeAnnotation"] = None  # За речник<K, V>


@dataclass
class Parameter(Node):
    """Параметър на функция с опционална type annotation"""

    name: str
    type_annotation: Optional[TypeAnnotation] = None


@dataclass
class Function(Stmt):
    """Дефиниция на функция: функция име(параметри) [-> тип] { тело }"""

    name: str
    params: List[Parameter]  # Списък от параметри с type annotations
    body: List[Stmt]
    return_type: Optional[TypeAnnotation] = None  # Опционален return type
    annotations: Optional[List[str]] = None  # езикови анотации (@профилирай, и т.н.)


@dataclass
class Return(Stmt):
    """Return statement: връщай [expression]"""

    value: Optional[Expr] = None


@dataclass
class Field(Node):
    """Поле на клас: име: тип [= стойност]"""

    name: str
    type_annotation: Optional[TypeAnnotation] = None
    default_value: Optional[Expr] = None


@dataclass
class Class(Stmt):
    """Дефиниция на клас: клас Име [наследи БазовКлас] { полета и методи }"""

    name: str
    fields: List[Field]  # Полета на класа
    methods: List[Function]  # Методи на класа
    base_class: Optional[str] = None  # Базов клас за наследяване
