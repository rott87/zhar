"""
Минимален изпълнител върху AST: поддържа само Печат("...").
Работи с различни форми на AST възли (class или dict), за да избегнем
обвързване към конкретна вътрешна реализация на парсера.
"""

from typing import Any, Iterable


def _get(obj: Any, *names: str, default=None):
    """Опитва да вземе атрибут/ключ с едно от имената."""
    for n in names:
        # атрибут
        if hasattr(obj, n):
            return getattr(obj, n)
        # dict-ключ
        if isinstance(obj, dict) and n in obj:
            return obj[n]
    return default


def _is_string_node(arg: Any) -> bool:
    typ = _get(arg, "type", "kind", "node_type", default=None)
    if isinstance(arg, dict) and ("value" in arg and isinstance(arg["value"], str)):
        return True
    if isinstance(arg, str):
        return True
    return typ in {"String", "Str", "STRING"}


def _string_value(arg: Any) -> str:
    if isinstance(arg, str):
        return arg
    v = _get(arg, "value", "val", "literal", default=None)
    return v if isinstance(v, str) else str(v)


def run_ast(ast_root: Any) -> int:
    """
    Очаква:
      - или списък от изрази/оператори
      - или модул/програма с поле body (list)
    Поддържани форми за печат:
      A) Call(name="Печат", args=[String("...")])
      B) kind=="print" или type=="Print" със свойство value/String
    """
    body: Iterable[Any] = None
    body = _get(ast_root, "body", "statements", default=None)
    if body is None:
        body = ast_root if isinstance(ast_root, (list, tuple)) else [ast_root]

    for node in body:
        kind = (_get(node, "type", "kind", "node_type", default="") or "").lower()

        # Вариант B: специализиран print-възел
        if kind in {"print"}:
            arg = _get(node, "value", "arg", default=None)
            if _is_string_node(arg):
                print(_string_value(arg))
                continue
            raise RuntimeError("Поддържа се само Печат/print с низов аргумент.")

        # Вариант A: извикване на функция Печат(...)
        if kind in {"call", "call_expr", "callexpression"}:
            name = _get(node, "name", "func", "callee", default=None)
            # name може да е низ или възел с .name/.id
            func_name = (
                name if isinstance(name, str) else _get(name, "name", "id", default="")
            )
            if str(func_name) == "Печат":
                args = _get(node, "args", "arguments", default=[]) or []
                if len(args) == 1 and _is_string_node(args[0]):
                    print(_string_value(args[0]))
                    continue
                raise RuntimeError("Печат приема точно един низов аргумент.")

    return 0
