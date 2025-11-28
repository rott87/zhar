from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from collections.abc import Iterable


# ===== Среда (chain) =====
@dataclass
class Env:
    values: dict[str, Any]
    parent: Optional["Env"] = None

    def get(self, name: str) -> Any:
        if name in self.values:
            return self.values[name]
        if self.parent:
            return self.parent.get(name)
        raise NameError(f"Неизвестно име: {name}")

    def set(self, name: str, val: Any) -> None:
        if name in self.values:
            self.values[name] = val
            return
        if self.parent:
            try:
                self.parent.set(name, val)
                return
            except NameError:
                pass
        self.values[name] = val

    def declare(self, name: str, val: Any) -> None:
        if name in self.values:
            raise NameError(f"Името вече е декларирано в този блок: {name}")
        self.values[name] = val


# ===== Вградени =====
def _builtins():
    def Печат(x):
        print(stringify(x))

    def Дължина(x):
        if isinstance(x, (str, list, tuple, dict)):
            return len(x)
        raise TypeError("Дължина приема низ/списък/речник")

    return {
        "Печат": Печат,
        "Дължина": Дължина,
        "истина": True,
        "лъжа": False,
        "нищо": None,
    }


def stringify(x):
    return "нищо" if x is None else str(x)


# ===== Хелпъри за AST =====
def _get(o, n, d=None):
    return o.get(n, d) if isinstance(o, dict) else getattr(o, n, d)


def _num(v):
    if isinstance(v, (int, float)):
        return float(v)
    raise TypeError("Операторът изисква числови аргументи")


# ===== Изрази =====
def eval_expr(node, env: Env):
    typ = _get(node, "type", type(node).__name__)
    t = (typ or "").lower()

    if t in ("number",):
        return float(_get(node, "value"))
    if t in ("string",):
        return _get(node, "value")
    if t in ("bool",):
        return bool(_get(node, "value"))
    if t in ("nil",):
        return None
    if t in ("var",):
        return env.get(_get(node, "name"))

    if t in ("unaryop",):
        op = _get(node, "op")
        val = eval_expr(_get(node, "expr"), env)
        if op == "-":
            if isinstance(val, (int, float)):
                return -val
            raise TypeError("Унарен - изисква число")
        raise RuntimeError(f"Неподдържан унарен оператор: {op}")

    if t in ("binop",):
        op = _get(node, "op")
        left = eval_expr(_get(node, "left"), env)
        right = eval_expr(_get(node, "right"), env)
        if op == "+":
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                return left + right
            if isinstance(left, str) or isinstance(right, str):
                return str(left) + str(right)
            raise TypeError("Оператор + изисква числа или съдържа низ")
        if op == "-":
            return _num(left) - _num(right)
        if op == "*":
            return _num(left) * _num(right)
        if op == "/":
            return _num(left) / _num(right)
        if op == "%":
            return _num(left) % _num(right)
        if op == "==":
            return left == right
        if op == "!=":
            return left != right
        if op == "<":
            return _num(left) < _num(right)
        if op == "<=":
            return _num(left) <= _num(right)
        if op == ">":
            return _num(left) > _num(right)
        if op == ">=":
            return _num(left) >= _num(right)
        raise RuntimeError(f"Неподдържан оператор: {op}")

    raise RuntimeError(f"Непознат израз: {typ}")


# ===== Оператори =====
def exec_stmt(node, env: Env):
    typ = _get(node, "type", type(node).__name__)
    t = (typ or "").lower()

    if t in ("print",):
        val = eval_expr(_get(node, "value"), env)
        _builtins()["Печат"](val)
        return

    if t in ("decl",):  # Нека name = expr
        name = _get(node, "name")
        val = eval_expr(_get(node, "expr"), env)
        env.declare(name, val)
        return

    if t in ("assign",):  # name = expr
        name = _get(node, "name")
        val = eval_expr(_get(node, "expr"), env)
        env.set(name, val)
        return

    raise RuntimeError(f"Неподдържано изречение: {typ}")


# ===== Програма =====
def run_program(ast_root: Any) -> Env:
    body: Iterable[Any] | None = _get(ast_root, "body")
    if body is None:
        body = ast_root if isinstance(ast_root, (list, tuple)) else [ast_root]

    # глобална среда + родител с вградените
    parent_env = Env({}, None)
    env = Env({}, parent_env)
    parent_env.values.update(_builtins())

    for node in body:
        exec_stmt(node, env)
    return env
