from .syntax.ast import (
    Assign,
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


def convert_to_vm_tuple(ast):
    """Конвертира AST обект към tuple формат за VM компилатора."""
    if isinstance(ast, Program):
        return [convert_stmt(stmt) for stmt in ast.body]
    if hasattr(ast, "body"):
        return [convert_stmt(stmt) for stmt in ast.body]
    return [convert_stmt(ast)]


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
    raise ValueError(f"Неподдържан statement тип: {type(stmt)}")


def convert_expr(expr):
    """Конвертира expression към tuple формат."""
    if isinstance(expr, Number):
        return ("NUM", expr.value)
    if isinstance(expr, String):
        return ("STR", expr.value)
    if isinstance(expr, Name):
        return ("VAR_REF", expr.id)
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
    raise ValueError(f"Неподдържан expression тип: {type(expr)}")
