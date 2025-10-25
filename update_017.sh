#!/usr/bin/env bash
set -euo pipefail

# ========== Конфигурация ==========
PROJECT_DIR="${PROJECT_DIR:-$PWD}"
PUSH_REMOTE="${PUSH_REMOTE:-1}"   # 1=push, 0=без push
TAG_NAME="${TAG_NAME:-v0.1.7-dev0}"

cd "$PROJECT_DIR"
[[ -d cli ]] || { echo "Не намирам ./cli — стартирай от корена на проекта"; exit 1; }

echo "[1/6] Архивиране на текущия cli/zhar.py..."
mkdir -p backups
[[ -f cli/zhar.py ]] && cp -f cli/zhar.py "backups/zhar.py.$(date +%Y%m%d_%H%M%S).bak"

echo "[2/6] Пишa нов cli/zhar.py (0.1.7: функции/върни/обхвати/рекурсия)..."
tee cli/zhar.py > /dev/null <<'PY'
import os
import sys
import math
import argparse
from importlib.metadata import version, PackageNotFoundError

PKG_NAME = "zhar"
DEBUG = os.environ.get("ZHAR_DEBUG") == "1"
LOOP_LIMIT = int(os.environ.get("ZHAR_LOOP_LIMIT", "0") or 0)

# ======================= FALLBACK LEXER =======================
class _Tok:
    __slots__ = ("type","value","line","col")
    def __init__(self, t, v=None, line=1, col=1): self.type, self.value, self.line, self.col = t, v, line, col
    def __repr__(self): return f"_Tok({self.type!r},{self.value!r},{self.line},{self.col})"

# ключови думи (case-insensitive)
_KEYWORDS = {
    # ядро от 0.1.6
    "дай","променлива","върни",
    "ако","тогава","иначе","край",
    "докато","не","и","или",
    "истина","лъжа",
    # 0.1.7: функции
    "функция","крайфункция",
}

def _fallback_lex(src: str):
    out=[]; i=0; n=len(src); ln=1; col=1
    def adv(k=1):
        nonlocal i, ln, col
        for _ in range(k):
            if i<n and src[i]=='\n': ln+=1; col=1
            else: col+=1
            i+=1
    def peek(k=0): 
        j=i+k; return src[j] if j<n else ""
    def is_ident_start(ch): return ch=="_" or ch.isalpha()
    def is_ident_part(ch):  return ch=="_" or ch.isalpha() or ch.isdigit()
    while i<n:
        ch=peek()
        if ch.isspace(): adv(); continue
        if ch=="#": 
            while i<n and peek()!="\n": adv()
            continue
        if ch==";": out.append(_Tok("SEMI",";",ln,col)); adv(); continue
        if ch.isdigit() or (ch=="." and peek(1).isdigit()):
            j=i; jj=col; adv()
            while peek().isdigit(): adv()
            if peek()==".": adv()
            while peek().isdigit(): adv()
            if peek().lower()=="e":
                adv(); 
                if peek() in "+-": adv()
                if not peek().isdigit(): raise SyntaxError(f"Грешна експонента @ {ln}:{col}")
                while peek().isdigit(): adv()
            out.append(_Tok("NUMBER", src[j:i], ln, jj)); continue
        if ch in ('"', "'"):
            quote=ch; j=i; jj=col; adv()
            buf=[]
            while i<n and peek()!=quote:
                if peek()=="\\" and i+1<n: buf.append(src[i+1]); adv(2); continue
                buf.append(peek()); adv()
            if i<n and peek()==quote: adv()
            out.append(_Tok("STRING", quote+"".join(buf)+quote, ln, jj)); continue
        if is_ident_start(ch):
            j=i; jj=col; adv()
            while is_ident_part(peek()): adv()
            ident=src[j:i]
            if ident.lower() in _KEYWORDS: out.append(_Tok("KEYWORD", ident, ln, jj))
            else: out.append(_Tok("IDENT", ident, ln, jj))
            continue
        if ch in "() ,:.":
            out.append(_Tok("PUNCT", ch, ln, col)); adv(); continue
        if ch in "+-*/%=^<>!":
            jj=col; two=ch+peek(1)
            if two in ("**","==","!=", "<=", ">="): out.append(_Tok("OP", two, ln, jj)); adv(2); continue
            out.append(_Tok("OP", ch, ln, jj)); adv(); continue
        raise SyntaxError(f"Непознат символ: {ch!r} @ {ln}:{col}")
    out.append(_Tok("EOF","",ln,col)); return out

# ======================= QUICK PARSER (RD) =======================
class _TS:
    def __init__(self, toks): self.toks=toks; self.i=0
    def cur(self):  return self.toks[self.i]
    def look(self,k=1): j=self.i+k; return self.toks[j] if j<len(self.toks) else self.toks[-1]
    def eat(self, kind=None, val=None):
        t=self.cur()
        if kind and t.type!=kind: raise SyntaxError(f"Очаквам {kind}, получих {t}")
        if val  and (t.value!=val): raise SyntaxError(f"Очаквам {val}, получих {t}")
        self.i+=1; return t
    def match(self, kind, *vals):
        t=self.cur()
        if t.type!=kind: return False
        if vals and t.value not in vals: return False
        self.i+=1; return t

# AST (tuple): NUM, STR, VAR_REF, UNARY, BIN_OP, CMP, NOT, AND, OR, CALL
#              VAR, ASSIGN, PRINT, IF, WHILE, BLOCK
#              FUNC_DEF(name, params, body), RETURN(expr)
def _p_primary(ts:_TS):
    t=ts.cur()
    if t.type=="NUMBER":
        txt=ts.eat("NUMBER").value
        val=float(txt) if (("." in txt) or ("e" in txt.lower())) else int(txt)
        return ("NUM", val)
    if t.type=="STRING":
        s=ts.eat("STRING").value
        if len(s)>=2 and s[0]==s[-1] and s[0] in "'\"": s=s[1:-1]
        return ("STR", s)
    if t.type=="OP" and t.value in ("+","-"):
        op=ts.eat("OP").value
        return ("UNARY", op, _p_primary(ts))
    if t.type=="PUNCT" and t.value=="(":
        ts.eat("PUNCT","("); e=_p_expr(ts); ts.eat("PUNCT",")"); return e
    if t.type in ("IDENT","KEYWORD"):
        name=ts.eat(t.type).value
        if ts.match("PUNCT","("):
            args=[]
            if not ts.match("PUNCT",")"):
                while True:
                    args.append(_p_expr(ts))
                    if ts.match("PUNCT",")"): break
                    ts.eat("PUNCT",",")
            return ("CALL", name, args)
        return ("VAR_REF", name)
    raise SyntaxError(f"Неочакван токен в израз: {t}")

def _p_power(ts):
    node=_p_primary(ts)
    while ts.cur().type=="OP" and ts.cur().value in ("^","**"):
        op=ts.eat("OP").value
        rhs=_p_power(ts)
        node=("BIN_OP", op, node, rhs)
    return node

def _p_term(ts):
    node=_p_power(ts)
    while ts.cur().type=="OP" and ts.cur().value in ("*","/","%"):
        op=ts.eat("OP").value
        node=("BIN_OP", op, node, _p_power(ts))
    return node

def _p_arith(ts):
    node=_p_term(ts)
    while ts.cur().type=="OP" and ts.cur().value in ("+","-"):
        op=ts.eat("OP").value
        node=("BIN_OP", op, node, _p_term(ts))
    return node

def _p_cmp(ts):
    node=_p_arith(ts)
    while ts.cur().type=="OP" and ts.cur().value in ("==","!=", "<","<=",">",">="):
        op=ts.eat("OP").value
        node=("CMP", op, node, _p_arith(ts))
    return node

def _p_not(ts):
    t=ts.cur()
    if t.type=="KEYWORD" and t.value.lower()=="не":
        ts.eat("KEYWORD"); return ("NOT", _p_not(ts))
    return _p_cmp(ts)

def _p_and(ts):
    node=_p_not(ts)
    while ts.cur().type=="KEYWORD" and ts.cur().value.lower()=="и":
        ts.eat("KEYWORD"); rhs=_p_not(ts); node=("AND", node, rhs)
    return node

def _p_expr(ts):
    node=_p_and(ts)
    while ts.cur().type=="KEYWORD" and ts.cur().value.lower()=="или":
        ts.eat("KEYWORD"); rhs=_p_and(ts); node=("OR", node, rhs)
    return node

def _maybe_type_annot(ts):
    # игнорира псевдо-типове: a: Число → пропуска ": <идент>"
    if ts.cur().type=="PUNCT" and ts.cur().value==":":
        ts.eat("PUNCT",":")
        if ts.cur().type in ("IDENT","KEYWORD"): ts.eat(ts.cur().type)

def _parse_params(ts):
    params=[]
    if not ts.match("PUNCT",")"):
        while True:
            n=ts.eat("IDENT").value
            _maybe_type_annot(ts)
            params.append(n)
            if ts.match("PUNCT",")"): break
            ts.eat("PUNCT",",")
    return params

def _p_block(ts, stop_words=None):
    stop_words={w.lower() for w in (stop_words or set())}
    stmts=[]
    while ts.cur().type!="EOF":
        t=ts.cur()
        if t.type=="SEMI": ts.eat("SEMI"); continue
        if t.type=="KEYWORD" and t.value.lower() in stop_words: break
        stmts.append(_p_stmt(ts))
        if ts.cur().type=="SEMI": ts.eat("SEMI")
    return ("BLOCK", stmts)

def _p_stmt(ts):
    t=ts.cur()
    # Функция Име(парам) ... КрайФункция
    if t.type=="KEYWORD" and t.value.lower()=="функция":
        ts.eat("KEYWORD")
        name = ts.eat("IDENT").value
        ts.eat("PUNCT","(")
        params = _parse_params(ts)
        body = _p_block(ts, {"крайфункция"})
        end_kw = ts.eat("KEYWORD").value
        if end_kw.lower()!="крайфункция": raise SyntaxError("Очаквам 'КрайФункция'")
        return ("FUNC_DEF", name, params, body)

    # върни expr
    if t.type=="KEYWORD" and t.value.lower()=="върни":
        ts.eat("KEYWORD"); expr=_p_expr(ts); return ("RETURN", expr)

    # if / while / var / print / assign / expr
    if t.type=="KEYWORD" and t.value.lower()=="ако":
        ts.eat("KEYWORD")
        ts.eat("PUNCT","("); cond=_p_expr(ts); ts.eat("PUNCT",")")
        kw=ts.eat("KEYWORD").value
        if kw.lower()!="тогава": raise SyntaxError("Очаквам 'тогава'")
        then_blk=_p_block(ts, {"иначе","край"})
        else_blk=None
        if ts.cur().type=="KEYWORD" and ts.cur().value.lower()=="иначе":
            ts.eat("KEYWORD"); else_blk=_p_block(ts, {"край"})
        end_kw=ts.eat("KEYWORD").value
        if end_kw.lower()!="край": raise SyntaxError("Очаквам 'Край'")
        return ("IF", cond, then_blk, else_blk)

    if t.type=="KEYWORD" and t.value.lower()=="докато":
        ts.eat("KEYWORD")
        ts.eat("PUNCT","("); cond=_p_expr(ts); ts.eat("PUNCT",")")
        body=_p_block(ts, {"край"})
        end_kw=ts.eat("KEYWORD").value
        if end_kw.lower()!="край": raise SyntaxError("Очаквам 'Край'")
        return ("WHILE", cond, body)

    if t.type=="KEYWORD" and t.value.lower()=="променлива":
        ts.eat("KEYWORD"); name=ts.eat("IDENT").value; ts.eat("OP","="); expr=_p_expr(ts)
        return ("VAR", name, expr)

    if t.type=="KEYWORD" and t.value.lower()=="дай":
        ts.eat("KEYWORD"); expr=_p_expr(ts); return ("PRINT", expr)

    if t.type=="IDENT" and ts.look().type=="OP" and ts.look().value=="=":
        name=ts.eat("IDENT").value; ts.eat("OP","="); expr=_p_expr(ts)
        return ("ASSIGN", name, expr)

    expr=_p_expr(ts); return ("PRINT", expr)

def _quick_parse(code:str):
    ts=_TS(_fallback_lex(code)); prog=[]
    while ts.cur().type!="EOF":
        if ts.cur().type=="SEMI": ts.eat("SEMI"); continue
        prog.append(_p_stmt(ts))
        if ts.cur().type=="SEMI": ts.eat("SEMI")
    return prog

# ======================= EXECUTOR (tuple-AST) =======================
def _truth(v): return not (v is None or v==0 or v==0.0 or v=="" or v is False)

class _Env:
    def __init__(self): self.stack=[{}]
    def push(self): self.stack.append({})
    def pop(self): self.stack.pop()
    def define(self, name, val): self.stack[-1][name]=val
    def set(self, name, val):
        for d in reversed(self.stack):
            if name in d: d[name]=val; return
        self.stack[-1][name]=val
    def get(self, name):
        for d in reversed(self.stack):
            if name in d: return d[name]
        raise NameError(f"Неизвестна променлива: {name}")
    def snapshot(self):
        # shallow копие на веригата за closure
        return [d.copy() for d in self.stack]

class _Return(Exception):
    def __init__(self, value): self.value=value

class _Function:
    __slots__=("name","params","body","closure")
    def __init__(self, name, params, body, closure):
        self.name=name; self.params=params; self.body=body; self.closure=closure

def _builtin(name):
    # Вътрешни функции, вкл. Диапазон() за бъдещ 'За'
    if name == "Диапазон":
        def _rng(a, b, step=1):
            a=int(a); b=int(b); step=int(step)
            if step==0: raise ValueError("Диапазон: стъпка 0")
            out=[]; x=a
            if step>0:
                while x<b: out.append(x); x+=step
            else:
                while x>b: out.append(x); x+=step
            return out
        return _rng
    # математика
    table={
        "sin":math.sin, "cos":math.cos, "tan":math.tan,
        "sqrt":math.sqrt, "abs":abs, "log":math.log, "ln":math.log,
        "log10":math.log10, "exp":math.exp, "pow":pow,
        "корен":math.sqrt,
    }
    return table.get(name)

def _eval_expr(n, env:_Env):
    if isinstance(n, tuple):
        tag=n[0]
        if tag=="NUM": return n[1]
        if tag=="STR": return n[1]
        if tag=="VAR_REF":
            name=n[1]; low=str(name).lower()
            if low in ("истина","true","вярно","истинно"): return True
            if low in ("лъжа","false","невярно"): return False
            if low=="pi": return math.pi
            if low=="e":  return math.e
            return env.get(name)
        if tag=="UNARY":
            op,x=n[1],n[2]; v=_eval_expr(x,env); return (+v) if op=="+" else (-v)
        if tag=="CALL":
            name, args = n[1], n[2]
            argv=[_eval_expr(a,env) for a in args]
            # builtin?
            bf=_builtin(name)
            if bf: return bf(*argv)
            # user func?
            fn = env.get(name)
            if isinstance(fn, _Function):
                return _call_function(fn, argv)
            # позволи python callable в средата (ако по-късно инжектираме)
            if callable(fn): return fn(*argv)
            raise NameError(f"Неизвестна функция: {name}")
        if tag=="BIN_OP":
            op,a,b=n[1],n[2],n[3]; la=_eval_expr(a,env); rb=_eval_expr(b,env)
            if op in ("^","**"): return la**rb
            if op=="+": return la+rb
            if op=="-": return la-rb
            if op=="*": return la*rb
            if op=="/": return la/rb
            if op=="%": return la%rb
            raise RuntimeError(f"Неподдържан оператор: {op}")
        if tag=="CMP":
            op,a,b=n[1],n[2],n[3]; la=_eval_expr(a,env); rb=_eval_expr(b,env)
            if op=="==": return la==rb
            if op=="!=": return la!=rb
            if op=="<":  return la<rb
            if op=="<=": return la<=rb
            if op==">":  return la>rb
            if op==">=": return la>=rb
        if tag=="NOT": return not _truth(_eval_expr(n[1],env))
        if tag=="AND":
            left=_truth(_eval_expr(n[1],env)); return left and _truth(_eval_expr(n[2],env))
        if tag=="OR":
            left=_truth(_eval_expr(n[1],env)); return left or _truth(_eval_expr(n[2],env))
    return n

def _exec_stmt(n, env:_Env):
    if isinstance(n, tuple):
        tag=n[0]
        if tag=="PRINT": print(_eval_expr(n[1],env)); return
        if tag=="VAR":   env.define(n[1], _eval_expr(n[2],env)); return
        if tag=="ASSIGN": env.set(n[1], _eval_expr(n[2],env)); return
        if tag=="BLOCK":
            env.push()
            try:
                for s in n[1]: _exec_stmt(s, env)
            finally:
                env.pop()
            return
        if tag=="IF":
            cond=_truth(_eval_expr(n[1],env)); branch=n[2] if cond else n[3]
            if branch: _exec_stmt(branch, env); return
            return
        if tag=="WHILE":
            iters=0
            while _truth(_eval_expr(n[1],env)):
                if LOOP_LIMIT and iters>=LOOP_LIMIT: raise RuntimeError("WHILE: лимит (ZHAR_LOOP_LIMIT)")
                _exec_stmt(n[2], env); iters+=1
            return
        if tag=="FUNC_DEF":
            name, params, body = n[1], n[2], n[3]
            fn=_Function(name, params, body, env.snapshot())
            env.define(name, fn); return
        if tag=="RETURN":
            val=_eval_expr(n[1],env); raise _Return(val)
        # израз като изречение
        _ = _eval_expr(n,env); return
    raise RuntimeError(f"Неподдържано изречение: {type(n).__name__}")

def _call_function(fn:_Function, argv):
    if len(argv) != len(fn.params):
        raise TypeError(f"{fn.name} очаква {len(fn.params)} аргумента, получени {len(argv)}")
    call_env=_Env()
    call_env.stack = [d.copy() for d in fn.closure] + [{}]
    for k,v in zip(fn.params, argv): call_env.define(k, v)
    try:
        _exec_stmt(fn.body, call_env)
    except _Return as r:
        return r.value
    return None

def _run_quick(program):
    env=_Env()
    for s in program: _exec_stmt(s, env)

# ======================= ПЪТ 1: официален парсер; ПЪТ 2: quick =======================
def _resolve_parse():
    from core.syntax import parser as zparser
    tok_fn=None
    try:
        from core.syntax import lexer as zlexer
        tok_fn=getattr(zlexer,"tokenize",None) or getattr(zlexer,"lex",None)
    except Exception:
        tok_fn=None
    def _try_official(src):
        Parser=getattr(zparser,"Parser")
        if tok_fn:
            tokens=list(tok_fn(src)); obj=Parser(tokens=tokens)
        else:
            obj=Parser()
        for m in ("parse","parse_program","run","__call__"):
            meth=getattr(obj,m,None)
            if callable(meth): return meth() if m!="__call__" else meth(src)
        raise RuntimeError("Parser без parse/run.")
    return _try_official

def run_code(code: str) -> int:
    from core.runtime.interp import run_program as _run_program_official
    parse_fn=_resolve_parse()
    try:
        ast_root=parse_fn(code)
        if DEBUG:
            try: print("[debug] AST root type:", type(ast_root).__name__, file=sys.stderr)
            except Exception: pass
        if isinstance(ast_root, list) and (not ast_root or isinstance(ast_root[0], tuple)):
            _run_quick(ast_root); return 0
        _run_program_official(ast_root); return 0
    except Exception as e:
        if DEBUG: print("[fallback-quick] официалният парсер отказа → quick:", e, file=sys.stderr)
        program=_quick_parse(code); _run_quick(program); return 0

def main() -> int:
    try: ver=version(PKG_NAME)
    except PackageNotFoundError: ver="0.0.0"
    p=argparse.ArgumentParser(prog="zhar", description="ЖАР — CLI")
    p.add_argument("file", nargs="?", help="Път до .zhar файл")
    p.add_argument("-e","--eval", dest="eval_code", help="Изпълни едноредов код")
    p.add_argument("-v","--version", action="store_true", help="Покажи версията")
    args=p.parse_args()
    if args.version: print(ver); return 0
    if args.eval_code is not None: return run_code(args.eval_code)
    if args.file:
        with open(args.file,"r",encoding="utf-8") as f: return run_code(f.read())
    p.print_help(); return 0

if __name__=="__main__":
    raise SystemExit(main())
PY

echo "[3/6] Инсталация (editable) и smoke тестове..."
python3 -m pip install -e .

set +e
echo "---- Smoke 0.1.7 ----"
# Сумирай
zhar -e $'Функция Сумирай(a,b)\n  върни a + b\nКрайФункция\nдай Сумирай(2,3)'
# Лексикален обхват
zhar -e $'променлива x=10\nФункция f()\n  променлива x=5\n  върни x\nКрайФункция\nдай f()\nдай x'
# Рекурсия (Фиб)
zhar -e $'Функция Фиб(n)\n  ако (n <= 1) тогава върни n край\n  върни Фиб(n-1) + Фиб(n-2)\nКрайФункция\nдай Фиб(6)'
# Комбинирано с if/while
zhar -e $'ако (истина) тогава дай "ok" край'
echo "---------------------"
set -e

echo "[4/6] .gitignore (build артефакти)..."
grep -q '\.egg-info/' .gitignore 2>/dev/null || cat >> .gitignore <<'EOF'
# Build artifacts
__pycache__/
*.py[cod]
*.pyo
*.pyd
.eggs/
*.egg-info/
build/
dist/
*.whl
.pytest_cache/
.mypy_cache/
.venv
.env
EOF

echo "[5/6] Commit..."
git add -A
git commit -m "v0.1.7: функции/върни/лексикален обхват/рекурсия; Диапазон(); quick parser+executor" || echo "Няма какво да се комитне."

echo "[6/6] Tag и push..."
git tag -a "$TAG_NAME" -m "0.1.7 functions/return/lexical scope/recursion"
if [[ "$PUSH_REMOTE" == "1" ]]; then
  git push -u origin HEAD || true
  git push origin "$TAG_NAME" || true
else
  echo "Пропускам push (PUSH_REMOTE=0)."
fi

echo "Готово: $TAG_NAME"
