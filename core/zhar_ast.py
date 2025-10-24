# zhar_ast.py — универсален адаптер към проектния AST + минимален fallback AST.
from __future__ import annotations
import os, sys, importlib, inspect, pkgutil, importlib.util as _iu
from dataclasses import dataclass, field
from typing import List, Optional, Any, Tuple
from pathlib import Path
from types import ModuleType

here = Path(__file__).resolve().parent

# -------------------------
# 1) Опитай да намериш проектния AST (пакет или файл)
# -------------------------
pkg_name = os.environ.get("ZHAR_AST_PACKAGE")  # напр. "syntax" или "core.syntax"
mod: ModuleType | None = None

def _try_import(name: str) -> ModuleType | None:
    try: return importlib.import_module(name)
    except Exception: return None

candidates = [pkg_name] if pkg_name else []
candidates += ["syntax.ast", "syntax", "core.syntax.ast", "core.syntax"]

for name in candidates:
    mod = _try_import(name)
    if mod:
        break

if mod is None:
    for p in (
        here / "ast.py",
        here / "syntax" / "ast.py",
        here / "syntax" / "__init__.py",
        here / "syntax" / "ast" / "__init__.py",
    ):
        if p.exists():
            spec = _iu.spec_from_file_location("zhar_ast_impl", p)
            m = _iu.module_from_spec(spec)  # type: ignore
            assert spec and spec.loader
            spec.loader.exec_module(m)      # type: ignore
            mod = m
            break

def _collect_classes(root: ModuleType) -> list[type]:
    """Събира класове от root и подмодулите му."""
    classes: list[type] = []
    if root is None:
        return classes
    root_name = getattr(root, "__name__", "")
    visited = set()

    def add_from(m: ModuleType):
        for _, obj in inspect.getmembers(m, inspect.isclass):
            if getattr(obj, "__module__", "").startswith(root_name):
                classes.append(obj)

    if hasattr(root, "__path__"):
        add_from(root)
        for _, name, _ in pkgutil.walk_packages(root.__path__, root.__name__ + "."):
            if name in visited: continue
            visited.add(name)
            try:
                m = importlib.import_module(name)
                add_from(m)
            except Exception:
                pass
    else:
        add_from(root)
    return classes

ALL_CLASSES = _collect_classes(mod) if mod else []
by_name = {c.__name__.lower(): c for c in ALL_CLASSES}

def _has(*names: str) -> bool:
    return any(n.lower() in by_name for n in names)

# -------------------------
# 2) Ако имаш пълен AST → реекспорт и край
# -------------------------
REQUIRED = ["Module", "Identifier", "IntLit", "Name", "Binary", "BinaryOp",
            "Call", "CallArg", "ExprStmt", "VarDecl", "Return"]

if mod and all(_has(n) for n in REQUIRED):
    # експортиране по име (без алиаси; ако искаш – добави)
    for want in REQUIRED + [
        "Node","Stmt","Expr","TypeRef","FloatLit","StringLit","BoolLit","NullLit",
        "ListLit","TupleLit","DictLit","DictItem","Attribute","Index","Slice",
        "Unary","Compare","If","While","For","Break","Continue","FuncDef","Param",
        "UnaryOp","CompareOp","AssignOp","Assign"
    ]:
        c = by_name.get(want.lower())
        if c is not None:
            globals()[want] = c
    # Готово – използвай твоя AST.
    # (Ако нещо липсва, ще се падне към fallback по-долу.)
else:
    # -------------------------
    # 3) Fallback: минимален AST, който нашият compiler.py очаква
    # -------------------------
    # База
    class Node: pass
    class Stmt(Node): pass
    class Expr(Node): pass

    # Литерали
    @dataclass
    class IntLit(Expr):
        value: int

    @dataclass
    class FloatLit(Expr):
        value: float

    @dataclass
    class StringLit(Expr):
        value: str

    @dataclass
    class BoolLit(Expr):
        value: bool

    @dataclass
    class NullLit(Expr):
        pass

    # Идентификатори и имена
    @dataclass
    class Identifier(Node):
        name: str

    @dataclass
    class Name(Expr):
        id: Identifier

    # Колекции (не са ни нужни за простия тест, но дефинираме)
    @dataclass
    class ListLit(Expr):
        elements: List[Expr] = field(default_factory=list)

    @dataclass
    class TupleLit(Expr):
        elements: List[Expr] = field(default_factory=list)

    @dataclass
    class DictItem(Node):
        key: Expr
        value: Expr

    @dataclass
    class DictLit(Expr):
        items: List[DictItem] = field(default_factory=list)

    # Атрибути/индекси
    @dataclass
    class Attribute(Expr):
        value: Expr
        attr: Identifier

    @dataclass
    class Index(Expr):
        value: Expr
        index: Expr

    @dataclass
    class Slice(Expr):
        value: Expr
        start: Optional[Expr] = None
        stop: Optional[Expr] = None
        step: Optional[Expr] = None

    # Операции
    class UnaryOp:
        NEG = "NEG"; POS = "POS"; NOT = "NOT"; INV = "INV"

    class BinaryOp:
        ADD="ADD"; SUB="SUB"; MUL="MUL"; DIV="DIV"; FLOORDIV="FLOORDIV"
        MOD="MOD"; POW="POW"; AND="AND"; OR="OR"; XOR="XOR"; SHL="SHL"; SHR="SHR"

    class CompareOp:
        LT="LT"; LE="LE"; GT="GT"; GE="GE"; EQ="EQ"; NE="NE"; IN="IN"; NOT_IN="NOT_IN"; IS="IS"; IS_NOT="IS_NOT"

    class AssignOp:
        ASSIGN="ASSIGN"  # placeholder за съвместимост

    @dataclass
    class Unary(Expr):
        op: str
        operand: Expr

    @dataclass
    class Binary(Expr):
        left: Expr
        op: str
        right: Expr

    @dataclass
    class Compare(Expr):
        left: Expr
        op: str
        right: Expr

    # Викаме функции
    @dataclass
    class CallArg(Node):
        name: Optional[Identifier] = None
        value: Optional[Expr] = None

    @dataclass
    class Call(Expr):
        func: Expr
        args: List[CallArg] = field(default_factory=list)

    # Декларации/изрази
    @dataclass
    class VarDecl(Stmt):
        name: Identifier
        value: Expr

    @dataclass
    class Assign(Stmt):
        targets: List[Expr]
        value: Expr
        op: str = AssignOp.ASSIGN

    @dataclass
    class ExprStmt(Stmt):
        expr: Expr

    @dataclass
    class Return(Stmt):
        value: Optional[Expr] = None

    @dataclass
    class If(Stmt):
        cond: Expr
        then_body: List[Stmt] = field(default_factory=list)
        else_body: List[Stmt] = field(default_factory=list)

    @dataclass
    class While(Stmt):
        cond: Expr
        body: List[Stmt] = field(default_factory=list)

    @dataclass
    class For(Stmt):
        target: Identifier
        iter: Expr
        body: List[Stmt] = field(default_factory=list)

    class Break(Stmt): pass
    class Continue(Stmt): pass

    @dataclass
    class Param(Node):
        name: Identifier
        annotation: Optional[Any] = None
        default: Optional[Expr] = None

    @dataclass
    class FuncDef(Stmt):
        name: Identifier
        params: List[Param] = field(default_factory=list)
        body: List[Stmt] = field(default_factory=list)
        returns: Optional[Any] = None

    # Типови справки (placeholder)
    @dataclass
    class TypeRef(Node):
        name: Identifier

    # Модул (корен)
    @dataclass
    class Module(Node):
        name: str = "<module>"
        body: List[Stmt] = field(default_factory=list)

# --- край на zhar_ast.py ---
