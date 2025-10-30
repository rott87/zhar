#!/usr/bin/env bash
set -Eeuo pipefail

FILE="cli/zhar.py"
[[ -f "$FILE" ]] || { echo "[ERR] Не намерих $FILE (стартирай от корена на репото)"; exit 1; }

python3 - "$FILE" <<'PY'
from pathlib import Path
import re, sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# 1) Добави импорти за Parser V1 + AST класове (ако липсват)
imports = "from core.syntax.parser import parse\nfrom core.syntax.ast import Program, Number, String, Name, ListExpr, DictExpr, Call, Assign, ExprStmt\n"
if "from core.syntax.parser import parse" not in s:
    m = re.search(r"^((?:from .*?\n|import .*?\n)+)", s, flags=re.M)
    if m:
        s = s[:m.end()] + imports + s[m.end():]
    else:
        s = imports + s

# 2) Мини AST изпълнител (ако липсва)
if "_eval_ast(" not in s:
    eval_block = r'''
# ===== AST изпълнител (Parser V1) =====
def _eval_ast(prog: "Program"):
    env = {}
    binops = {
        "+": lambda a,b: a+b, "-": lambda a,b: a-b, "*": lambda a,b: a*b, "/": lambda a,b: a/b,
        "%": lambda a,b: a%b, "**": lambda a,b: a**b,
        "<": lambda a,b: a<b, "<=": lambda a,b: a<=b, ">": lambda a,b: a>b, ">=": lambda a,b: a>=b,
        "==": lambda a,b: a==b, "!=": lambda a,b: a!=b,
    }
    def _fname(f):
        if isinstance(f, Name): return f.id
        if isinstance(f, String): return f.value
        return getattr(f, "name", f)
    def ev(e):
        if isinstance(e, Number):   return e.value
        if isinstance(e, String):   return e.value
        if isinstance(e, Name):     return env.get(e.id, None)
        if isinstance(e, ListExpr): return [ev(x) for x in e.elements]
        if isinstance(e, DictExpr): return {ev(k): ev(v) for (k,v) in e.entries}
        if isinstance(e, Assign):
            val = ev(e.value); env[getattr(e.name, "id", e.name)] = val; return val
        if isinstance(e, ExprStmt): return ev(e.value)
        if isinstance(e, Call):
            fn = _fname(e.func)
            if isinstance(fn, str) and fn.startswith("__binop__"):
                op = fn[len("__binop__"):]
                a = ev(e.args[0]); b = ev(e.args[1]); return binops[op](a,b)
            args = [ev(a) for a in e.args]
            if fn in ("Печат","Печати","Print"):
                print(*args); return None
            if fn in ("PythonВикай","PythonВикай!","PythonCall"):
                from core.bridges.python_bridge import get_python_bridge
                return get_python_bridge().call(str(args[0]), list(args[1]) if len(args)>1 else [])
            if fn in ("RubyВикай","RubyCall"):
                from core.bridges.ruby_bridge import get_ruby_bridge
                return get_ruby_bridge().call(str(args[0]), list(args[1]) if len(args)>1 else [])
            if fn in ("PHPВикай","PHPCall"):
                from core.bridges.php_bridge import get_php_bridge
                return get_php_bridge().call(str(args[0]), list(args[1]) if len(args)>1 else [])
            return None
        return None
    body = []
    for attr in ("statements","stmts","body"):
        if hasattr(prog, attr): body = getattr(prog, attr); break
    if isinstance(prog, list): body = prog
    last = None
    for st in body: last = ev(st)
    return last
'''
    # поставяме в края на файла, сигурно и просто
    if not s.endswith("\n"): s += "\n"
    s += eval_block + "\n"

# 3) Инжектиране на AST път в _cmd_run (ако липсва)
if "Parser V1 AST path" not in s:
    s = re.sub(
        r"(def\s+_cmd_run\(\s*args\s*\)\s*:\s*\n)",
        r"\1"
        r"    # Parser V1 AST path\n"
        r"    try:\n"
        r"        if getattr(args, 'engine', 'vm') == 'ast':\n"
        r"            with open(args.file, 'r', encoding='utf-8') as f:\n"
        r"                _src = f.read()\n"
        r"            _prog = parse(_src)\n"
        r"            return _eval_ast(_prog)\n"
        r"    except Exception:\n"
        r"        pass\n",
        s, count=1
    )

p.write_text(s, encoding="utf-8")
print("[OK] Пачнато: cli/zhar.py (_eval_ast + AST path).")
PY

echo "[OK] Преинсталация (editable)…"
python3 -m pip install -e . >/dev/null

echo "[OK] Готово. Провери с:"
echo "  ZHAR_ENGINE=ast python -m cli.zhar -E ast run examples/parser_v1_demo.zhar"
echo "или smoke теста:"
echo "  ZHAR_ENGINE=ast ZHAR_PY_SAFE=1 pytest -q tests/smoke/test_cli_ast.py::test_parser_v1_runs"
