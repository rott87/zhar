#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ast.py — Абстрактно синтактично дърво (AST) за езика ЖАР.

Този модул дефинира:
 - Йерархия от възли за изрази и инструкции
 - Позиционна информация (ред/колона/офсет) за диагностика
 - Енуми за оператори (унарни, бинарни, сравнения, съставни присвоявания)
 - Патърни Visitor и Transformer за обход/трансформации
 - Помощни методи: children(), to_dict(), pretty()

Използване:
  - Парсърът създава възлите от токени.
  - Интерпретатор/компилатор/байткод-генератор използват Visitor/Transformer.

Автор: ЖАР проект
Версия: 0.4
Лиценз: MIT (или вътрешен за проекта)
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields, replace
from enum import Enum, auto
from typing import Any, Iterable, Iterator, List, Optional, Sequence, Tuple, Union, Dict


# =========================
# Позиционна информация
# =========================

@dataclass(slots=True, frozen=True)
class Position:
    """Една позиция в изходния код."""
    line: int = 1           # 1-базиран ред
    column: int = 1         # 1-базирана колона (UTF-8 символи, не байтове)
    offset: int = 0         # 0-базиран байтов офсет от началото на файла


@dataclass(slots=True, frozen=True)
class Span:
    """Диапазон [start, end) в изходния код."""
    start: Position = field(default_factory=Position)
    end: Position = field(default_factory=Position)

    @staticmethod
    def merge(a: "Span | None", b: "Span | None") -> "Span | None":
        if a is None: return b
        if b is None: return a
        # Приема, че a.start <= b.start; парсърът да гарантира това
        return Span(start=a.start, end=b.end)


# =========================
# Енуми за оператори
# =========================

class UnaryOp(Enum):
    POS = auto()    # +a
    NEG = auto()    # -a
    NOT = auto()    # не a (логическо отрицание)
    BIT_NOT = auto()# ~a


class BinaryOp(Enum):
    ADD = auto()    # a + b
    SUB = auto()    # a - b
    MUL = auto()    # a * b
    DIV = auto()    # a / b
    FLOORDIV = auto() # a // b
    MOD = auto()    # a % b
    POW = auto()    # a ** b
    BIT_AND = auto()# a & b
    BIT_OR = auto() # a | b
    BIT_XOR = auto()# a ^ b
    SHL = auto()    # a << b
    SHR = auto()    # a >> b
    AND = auto()    # a и b (логическо)
    OR = auto()     # a или b (логическо)


class CompareOp(Enum):
    LT = auto()     # <
    LE = auto()     # <=
    GT = auto()     # >
    GE = auto()     # >=
    EQ = auto()     # ==
    NE = auto()     # !=
    IN = auto()     # in
    NOT_IN = auto() # not in
    IS = auto()     # is
    IS_NOT = auto() # is not


class AssignOp(Enum):
    """Оператор за съставно присвояване (+=, -=, ...). None означава просто '='."""
    ADD = auto()
    SUB = auto()
    MUL = auto()
    DIV = auto()
    FLOORDIV = auto()
    MOD = auto()
    POW = auto()
    BIT_AND = auto()
    BIT_OR = auto()
    BIT_XOR = auto()
    SHL = auto()
    SHR = auto()


# =========================
# Базови типове за AST
# =========================

@dataclass(slots=True)
class Node:
    """Базов клас за всички AST възли."""
    span: Optional[Span] = None

    # --- Visitor API ---
    def accept(self, visitor: "NodeVisitor") -> Any:
        """Приема посетител (Read-only обход)."""
        method = getattr(visitor, "visit_" + self.__class__.__name__, visitor.generic_visit)
        return method(self)

    def transform(self, transformer: "NodeTransformer") -> "Node":
        """Приема трансформатор (може да връща нови възли)."""
        method = getattr(transformer, "visit_" + self.__class__.__name__, transformer.generic_visit)
        result = method(self)
        if not isinstance(result, Node):
            raise TypeError(f"Transformer must return Node, got {type(result).__name__}")
        return result

    # --- Удобства ---
    def children(self) -> Iterable[Tuple[str, Any]]:
        """Итерира полетата, които са възли или списъци от възли."""
        for f in fields(self):
            if f.name == "span":
                continue
            value = getattr(self, f.name)
            if isinstance(value, Node):
                yield (f.name, value)
            elif isinstance(value, list) or isinstance(value, tuple):
                if value and all(isinstance(x, Node) for x in value if x is not None):
                    yield (f.name, value)

    def to_dict(self) -> Dict[str, Any]:
        """Сериализация към речник (за дебъг/тестове/дампове)."""
        def conv(v: Any) -> Any:
            if isinstance(v, Node): return v.to_dict()
            if isinstance(v, (list, tuple)): return [conv(x) for x in v]
            if isinstance(v, Enum): return v.name
            if isinstance(v, (Span, Position)): return v.__dict__
            return v
        d = {"type": self.__class__.__name__}
        for f in fields(self):
            if f.name == "span":
                if self.span: d["span"] = {"start": self.span.start.__dict__, "end": self.span.end.__dict__}
                continue
            d[f.name] = conv(getattr(self, f.name))
        return d

    def pretty(self, indent: int = 0) -> str:
        """Човеко-четим печат (минимален pretty-printer)."""
        pad = "  " * indent
        lines = [f"{pad}{self.__class__.__name__}("]
        for name, value in ((f.name, getattr(self, f.name)) for f in fields(self) if f.name != "span"):
            lines.append(f"{pad}  {name}=" + _pretty_value(value, indent + 1) + ",")
        lines.append(f"{pad})")
        return "\n".join(lines)


def _pretty_value(value: Any, indent: int) -> str:
    pad = "  " * indent
    if isinstance(value, Node):
        return "\n" + value.pretty(indent)
    if isinstance(value, list):
        if not value: return "[]"
        inner = ",\n".join(_pretty_value(v, indent + 1) for v in value)
        return "[\n" + pad + inner + "\n" + ("  " * (indent - 1)) + "]"
    if isinstance(value, Enum):
        return value.name
    return repr(value)


# =========================
# Идентификатори и типове
# =========================

@dataclass(slots=True)
class Identifier(Node):
    name: str = ""


@dataclass(slots=True)
class TypeRef(Node):
    """Проста референция към тип (може да се разшири до generics/union и т.н.)."""
    name: Identifier = field(default_factory=Identifier)
    args: List["TypeRef"] = field(default_factory=list)


# =========================
# Изрази
# =========================

class Expr(Node):
    """Маркерен базов клас за изрази."""


# Литерали
@dataclass(slots=True)
class IntLit(Expr):
    value: int = 0


@dataclass(slots=True)
class FloatLit(Expr):
    value: float = 0.0


@dataclass(slots=True)
class StringLit(Expr):
    value: str = ""


@dataclass(slots=True)
class BoolLit(Expr):
    value: bool = False


@dataclass(slots=True)
class NullLit(Expr):
    """Нищо (null)."""
    pass


# Съставни литерали
@dataclass(slots=True)
class ListLit(Expr):
    elements: List[Expr] = field(default_factory=list)


@dataclass(slots=True)
class TupleLit(Expr):
    elements: List[Expr] = field(default_factory=list)


@dataclass(slots=True)
class DictItem(Node):
    key: Expr = field(default_factory=NullLit)
    value: Expr = field(default_factory=NullLit)


@dataclass(slots=True)
class DictLit(Expr):
    items: List[DictItem] = field(default_factory=list)


# Достъп и оператори
@dataclass(slots=True)
class Name(Expr):
    id: Identifier = field(default_factory=Identifier)


@dataclass(slots=True)
class Attribute(Expr):
    value: Expr = field(default_factory=NullLit)
    attr: Identifier = field(default_factory=Identifier)


@dataclass(slots=True)
class Index(Expr):
    value: Expr = field(default_factory=NullLit)
    index: Expr = field(default_factory=IntLit)


@dataclass(slots=True)
class Slice(Expr):
    value: Expr = field(default_factory=NullLit)
    start: Optional[Expr] = None
    stop: Optional[Expr] = None
    step: Optional[Expr] = None


@dataclass(slots=True)
class Unary(Expr):
    op: UnaryOp = UnaryOp.POS
    operand: Expr = field(default_factory=NullLit)


@dataclass(slots=True)
class Binary(Expr):
    left: Expr = field(default_factory=NullLit)
    op: BinaryOp = BinaryOp.ADD
    right: Expr = field(default_factory=NullLit)


@dataclass(slots=True)
class Compare(Expr):
    """Последователни сравнения: a < b <= c ..."""
    left: Expr = field(default_factory=NullLit)
    ops: List[CompareOp] = field(default_factory=list)
    comparators: List[Expr] = field(default_factory=list)


@dataclass(slots=True)
class CallArg(Node):
    value: Expr = field(default_factory=NullLit)
    name: Optional[Identifier] = None  # име=стойност (keyword) или само стойност


@dataclass(slots=True)
class Call(Expr):
    func: Expr = field(default_factory=Name)
    args: List[CallArg] = field(default_factory=list)


# =========================
# Инструкции
# =========================

class Stmt(Node):
    """Маркерен базов клас за инструкции."""


@dataclass(slots=True)
class Block(Stmt):
    """Явен блок (може да се използва от парсъра за обединяване на тела)."""
    body: List[Stmt] = field(default_factory=list)


@dataclass(slots=True)
class ExprStmt(Stmt):
    expr: Expr = field(default_factory=NullLit)


@dataclass(slots=True)
class VarDecl(Stmt):
    """Декларация на променлива: [константа] име [: тип] [= стойност]"""
    name: Identifier = field(default_factory=Identifier)
    type_ann: Optional[TypeRef] = None
    value: Optional[Expr] = None
    is_const: bool = False
    is_public: bool = False  # за модулна видимост


@dataclass(slots=True)
class Assign(Stmt):
    """Присвояване: targets = value или с опция за съставно присвояване (+= и т.н.)."""
    targets: List[Expr] = field(default_factory=list)
    value: Expr = field(default_factory=NullLit)
    op: Optional[AssignOp] = None  # None == '='


@dataclass(slots=True)
class If(Stmt):
    cond: Expr = field(default_factory=BoolLit)
    then_body: List[Stmt] = field(default_factory=list)
    elifs: List[Tuple[Expr, List[Stmt]]] = field(default_factory=list)
    else_body: List[Stmt] = field(default_factory=list)


@dataclass(slots=True)
class While(Stmt):
    cond: Expr = field(default_factory=BoolLit)
    body: List[Stmt] = field(default_factory=list)
    else_body: List[Stmt] = field(default_factory=list)  # изпълнява се ако цикълът не е прекъснат с break


@dataclass(slots=True)
class For(Stmt):
    """for target in iterable: ..."""
    target: Expr = field(default_factory=Name)
    iterable: Expr = field(default_factory=Name)
    body: List[Stmt] = field(default_factory=list)
    else_body: List[Stmt] = field(default_factory=list)


@dataclass(slots=True)
class Break(Stmt):
    pass


@dataclass(slots=True)
class Continue(Stmt):
    pass


@dataclass(slots=True)
class Return(Stmt):
    value: Optional[Expr] = None


# Функции / параметри / декоратори

@dataclass(slots=True)
class Param(Node):
    name: Identifier = field(default_factory=Identifier)
    type_ann: Optional[TypeRef] = None
    default: Optional[Expr] = None


@dataclass(slots=True)
class Decorator(Node):
    expr: Expr = field(default_factory=Name)


@dataclass(slots=True)
class FuncDef(Stmt):
    name: Identifier = field(default_factory=Identifier)
    params: List[Param] = field(default_factory=list)
    returns: Optional[TypeRef] = None
    body: List[Stmt] = field(default_factory=list)
    decorators: List[Decorator] = field(default_factory=list)
    is_public: bool = False
    is_async: bool = False  # ако ЖАР поддържа async


# Класове

@dataclass(slots=True)
class ClassDef(Stmt):
    name: Identifier = field(default_factory=Identifier)
    bases: List[TypeRef] = field(default_factory=list)
    body: List[Stmt] = field(default_factory=list)
    decorators: List[Decorator] = field(default_factory=list)
    is_public: bool = False


# Импорти

@dataclass(slots=True)
class ImportItem(Node):
    name: Identifier = field(default_factory=Identifier)
    alias: Optional[Identifier] = None


@dataclass(slots=True)
class Import(Stmt):
    items: List[ImportItem] = field(default_factory=list)


@dataclass(slots=True)
class FromImport(Stmt):
    module: Identifier = field(default_factory=Identifier)
    items: List[ImportItem] = field(default_factory=list)


# Изключения

@dataclass(slots=True)
class Raise(Stmt):
    exc: Optional[Expr] = None  # raise или raise expr


@dataclass(slots=True)
class ExceptHandler(Node):
    exc_type: Optional[TypeRef] = None
    name: Optional[Identifier] = None
    body: List[Stmt] = field(default_factory=list)


@dataclass(slots=True)
class Try(Stmt):
    try_body: List[Stmt] = field(default_factory=list)
    handlers: List[ExceptHandler] = field(default_factory=list)
    else_body: List[Stmt] = field(default_factory=list)
    finally_body: List[Stmt] = field(default_factory=list)


# Модул (корен)

@dataclass(slots=True)
class Module(Node):
    body: List[Stmt] = field(default_factory=list)
    name: Optional[str] = None
    doc: Optional[str] = None
    is_package: bool = False


# =========================
# Visitor / Transformer
# =========================

class NodeVisitor:
    """
    Visitor за read-only обход.
    Имплементирайте visit_<ClassName>(self, node) методи.
    """
    def generic_visit(self, node: Node) -> Any:
        for _, child in node.children():
            if isinstance(child, Node):
                child.accept(self)
            elif isinstance(child, (list, tuple)):
                for item in child:
                    if isinstance(item, Node):
                        item.accept(self)
        return None


class NodeTransformer:
    """
    Transformer за съзнателни промени:
      - може да връща нов възел или същия (node)
      - за списъци от деца, връща променените елементи
    """
    def generic_visit(self, node: Node) -> Node:
        mapping = {}
        for f in fields(node):
            if f.name == "span":
                continue
            value = getattr(node, f.name)
            if isinstance(value, Node):
                mapping[f.name] = value.transform(self)
            elif isinstance(value, list):
                new_list = []
                changed = False
                for item in value:
                    if isinstance(item, Node):
                        new_item = item.transform(self)
                        new_list.append(new_item)
                        if new_item is not item:
                            changed = True
                    else:
                        new_list.append(item)
                mapping[f.name] = new_list if changed else value
            else:
                mapping[f.name] = value
        # Създаваме (евентуално) нов възел само ако нещо се е променило
        if any(getattr(node, k) is not v for k, v in mapping.items()):
            return replace(node, **mapping)
        return node


# =========================
# Малки утилити функции
# =========================

def make_bin(left: Expr, op: BinaryOp, right: Expr, span: Optional[Span] = None) -> Binary:
    return Binary(left=left, op=op, right=right, span=span)


def make_cmp(left: Expr, op: CompareOp, right: Expr, span: Optional[Span] = None) -> Compare:
    return Compare(left=left, ops=[op], comparators=[right], span=span)


def make_name(name: str, span: Optional[Span] = None) -> Name:
    return Name(id=Identifier(name=name, span=span), span=span)


__all__ = [
    # позиции
    "Position", "Span",
    # енуми
    "UnaryOp", "BinaryOp", "CompareOp", "AssignOp",
    # базови
    "Node", "NodeVisitor", "NodeTransformer",
    # идентификатори и типове
    "Identifier", "TypeRef",
    # изрази
    "Expr", "IntLit", "FloatLit", "StringLit", "BoolLit", "NullLit",
    "ListLit", "TupleLit", "DictItem", "DictLit",
    "Name", "Attribute", "Index", "Slice",
    "Unary", "Binary", "Compare", "CallArg", "Call",
    # инструкции
    "Stmt", "Block", "ExprStmt", "VarDecl", "Assign",
    "If", "While", "For", "Break", "Continue", "Return",
    "Param", "Decorator", "FuncDef",
    "ClassDef",
    "ImportItem", "Import", "FromImport",
    "Raise", "ExceptHandler", "Try",
    # модул
    "Module",
    # утилити
    "make_bin", "make_cmp", "make_name",
]
