from .syntax.ast import (
    Assign,
    AttributeAccess,
    Call,
    DictExpr,
    ExprStmt,
    For,
    If,
    Index,
    ListExpr,
    Name,
    Number,
    Program,
    Slice,
    String,
    While,
)

# Импорт на типове от zhar_ast за поддръжка на новите statement типове
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .zhar_ast import (
        Let,
        Import,
        Print,
        Return,
        Function,
        Assignment,
    )
else:
    # Runtime fallback ако zhar_ast не е наличен
    try:
        from .zhar_ast import (
            Let,
            Import,
            Print,
            Return,
            Function,
            Assignment,
        )
    except ImportError:
        # Създаваме dummy класове за runtime проверки
        class _DummyType:
            pass

        Let = _DummyType
        Import = _DummyType
        Print = _DummyType
        Return = _DummyType
        Function = _DummyType
        Assignment = _DummyType


def convert_to_vm_tuple(ast):
    """Конвертира AST обект към tuple формат за VM компилатора."""
    if isinstance(ast, Program):
        # Поддръжка и за 'body' и за 'statements'
        statements = getattr(ast, "statements", None) or getattr(ast, "body", None)
        if statements:
            # Филтрираме None стойности (неподдържани statements като Import)
            converted = [convert_stmt(stmt) for stmt in statements]
            return [c for c in converted if c is not None]
        return []
    if hasattr(ast, "body"):
        converted = [convert_stmt(stmt) for stmt in ast.body]
        return [c for c in converted if c is not None]
    if hasattr(ast, "statements"):
        converted = [convert_stmt(stmt) for stmt in ast.statements]
        return [c for c in converted if c is not None]
    result = convert_stmt(ast)
    return [result] if result is not None else []


def convert_stmt(stmt):
    """Конвертира statement към tuple формат."""
    if isinstance(stmt, ExprStmt):
        expr = convert_expr(stmt.expr)
        return expr
    if isinstance(stmt, Assign):
        return ("ASSIGN", stmt.name, convert_expr(stmt.value))
    if isinstance(stmt, While):
        return (
            "WHILE",
            convert_expr(stmt.cond),
            ("BLOCK", [convert_stmt(s) for s in stmt.body]),
        )
    if isinstance(stmt, For):
        return (
            "FOR",
            stmt.variable,
            convert_expr(stmt.iterable),
            ("BLOCK", [convert_stmt(s) for s in stmt.body]),
        )
    if isinstance(stmt, If):
        then_block = ("BLOCK", [convert_stmt(s) for s in stmt.then_body])
        else_block = (
            ("BLOCK", [convert_stmt(s) for s in stmt.else_body])
            if stmt.else_body
            else None
        )
        return (
            "IF",
            convert_expr(stmt.condition),
            then_block,
            else_block,
        )
    # Поддръжка за новите statement типове от zhar_ast
    # Проверяваме дали типовете са налични (не са _DummyType)
    try:
        from .zhar_ast import (
            Let as LetType,
            Import as ImportType,
            Print as PrintType,
            Return as ReturnType,
            Function as FunctionType,
            Assignment as AssignmentType,
        )
        if isinstance(stmt, LetType):
            return ("ASSIGN", stmt.name, convert_expr(stmt.value))
        if isinstance(stmt, AssignmentType):
            return ("ASSIGN", stmt.name, convert_expr(stmt.value))
        if isinstance(stmt, PrintType):
            return ("PRINT", convert_expr(stmt.expr))
        if isinstance(stmt, ImportType):
            # Import statements: компилираме като CALL към импортирай функцията
            # ("IMPORT", module_name, alias)
            return ("IMPORT", stmt.module, stmt.alias)
        if isinstance(stmt, ReturnType):
            if stmt.value:
                return ("RETURN", convert_expr(stmt.value))
            return ("RETURN", None)
        if isinstance(stmt, FunctionType):
            # Function definitions не се поддържат в tuple формат, пропускаме ги
            return None
    except ImportError:
        # zhar_ast не е наличен, пропускаме тези типове
        pass
    raise ValueError(f"Неподдържан statement тип: {type(stmt)}")


def convert_expr(expr):
    """Конвертира expression към tuple формат."""
    # Поддръжка за типове от syntax.ast
    if isinstance(expr, Number):
        return ("NUM", expr.value)
    if isinstance(expr, String):
        return ("STR", expr.value)
    if isinstance(expr, Name):
        # Name може да има 'id' или 'value' атрибут
        name = getattr(expr, "id", None) or getattr(expr, "value", None)
        return ("VAR_REF", name)
    
    # Поддръжка за типове от zhar_ast
    try:
        from .zhar_ast import (
            Number as ZharNumber,
            String as ZharString,
            Name as ZharName,
            BinaryOp as ZharBinaryOp,
            UnaryOp as ZharUnaryOp,
            Call as ZharCall,
            Index as ZharIndex,
            Slice as ZharSlice,
        )
        if isinstance(expr, ZharNumber):
            return ("NUM", expr.value)
        if isinstance(expr, ZharString):
            return ("STR", expr.value)
        if isinstance(expr, ZharName):
            return ("VAR_REF", expr.value)
        if isinstance(expr, ZharBinaryOp):
            return (
                "BIN_OP",
                expr.op,
                convert_expr(expr.left),
                convert_expr(expr.right),
            )
        if isinstance(expr, ZharUnaryOp):
            return ("UNARY", expr.op, convert_expr(expr.expr))
        if isinstance(expr, ZharCall):
            return ("CALL", expr.name, [convert_expr(arg) for arg in expr.args])
        if isinstance(expr, ZharIndex):
            return ("INDEX", convert_expr(expr.obj), convert_expr(expr.index))
        if isinstance(expr, ZharSlice):
            start = convert_expr(expr.start) if expr.start is not None else None
            end = convert_expr(expr.end) if expr.end is not None else None
            step = convert_expr(expr.step) if expr.step is not None else None
            return ("SLICE", convert_expr(expr.obj), start, end, step)
    except ImportError:
        pass
    
    # Поддръжка за типове от syntax.ast
    if isinstance(expr, Call):
        # Специална обработка за __binop__
        if (
            hasattr(expr, "func")
            and isinstance(expr.func, str)
            and expr.func.startswith("__binop__")
        ):
            op = expr.func[len("__binop__") :]
            return (
                "BIN_OP",
                op,
                convert_expr(expr.args[0]),
                convert_expr(expr.args[1]),
            )
        # Специална обработка за __unary__
        if (
            hasattr(expr, "func")
            and isinstance(expr.func, str)
            and expr.func.startswith("__unary__")
        ):
            op = expr.func[len("__unary__") :]
            return ("UNARY", op, convert_expr(expr.args[0]))
        return ("CALL", expr.func, [convert_expr(arg) for arg in expr.args])
    if isinstance(expr, ListExpr):
        return ("LIST", [convert_expr(e) for e in expr.elements])
    if isinstance(expr, DictExpr):
        return ("DICT", [(convert_expr(k), convert_expr(v)) for k, v in expr.entries])
    if isinstance(expr, Index):
        return ("INDEX", convert_expr(expr.obj), convert_expr(expr.index))
    if isinstance(expr, Slice):
        start = convert_expr(expr.start) if expr.start is not None else None
        end = convert_expr(expr.end) if expr.end is not None else None
        step = convert_expr(expr.step) if expr.step is not None else None
        return ("SLICE", convert_expr(expr.obj), start, end, step)
    if isinstance(expr, AttributeAccess):
        # AttributeAccess: obj.attr -> ("ATTR", obj, attr)
        return ("ATTR", convert_expr(expr.obj), expr.attr)
    raise ValueError(f"Неподдържан expression тип: {type(expr)}")
