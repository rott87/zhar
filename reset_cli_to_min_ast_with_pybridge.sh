# reset_cli_to_min_ast_with_pybridge.sh
#!/usr/bin/env bash
set -Eeuo pipefail

FILE="cli/zhar.py"
[[ -f "$FILE" ]] || { echo "[ERR] Липсва $FILE – стартирай от корена на проекта."; exit 1; }

cp -f "$FILE" "$FILE.bak.$(date +%Y%m%d_%H%M%S)"

cat > "$FILE" <<'PY'
# Minimal AST CLI с безопасен Python мост
import sys, argparse, os, importlib
from core.syntax.parser import parse
from core.syntax.ast import Number, String, Name, ListExpr, DictExpr, Call, Assign, ExprStmt

def _inline_eval(prog):
    env = {}

    def _get(obj, *names):
        for n in names:
            if hasattr(obj, n):
                return getattr(obj, n)
        return None

    # безопасен Python мост (whitelist + SAFE env)
    def __py_call(spec: str, pos_args):
        SAFE = os.environ.get("ZHAR_PY_SAFE", "0").lower() not in ("", "0", "false", "no")
        allow_raw = os.environ.get("ZHAR_PY_ALLOW", "math")
        allow = {x.strip() for x in allow_raw.split(",") if x.strip()} or {"math"}
        parts = spec.split(".")
        mod_name = parts[0] if parts else ""
        if SAFE and mod_name not in allow:
            raise RuntimeError(f"Забранен модул: {mod_name}")
        mod = importlib.import_module(mod_name)
        obj = mod
        for part in parts[1:]:
            obj = getattr(obj, part)
        if not isinstance(pos_args, list):
            pos_args = [pos_args]
        return obj(*pos_args)

    binops = {
        "+": lambda a,b: a+b, "-": lambda a,b: a-b, "*": lambda a,b: a*b, "/": lambda a,b: a/b,
        "%": lambda a,b: a%b, "**": lambda a,b: a**b,
        "<": lambda a,b: a<b, "<=": lambda a,b: a<=b, ">": lambda a,b: a>b, ">=": lambda a,b: a>=b,
        "==": lambda a,b: a==b, "!=": lambda a,b: a!=b,
    }

    def _fname(f):
        if isinstance(f, Name):   return f.id
        if isinstance(f, String): return f.value
        return getattr(f, "name", f)

    def ev(e):
        if isinstance(e, Number):   return getattr(e, "value", e)
        if isinstance(e, String):   return getattr(e, "value", e)
        if isinstance(e, Name):     return env.get(getattr(e, "id", None), None)

        if isinstance(e, ListExpr):
            elems = _get(e, "elements", "items", "elems", "values") or []
            return [ev(x) for x in elems]

        if isinstance(e, DictExpr):
            pairs = _get(e, "entries", "items", "pairs") or []
            out = {}
            for it in pairs:
                if isinstance(it, tuple) and len(it) == 2:
                    k, v = it
                else:
                    k = _get(it, "key", "k"); v = _get(it, "value", "v")
                out[ev(k)] = ev(v)
            return out

        if isinstance(e, Assign):
            name = getattr(getattr(e, "name", e), "id", getattr(e, "name", None))
            val  = ev(getattr(e, "value", None))
            env[name] = val
            return val

        if isinstance(e, ExprStmt):
            sub = _get(e, "value", "expr", "expression", "e")
            return ev(sub)

        if isinstance(e, Call):
            fn = _fname(getattr(e, "func", None))
            # вътрешни бинарни операции
            if isinstance(fn, str) and fn.startswith("__binop__"):
                op = fn[len("__binop__"):]
                a = ev(getattr(e, "args")[0]); b = ev(getattr(e, "args")[1])
                return binops[op](a, b)
            # аргументи
            args = [ev(a) for a in getattr(e, "args", [])]
            # вграден Печат
            if fn in ("Печат","Печати","Print"):
                print(*args); return None
            # Python мост
            if fn in ("PythonВикай","ПитонВикай"):
                spec = str(args[0]) if len(args) >= 1 else ""
                call_args = args[1] if len(args) >= 2 else []
                return __py_call(spec, call_args)
            return None

        return None

    body = _get(prog, "statements", "stmts", "body")
    if body is None and isinstance(prog, list):
        body = prog
    body = body or []
    last = None
    for st in body:
        last = ev(st)
    return last

def cmd_run(args):
    with open(args.file, "r", encoding="utf-8") as f:
        src = f.read()
    prog = parse(src)
    _inline_eval(prog)
    return 0

def main():
    ap = argparse.ArgumentParser(prog="zhar", description="Minimal ZHAR AST CLI (с Python мост)")
    ap.add_argument("-E","--engine", choices=["vm","ast"], default=os.environ.get("ZHAR_ENGINE","ast"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    ap_run = sub.add_parser("run")
    ap_run.add_argument("file")
    ap_run.set_defaults(func=cmd_run)
    args = ap.parse_args()
    # форсираме AST в този минимален вариант
    args.engine = "ast"
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main())
PY

echo "[OK] Записан минимален cli/zhar.py с Python мост."
python3 -m pip install -e . >/dev/null
echo "[OK] Editable преинсталирано."

export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1

# Бърз самотест (очаква 4.0):
echo -e 'Печат( PythonВикай("math.sqrt", [16]) )' > /tmp/zhar_math.zhar
zhar -E ast run /tmp/zhar_math.zhar

# Smoke тестовете за Python мост:
pytest -q tests/smoke/test_cli_ast.py::test_python_bridge_safe_allows_math \
           tests/smoke/test_cli_ast.py::test_python_bridge_safe_blocks_os
