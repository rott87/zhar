tee update_1_0_alpha_full.sh > /dev/null <<'SH'
#!/usr/bin/env bash
set -euo pipefail

ROOT="${PROJECT_DIR:-$PWD}"
cd "$ROOT"

say(){ printf "%s\n" "$*"; }

# ---------- [0] Проверки ----------
[[ -f "pyproject.toml" ]] || { echo "Грешка: липсва pyproject.toml"; exit 1; }
mkdir -p backups std examples core/runtime tools

# ---------- [1] Bump версия → 1.0.0a1 ----------
say "[1/10] Bump версия → 1.0.0a1 …"
# ако има version=... в секция [project] – сменяме първото срещане
if grep -Eq '^[[:space:]]*version[[:space:]]*=' pyproject.toml; then
  sed -i -E '0,/^([[:space:]]*version[[:space:]]*=\s*")[^"]*(")/s//\11.0.0a1\2/' pyproject.toml
else
  # ако няма, вмъкни след [project]
  awk '
    BEGIN{done=0}
    /^\[project\]/ && !done {print; print "version = \"1.0.0a1\""; done=1; next}
    {print}
  ' pyproject.toml > pyproject.toml.tmp && mv pyproject.toml.tmp pyproject.toml
fi

# ---------- [2] core/bytecode.py (ако липсва) ----------
if [[ ! -f core/bytecode.py ]]; then
  say "[2/10] Пиша core/bytecode.py …"
  tee core/bytecode.py >/dev/null <<'PY'
from dataclasses import dataclass
from typing import Any, List, Optional

@dataclass
class Instruction:
    op: str
    arg: Optional[Any] = None

@dataclass
class Code:
    consts: List[Any]
    names: List[str]
    instrs: List[Instruction]
    argnames: Optional[List[str]] = None
    name: str = "<module>"
PY
else
  say "[2/10] core/bytecode.py: вече съществува (оставям)."
fi

# ---------- [3] core/compiler_bc.py (AST → байткод) ----------
say "[3/10] Обновявам core/compiler_bc.py … (tuple-AST → байткод)"
cp -f core/compiler_bc.py "backups/compiler_bc.py.$(date +%Y%m%d_%H%M%S).bak" 2>/dev/null || true
tee core/compiler_bc.py >/dev/null <<'PY'
from typing import Any, List, Tuple, Optional
from .bytecode import Instruction, Code

# Очаква tuple-AST:
# NUM, STR, VAR_REF, UNARY, BIN_OP, CMP, NOT, AND, OR, CALL
# VAR, VAR_ANN, ASSIGN, PRINT, IF, WHILE, BLOCK, FUNC_DEF, RETURN

class Emitter:
    def __init__(self, name="<module>"):
        self.consts: List[Any] = []
        self.names: List[str] = []
        self.code: List[Instruction] = []
        self.name = name
        self.argnames: Optional[List[str]] = None

    def add_const(self, val) -> int:
        try: i = self.consts.index(val)
        except ValueError:
            self.consts.append(val); i = len(self.consts)-1
        return i
    def add_name(self, name) -> int:
        try: i = self.names.index(name)
        except ValueError:
            self.names.append(name); i = len(self.names)-1
        return i
    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg)); return len(self.code)-1
    def patch(self, pos, arg):
        self.code[pos].arg = arg

def compile_program(prog: List[Tuple]) -> Code:
    em = Emitter("<module>")
    for st in prog: emit_stmt(em, st)
    em.emit("RETURN")
    return Code(em.consts, em.names, em.code, name="<module>")

def emit_block(em: Emitter, block):
    assert block[0]=="BLOCK"
    for st in block[1]: emit_stmt(em, st)

def emit_stmt(em: Emitter, s):
    tag = s[0]
    if tag=="PRINT":
        emit_expr(em, s[1]); em.emit("PRINT"); return
    if tag=="VAR":
        name, expr = s[1], s[2]
        emit_expr(em, expr); em.emit("STORE_NAME", em.add_name(name)); return
    if tag=="VAR_ANN":
        name, ann, expr = s[1], s[2], s[3]
        if expr is not None:
            emit_expr(em, expr); em.emit("STORE_NAME", em.add_name(name))
        return
    if tag=="ASSIGN":
        name, expr = s[1], s[2]
        emit_expr(em, expr); em.emit("STORE_NAME", em.add_name(name)); return
    if tag=="IF":
        cond, then_blk, else_blk = s[1], s[2], s[3]
        emit_expr(em, cond)
        jfalse = em.emit("JUMP_IF_FALSE", None)
        emit_block(em, then_blk)
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        if else_blk: emit_block(em, else_blk)
        em.patch(jend, len(em.code)); return
    if tag=="WHILE":
        loop_start = len(em.code)
        emit_expr(em, s[1])
        jexit = em.emit("JUMP_IF_FALSE", None)
        emit_block(em, s[2])
        em.emit("JUMP", loop_start)
        em.patch(jexit, len(em.code)); return
    if tag=="FUNC_DEF":
        name, params, body = s[1], s[2], s[3]
        argnames = [p[0] if isinstance(p,tuple) else p for p in params]
        fem = Emitter(name); fem.argnames = argnames
        emit_block(fem, body); fem.emit("RETURN")
        fcode = Code(fem.consts, fem.names, fem.code, argnames=argnames, name=name)
        cidx = em.add_const(fcode)
        em.emit("MAKE_FUNCTION", cidx)
        em.emit("STORE_NAME", em.add_name(name))
        return
    if tag=="RETURN":
        emit_expr(em, s[1]); em.emit("RETURN"); return
    if tag=="BLOCK":
        emit_block(em, s); return
    emit_expr(em, s); em.emit("PRINT")

def emit_expr(em: Emitter, e):
    tag = e[0]
    if tag=="NUM":
        em.emit("LOAD_CONST", em.add_const(e[1])); return
    if tag=="STR":
        em.emit("LOAD_CONST", em.add_const(e[1])); return
    if tag=="VAR_REF":
        name = e[1]; low = str(name).lower()
        if low in ("истина","true","вярно","истинно"): em.emit("LOAD_CONST", em.add_const(True)); return
        if low in ("лъжа","false","невярно"): em.emit("LOAD_CONST", em.add_const(False)); return
        if low == "pi": em.emit("LOAD_CONST", em.add_const(3.141592653589793)); return
        if low == "e":  em.emit("LOAD_CONST", em.add_const(2.718281828459045)); return
        em.emit("LOAD_NAME", em.add_name(name)); return
    if tag=="UNARY":
        op, x = e[1], e[2]
        emit_expr(em, x)
        if op == "-":
            em.emit("LOAD_CONST", em.add_const(-1))
            em.emit("BINARY_MUL")
        return
    if tag=="CALL":
        name, args = e[1], e[2]
        em.emit("LOAD_NAME", em.add_name(name))
        for a in args: emit_expr(em, a)
        em.emit("CALL", len(args)); return
    if tag=="BIN_OP":
        op,a,b = e[1], e[2], e[3]
        emit_expr(em, a); emit_expr(em, b)
        if   op in ("^","**"): em.emit("BINARY_POW")
        elif op=="+": em.emit("BINARY_ADD")
        elif op=="-": em.emit("BINARY_SUB")
        elif op=="*": em.emit("BINARY_MUL")
        elif op=="/": em.emit("BINARY_DIV")
        elif op=="%": em.emit("BINARY_MOD")
        else: raise RuntimeError(f"Неподдържан оператор {op}")
        return
    if tag=="CMP":
        op,a,b = e[1], e[2], e[3]
        emit_expr(em, a); emit_expr(em, b)
        em.emit("COMPARE_OP", op); return
    if tag=="NOT":
        emit_expr(em, e[1]); em.emit("UNARY_NOT"); return
    if tag=="AND":
        emit_expr(em, e[1])
        jfalse = em.emit("JUMP_IF_FALSE", None)
        emit_expr(em, e[2])
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        em.emit("LOAD_CONST", em.add_const(False))
        em.patch(jend, len(em.code))
        return
    if tag=="OR":
        emit_expr(em, e[1])
        jfalse = em.emit("JUMP_IF_FALSE", None)
        em.emit("LOAD_CONST", em.add_const(True))
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        emit_expr(em, e[2])
        em.patch(jend, len(em.code))
        return
    raise RuntimeError(f"Неочакван израз {tag}")
PY

# ---------- [4] core/vm.py ----------
say "[4/10] Пиша core/vm.py (VM, REPL builtins)…"
cp -f core/vm.py "backups/vm.py.$(date +%Y%m%d_%H%M%S).bak" 2>/dev/null || true
tee core/vm.py >/dev/null <<'PY'
from typing import Any, List, Dict, Optional
from .bytecode import Code
import math, time, random

class Frame:
    __slots__=("code","ip","stack","locals","globals")
    def __init__(self, code: Code, globals: Dict[str,Any], locals: Optional[Dict[str,Any]]=None):
        self.code = code
        self.ip = 0
        self.stack: List[Any] = []
        self.globals = globals
        self.locals = locals if locals is not None else {}

class Function:
    __slots__=("code","globals")
    def __init__(self, code: Code, globals: Dict[str,Any]):
        self.code = code
        self.globals = globals
    def __repr__(self): return f"<Function {self.code.name}({','.join(self.code.argnames or [])})>"

class VM:
    def __init__(self):
        self.frames: List[Frame] = []
        self.builtins = {
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "sqrt": math.sqrt, "abs": abs, "log": math.log, "ln": math.log,
            "log10": math.log10, "exp": math.exp, "pow": pow, "корен": math.sqrt,
            "Цяло": lambda x: int(x),
            "Закръгли": lambda x: round(x),
            "Случайно": lambda : random.random(),
            "Дължина": lambda s: len(str(s)),
            "Подниз": lambda s,a,b=None: str(s)[int(a): int(a)+int(b) if b is not None else None],
            "Индекс": lambda s,x: (str(s).find(str(x)) if isinstance(x,str) else str(s)[int(x)]),
            "Диапазон": self._range_like,
            "Сега": lambda : int(time.time()*1000),
            "Спи": lambda ms: time.sleep(float(ms)/1000.0),
            "pi": math.pi, "e": math.e,
        }

    @staticmethod
    def truth(x): return not (x is None or x==0 or x==0.0 or x=="" or x is False)

    @staticmethod
    def _range_like(a,b,step=1):
        a=int(a); b=int(b); step=int(step)
        out=[]; x=a
        if step==0: raise ValueError("Диапазон: стъпка 0")
        if step>0:
            while x<b: out.append(x); x+=step
        else:
            while x>b: out.append(x); x+=step
        return out

    def run(self, code: Code) -> Any:
        globals: Dict[str,Any] = dict(self.builtins)
        frame = Frame(code, globals)
        self.frames.append(frame)
        try:
            return self._exec_frame(frame)
        finally:
            self.frames.pop()

    def run_module(self, code: Code) -> Dict[str,Any]:
        globals: Dict[str,Any] = dict(self.builtins)
        frame = Frame(code, globals)
        self.frames.append(frame)
        try:
            _ = self._exec_frame(frame)
            return frame.locals.copy()
        finally:
            self.frames.pop()

    def _exec_frame(self, fr: Frame) -> Any:
        instrs = fr.code.instrs; consts = fr.code.consts; names = fr.code.names
        while fr.ip < len(instrs):
            ins = instrs[fr.ip]; fr.ip += 1
            op, arg = ins.op, ins.arg

            if op == "LOAD_CONST": fr.stack.append(consts[arg]); continue
            if op == "LOAD_NAME":
                name = names[arg]
                if name in fr.locals: fr.stack.append(fr.locals[name]); continue
                if name in fr.globals: fr.stack.append(fr.globals[name]); continue
                raise NameError(f"Неизвестно име: {name}")

            if op == "STORE_NAME":
                name = names[arg]; val = fr.stack.pop(); fr.locals[name] = val; continue

            if op == "BINARY_ADD": b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a+b); continue
            if op == "BINARY_SUB": b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a-b); continue
            if op == "BINARY_MUL": b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a*b); continue
            if op == "BINARY_DIV": b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a/b); continue
            if op == "BINARY_MOD": b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a%b); continue
            if op == "BINARY_POW": b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a**b); continue

            if op == "COMPARE_OP":
                b=fr.stack.pop(); a=fr.stack.pop()
                if   arg=="==": fr.stack.append(a==b)
                elif arg=="!=": fr.stack.append(a!=b)
                elif arg=="<":  fr.stack.append(a<b)
                elif arg=="<=": fr.stack.append(a<=b)
                elif arg==">":  fr.stack.append(a>b)
                elif arg==">=": fr.stack.append(a>=b)
                else: raise RuntimeError(f"неподдържан CMP {arg}")
                continue

            if op == "UNARY_NOT": a = fr.stack.pop(); fr.stack.append(not self.truth(a)); continue

            if op == "JUMP": fr.ip = int(arg); continue
            if op == "JUMP_IF_FALSE":
                a = fr.stack.pop()
                if not self.truth(a): fr.ip = int(arg)
                continue

            if op == "MAKE_FUNCTION":
                fcode: Code = consts[arg]
                fr.stack.append(Function(fcode, fr.globals.copy()))
                continue

            if op == "CALL":
                nargs = int(arg); args = [fr.stack.pop() for _ in range(nargs)][::-1]
                fn = fr.stack.pop()
                if isinstance(fn, Function):
                    lcls = {}
                    for i, name in enumerate(fn.code.argnames or []):
                        if i < len(args): lcls[name] = args[i]
                    nfr = Frame(fn.code, fn.globals, lcls)
                    self.frames.append(nfr)
                    try:
                        retval = self._exec_frame(nfr)
                    finally:
                        self.frames.pop()
                    fr.stack.append(retval)
                elif callable(fn):
                    fr.stack.append(fn(*args))
                else:
                    raise TypeError(f"Обектът не е функция: {fn}")
                continue

            if op == "PRINT": v = fr.stack.pop(); print(v); continue
            if op == "RETURN": return fr.stack.pop() if fr.stack else None
            raise RuntimeError(f"Неизвестна инструкция: {op}")
        return None
PY

# ---------- [5] core/compiler.py (фасада + legacy шими) ----------
say "[5/10] Пиша core/compiler.py (фасада + legacy шими)…"
cp -f core/compiler.py "backups/compiler.py.$(date +%Y%m%d_%H%M%S).bak" 2>/dev/null || true
tee core/compiler.py >/dev/null <<'PY'
from typing import List, Tuple
from .bytecode import Code
from .compiler_bc import compile_program

def compile_to_vm(prog: List[Tuple]) -> Code:
    return compile_program(prog)

# ---- Legacy shims (за старите импорти) ----
def compile_source(src: str, *, engine: str = "vm"):
    raise NotImplementedError(
        "compile_source() е премахнато в 1.0; използвай CLI (zhar run -e) "
        "или parse→compile_to_vm върху tuple-AST."
    )

def compile_file(path: str, *, engine: str = "vm"):
    with open(path, "r", encoding="utf-8") as f:
        return compile_source(f.read(), engine=engine)

class Compiler:
    """Shim клас за съвместимост; не се използва от новия VM път."""
    def __init__(self, *a, **kw): pass
    def compile(self, *a, **kw):
        raise NotImplementedError("Compiler.compile() е премахнато; ползвай compile_to_vm(...)")
    def compile_source(self, src: str, *a, **kw):
        raise NotImplementedError("Compiler.compile_source() е премахнато; ползвай CLI (zhar run -e)")
    def compile_file(self, path: str, *a, **kw):
        with open(path, "r", encoding="utf-8") as f:
            return self.compile_source(f.read(), *a, **kw)
PY

# ---------- [6] core/typecheck.py (минимален no-op, ако липсва) ----------
if [[ ! -f core/typecheck.py ]]; then
  say "[6/10] Пиша core/typecheck.py (минимален typecheck_quick)…"
  tee core/typecheck.py >/dev/null <<'PY'
from typing import List, Tuple

def typecheck_quick(program: List[Tuple]) -> list[str]:
    # Минимален checker: без грешки (alfa).
    # IMPORT да е no-op – не връща грешки.
    return []
PY
else
  say "[6/10] core/typecheck.py: съществува (оставям)."
fi

# ---------- [7] CLI (run|repl + импорти) ----------
say "[7/10] Обновявам cli/zhar.py (REPL, import loader, подкоманди)…"
cp -f cli/zhar.py "backups/zhar.py.$(date +%Y%m%d_%H%M%S).bak" 2>/dev/null || true
tee cli/zhar.py >/dev/null <<'PY'
import os, sys, argparse, pathlib
from importlib.metadata import version, PackageNotFoundError
from core.typecheck import typecheck_quick
from core.compiler import compile_to_vm
from core.vm import VM

PKG_NAME="zhar"
def _ver():
    try: return version(PKG_NAME)
    except Exception: return "0.0.0"

# ---------- Лексер/парсер (tuple-AST) ----------
class _Tok:
    __slots__=("type","value","line","col")
    def __init__(self,t,v=None,line=1,col=1): self.type,self.value,self.line,self.col=t,v,line,col
_KEYWORDS={"дай","променлива","върни","ако","тогава","иначе","край","докато","не","и","или","истина","лъжа","функция","крайфункция","нека","импортирай"}

def _fallback_lex(src:str):
    out=[]; i=0; n=len(src); ln=1; col=1
    def adv(k=1):
        nonlocal i,ln,col
        for _ in range(k):
            if i<n and src[i]=="\n": ln+=1; col=1
            else: col+=1
            i+=1
    def peek(k=0): j=i+k; return src[j] if j<n else ""
    def is_id0(ch): return ch=="_" or ch.isalpha()
    def is_id(ch):  return ch=="_" or ch.isalpha() or ch.isdigit()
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
            out.append(_Tok("NUMBER",src[j:i],ln,jj)); continue
        if ch in ('"', "'"):
            q=ch; j=i; jj=col; adv(); buf=[]
            while i<n and peek()!=q:
                if peek()=="\\" and i+1<n: buf.append(src[i+1]); adv(2); continue
                buf.append(peek()); adv()
            if i<n and peek()==q: adv()
            out.append(_Tok("STRING", q+"".join(buf)+q, ln, jj)); continue
        if is_id0(ch):
            j=i; jj=col; adv()
            while is_id(peek()): adv()
            ident=src[j:i]
            (out.append(_Tok("KEYWORD",ident,ln,jj)) if ident.lower() in _KEYWORDS
             else out.append(_Tok("IDENT",ident,ln,jj)))
            continue
        if ch in "() ,:.":
            out.append(_Tok("PUNCT",ch,ln,col)); adv(); continue
        if ch in "+-*/%=^<>!":
            jj=col; two=ch+peek(1)
            if two in ("**","==","!=", "<=", ">="): out.append(_Tok("OP",two,ln,jj)); adv(2); continue
            out.append(_Tok("OP",ch,ln,jj)); adv(); continue
        raise SyntaxError(f"Непознат символ: {ch!r} @ {ln}:{col}")
    out.append(_Tok("EOF","",ln,col)); return out

class _TS:
    def __init__(self,toks): self.toks=toks; self.i=0
    def cur(self): return self.toks[self.i]
    def look(self,k=1): j=self.i+k; return self.toks[j] if j<len(self.toks) else self.toks[-1]
    def eat(self,kind=None,val=None):
        t=self.cur()
        if kind and t.type!=kind: raise SyntaxError(f"Очаквам {kind}, получих {t}")
        if val and t.value!=val:  raise SyntaxError(f"Очаквам {val}, получих {t}")
        self.i+=1; return t
    def match(self,kind,*vals):
        t=self.cur()
        if t.type!=kind: return False
        if vals and t.value not in vals: return False
        self.i+=1; return t

def _maybe_type_annot(ts):
    if ts.cur().type=="PUNCT" and ts.cur().value==":":
        ts.eat("PUNCT",":"); return ts.eat(ts.cur().type).value
    return None

def _parse_params(ts):
    params=[]
    if not ts.match("PUNCT",")"):
        while True:
            n = ts.eat("IDENT").value
            ann = _maybe_type_annot(ts)
            params.append((n, ann) if ann else n)
            if ts.match("PUNCT",")"): break
            ts.eat("PUNCT",",")
    return params

def _p_primary(ts:_TS):
    t=ts.cur()
    if t.type=="NUMBER":
        txt=ts.eat("NUMBER").value
        return ("NUM", float(txt) if (("." in txt) or ("e" in txt.lower())) else int(txt))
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
    if t.type=="KEYWORD" and t.value.lower()=="импортирай":
        ts.eat("KEYWORD"); mod=ts.eat("STRING").value
        if len(mod)>=2 and mod[0]==mod[-1] and mod[0] in "'\"": mod=mod[1:-1]
        return ("IMPORT", mod)
    if t.type=="KEYWORD" and t.value.lower()=="функция":
        ts.eat("KEYWORD"); name=ts.eat("IDENT").value; ts.eat("PUNCT","(")
        params=_parse_params(ts); ret_ann=None
        if ts.cur().type=="PUNCT" and ts.cur().value==":": ret_ann=_maybe_type_annot(ts)
        body=_p_block(ts, {"крайфункция"}); end_kw=ts.eat("KEYWORD").value
        if end_kw.lower()!="крайфункция": raise SyntaxError("Очаквам 'КрайФункция'")
        return ("FUNC_DEF", name, params, body) if ret_ann is None else ("FUNC_DEF", name, params, body, ret_ann)
    if t.type=="KEYWORD" and t.value.lower()=="върни": ts.eat("KEYWORD"); expr=_p_expr(ts); return ("RETURN", expr)
    if t.type=="KEYWORD" and t.value.lower()=="ако":
        ts.eat("KEYWORD"); ts.eat("PUNCT","("); cond=_p_expr(ts); ts.eat("PUNCT",")")
        kw=ts.eat("KEYWORD").value
        if kw.lower()!="тогава": raise SyntaxError("Очаквам 'тогава'")
        then=_p_block(ts, {"иначе","край"}); els=None
        if ts.cur().type=="KEYWORD" and ts.cur().value.lower()=="иначе":
            ts.eat("KEYWORD"); els=_p_block(ts, {"край"})
        end_kw=ts.eat("KEYWORD").value
        if end_kw.lower()!="край": raise SyntaxError("Очаквам 'Край'")
        return ("IF", cond, then, els)
    if t.type=="KEYWORD" and t.value.lower()=="докато":
        ts.eat("KEYWORD"); ts.eat("PUNCT","("); cond=_p_expr(ts); ts.eat("PUNCT",")")
        body=_p_block(ts, {"край"}); end_kw=ts.eat("KEYWORD").value
        if end_kw.lower()!="край": raise SyntaxError("Очаквам 'Край'")
        return ("WHILE", cond, body)
    if t.type=="KEYWORD" and t.value.lower()=="нека":
        ts.eat("KEYWORD"); name=ts.eat("IDENT").value
        ann=None
        if ts.cur().type=="PUNCT" and ts.cur().value==":": ann=_maybe_type_annot(ts)
        expr=None
        if ts.cur().type=="OP" and ts.cur().value=="=": ts.eat("OP","="); expr=_p_expr(ts)
        return ("VAR_ANN", name, ann, expr)
    if t.type=="KEYWORD" and t.value.lower()=="променлива":
        ts.eat("KEYWORD"); name=ts.eat("IDENT").value; ts.eat("OP","="); expr=_p_expr(ts)
        return ("VAR", name, expr)
    if t.type=="KEYWORD" and t.value.lower()=="дай": ts.eat("KEYWORD"); expr=_p_expr(ts); return ("PRINT", expr)
    if t.type=="IDENT" and ts.look().type=="OP" and ts.look().value=="=":
        name=ts.eat("IDENT").value; ts.eat("OP","="); expr=_p_expr(ts)
        return ("ASSIGN", name, expr)
    expr=_p_expr(ts); return ("PRINT", expr)

def _quick_parse(code:str):
    ts=_TS(_fallback_lex(code)); prog=[]
    while ts.cur().type!="EOF":
        if ts.cur().type=="SEMI": ts.eat("SEMI"); continue
        prog.append(_p_stmt(ts)); 
        if ts.cur().type=="SEMI": ts.eat("SEMI")
    return prog

# ---------- Импорт-лоудър ----------
_MODULE_CACHE = {}
def _std_dir() -> pathlib.Path:
    here = pathlib.Path(__file__).resolve().parent
    return (here.parent / "std").resolve()

def _resolve_module_path(name: str) -> pathlib.Path:
    cand = [pathlib.Path(os.getcwd())/f"{name}.zhar", _std_dir()/f"{name}.zhar"]
    for p in cand:
        if p.exists(): return p
    raise FileNotFoundError(f"Модул '{name}' не е намерен")

def _load_module(name: str, vm: VM):
    if name in _MODULE_CACHE: return _MODULE_CACHE[name]
    try:
        p = _resolve_module_path(name)
        src = p.read_text(encoding="utf-8")
        program = _quick_parse(src)
        errs = typecheck_quick(program)
        if errs: raise SystemExit(";\n".join(errs))
        code = compile_to_vm(program)
        ns = vm.run_module(code)
    except FileNotFoundError:
        ns = {}
    _MODULE_CACHE[name] = ns
    return ns

def _strip_imports(program):
    mods, rest = [], []
    for st in program:
        if isinstance(st, tuple) and st and st[0]=="IMPORT": mods.append(st[1])
        else: rest.append(st)
    return mods, rest

# ---------- Изпълнение ----------
def run_source(code: str, *, engine: str = "vm") -> int:
    program = _quick_parse(code)
    mods, core_prog = _strip_imports(program)
    if engine == "vm":
        errs = typecheck_quick(core_prog)
        if errs:
            for e in errs: print(e, file=sys.stderr)
            raise SystemExit(2)
        vm = VM()
        for m in mods: vm.builtins.update(_load_module(m, vm))
        code = compile_to_vm(core_prog)
        vm.run(code)
        return 0
    else:
        for st in core_prog:
            if st[0]=="PRINT": print("<ast>", st[1])
        return 0

# ---------- CLI ----------
def _cmd_run(args):
    if args.eval is not None: return run_source(args.eval, engine=args.engine)
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            return run_source(f.read(), engine=args.engine)
    print("Липсва -e/--eval или файл."); return 1

def _cmd_repl(args):
    print(f"ЖАР { _ver() } — REPL (празен ред изпълнява буфера; Ctrl-D за край)")
    buf=[]
    while True:
        try: line=input("» ")
        except EOFError: print(); break
        if not line.strip():
            src="\n".join(buf).strip(); buf=[]
            if not src: continue
            try: run_source(src, engine=args.engine)
            except SystemExit as se:
                if se.code not in (0,None): print(f"[грешка] код {se.code}")
            except Exception as e: print("[грешка]", e)
            continue
        buf.append(line)

def _cmd_fmt(args): print("fmt: placeholder"); return 0
def _cmd_test(args):
    import subprocess, shutil
    if not shutil.which("pytest"): print("pytest не е инсталиран."); return 2
    return subprocess.call(["pytest","-q"])

def main()->int:
    p=argparse.ArgumentParser(prog="zhar", description="ЖАР — CLI")
    p.add_argument("--version", action="store_true", help="Покажи версията и излез")
    sub=p.add_subparsers(dest="cmd")

    sp=sub.add_parser("run", help="Изпълни файл или код (-e)")
    sp.add_argument("file", nargs="?", help="Път до .zhar файл")
    sp.add_argument("-e","--eval", dest="eval", help="Едноредов код")
    sp.add_argument("-E","--engine", choices=["vm","ast"], default=os.environ.get("ZHAR_ENGINE","vm"))
    sp.set_defaults(func=_cmd_run)

    sp=sub.add_parser("repl", help="Интерактивна конзола")
    sp.add_argument("-E","--engine", choices=["vm","ast"], default=os.environ.get("ZHAR_ENGINE","vm"))
    sp.set_defaults(func=_cmd_repl)

    sub.add_parser("fmt", help="Форматиране (placeholder)").set_defaults(func=_cmd_fmt)
    sub.add_parser("test", help="Тестове (pytest)").set_defaults(func=_cmd_test)

    # обратна съвместимост: zhar -e / zhar файл
    p.add_argument("-e","--eval", dest="eval", help=argparse.SUPPRESS)
    p.add_argument("-E","--engine", choices=["vm","ast"], default=os.environ.get("ZHAR_ENGINE","vm"))
    p.add_argument("file", nargs="?", help=argparse.SUPPRESS)

    args=p.parse_args()
    if args.version: print(_ver()); return 0
    if getattr(args,"cmd",None) is None:
        if args.eval is not None or args.file: return _cmd_run(args)
        return _cmd_repl(args)
    return args.func(args)

if __name__=="__main__":
    raise SystemExit(main())
PY

# ---------- [8] std и примери ----------
say "[8/10] std/ и примери…"
mkdir -p std examples
tee std/Математика.zhar >/dev/null <<'Z'
# Модул Математика (ядрото е във VM builtins)
Z
tee std/Низове.zhar >/dev/null <<'Z'
# Модул Низове (ядрото е във VM builtins)
Z
tee std/Време.zhar >/dev/null <<'Z'
# Модул Време (ядрото е във VM builtins)
Z
tee examples/hello.zhar >/dev/null <<'Z'
Импортирай "Математика"
дай "Здравей, свят!"
дай Цяло(3.6)
Z

# ---------- [9] Инсталация и smoke ----------
say "[9/10] Инсталация (editable) и smoke…"
python3 -m pip install -e .
set +e
echo -n "Версия: "; zhar --version
zhar run examples/hello.zhar
zhar run -e 'променлива x=1; докато (x<4) дай x; x=x+1 край'
zhar run -e $'Функция ф(n)\n ако (n<=1) тогава върни n край\n върни ф(n-1)+ф(n-2)\nКрайФункция\nдай ф(6)'
zhar run -e 'Импортирай "Време"; дай Сега()'
rc=$?
set -e
[[ $rc -eq 0 ]] || { echo "Smoke FAILED (rc=$rc)"; exit 2; }

# ---------- [10] Git commit/tag/push ----------
say "[10/10] Git commit/tag/push…"
git add -A
git commit -m "1.0.0a1: REPL, import loader, std skeleton, VM builtins, CLI подкоманди; шими за legacy импорти" || echo "Няма промени за commit."
if git show-ref --tags --verify --quiet "refs/tags/v1.0.0a1"; then
  TS="$(date +%Y%m%d_%H%M%S)"
  git tag -a "v1.0.0a1-${TS}" -m "1.0.0a1 (${TS})"
  git push -u origin HEAD || true
  git push origin "v1.0.0a1-${TS}" || true
else
  git tag -a v1.0.0a1 -m "1.0.0a1"
  git push -u origin HEAD || true
  git push origin v1.0.0a1 || true
fi

echo "Готово: 1.0.0a1."
SH

chmod +x update_1_0_alpha_full.sh
./update_1_0_alpha_full.sh
