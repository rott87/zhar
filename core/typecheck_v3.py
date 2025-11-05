"""
Типова проверка (v3, чернова).
- Минимална: само няколко правила за Number/String и бинарни операции (ако бъдат разпознати като Call('__binop__...')).
- Връща списък от съобщения; празен списък => без грешки.
"""

from __future__ import annotations

from typing import List, Optional

from .syntax.ast import Assign, Call, Expr, ExprStmt, Number, Program, String


def _infer_type(e: Expr) -> Optional[str]:
    # Минимален инференс, само за демо цели.
    if isinstance(e, Number):
        return "number"
    if isinstance(e, String):
        return "string"
    if isinstance(e, Call):
        fn = e.func if isinstance(e.func, str) else None
        if isinstance(fn, str) and fn.startswith("__binop__"):
            ta = _infer_type(e.args[0])
            tb = _infer_type(e.args[1])
            if ta == tb:
                return ta
            return None
        # неизвестни повиквания — не знаем типа
        return None
    return None


def typecheck_v3(prog: Program) -> List[str]:
    errs: List[str] = []

    def check_expr(e: Expr):
        if (
            isinstance(e, Call)
            and isinstance(e.func, str)
            and e.func.startswith("__binop__")
        ):
            t1 = _infer_type(e.args[0])
            t2 = _infer_type(e.args[1])
            if t1 is not None and t2 is not None and t1 != t2:
                errs.append(
                    f"Несъвместими типове за {e.func}: {t1} vs {t2} @ {e.line}:{e.col}"
                )

    for st in getattr(prog, "body", []) or []:
        if isinstance(st, Assign):
            check_expr(st.value)
        elif isinstance(st, ExprStmt):
            check_expr(st.expr)
    return errs
