from __future__ import annotations

from .runtime.builtins import make_builtins
from .zhar_ast import Name, Number, Print, Program, String


def eval_program(ast: Program) -> None:
    env = make_builtins()
    for s in ast.stmts:
        eval_stmt(s, env)


def eval_stmt(node, env):
    if isinstance(node, Print):
        v = eval_expr(node.expr, env)
        env["Печат"](v)
    else:
        raise NotImplementedError(type(node).__name__)


def eval_expr(node, env):
    if isinstance(node, String):
        return node.value
    if isinstance(node, Number):
        return node.value
    if isinstance(node, Name):
        if node.id in env:
            return env[node.id]
        raise NameError(node.id)
    raise NotImplementedError(type(node).__name__)
