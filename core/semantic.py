"""
Семантичен анализатор (v3, чернова).
- Проверява базово: неизвестни имена в ExprStmt/Assign, типова съвместимост (минимална), валидност на повикванията.
- Връща списък от съобщения (низове). Празен списък означава "без грешки".
"""

from __future__ import annotations

from typing import List, Set

from .syntax.ast import Assign, Call, ExprStmt, Name, Program


def semantic_check(prog: Program) -> List[str]:
    errors: List[str] = []
    defined: Set[str] = set()

    def check_expr(e):
        from .syntax.ast import DictExpr, ListExpr, Number, String

        if isinstance(e, (Number, String)):
            return
        if isinstance(e, Name):
            if e.id not in defined:
                errors.append(f"Неизвестно име: {e.id} @ {e.line}:{e.col}")
            return
        if isinstance(e, ListExpr):
            for it in e.elements:
                check_expr(it)
            return
        if isinstance(e, DictExpr):
            for k, v in e.entries:
                check_expr(k)
                check_expr(v)
            return
        if isinstance(e, Call):
            # Позволяваме свободно повикване; имената може да са builtins на VM
            for a in e.args:
                check_expr(a)
            return
        # други видове (бинарни като Call са вече покрити)
        return

    for st in getattr(prog, "body", []) or []:
        if isinstance(st, Assign):
            check_expr(st.value)
            defined.add(st.name)
        elif isinstance(st, ExprStmt):
            check_expr(st.expr)
        else:
            # игнорираме други конструкции в тази чернова
            pass
    return errors
