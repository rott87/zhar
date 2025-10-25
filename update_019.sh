#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/9] Bump версия → 0.1.9.dev0 ..."
if [[ -f pyproject.toml ]]; then
  python3 - <<'PY'
import re,io
p="pyproject.toml"; s=io.open(p,encoding="utf-8").read()
s=re.sub(r'(?m)^(\\s*version\\s*=\\s*)["\\\']([^"\\\']*)["\\\']', r'\\1"0.1.9.dev0"', s, count=1)
io.open(p,"w",encoding="utf-8").write(s)
print("pyproject.toml: version -> 0.1.9.dev0")
PY
else
  echo "Грешка: няма pyproject.toml"; exit 1
fi

echo "[2/9] core/bytecode.py (IR)…"
mkdir -p core tools backups core/vm
cp -f cli/zhar.py "backups/zhar.py.$(date +%Y%m%d_%H%M%S).bak" || true

tee core/bytecode.py > /dev/null <<'PY'
from dataclasses import dataclass
from typing import Any, List, Optional

# Инструкции за стекова VM
# Опкодове като стрингове за простота
#  - LOAD_CONST i
#  - LOAD_NAME i
#  - STORE_NAME i
#  - BINARY_ADD|SUB|MUL|DIV|MOD|POW
#  - COMPARE_OP op   (op in: ==,!=,<,<=,>,>=)
#  - UNARY_NOT
#  - JUMP target
#  - JUMP_IF_FALSE target
#  - CALL nargs
#  - RETURN
#  - PRINT
#  - MAKE_FUNCTION code_index, nargs

@dataclass
class Instruction:
    op: str
    arg: Optional[Any] = None

@dataclass
class Code:
    consts: List[Any]
    names: List[str]
    instrs: List[Instruction]
    argnames: Optional[List[str]] = None   # само за функции
    name: str = "<module>"
PY

echo "[3/9] core/gc.py (минимален RC)…"
tee core/gc.py > /dev/null <<'PY'
# Минимален "референтен брояч" интерфейс (демо).
# В Python реална нужда няма, но оставяме куки за бъдещ колектор.
class RC:
    __slots__=("obj","rc")
    def __init__(self, obj): self.obj=obj; self.rc=1
def inc(x): 
    if isinstance(x, RC): x.rc+=1
    return x
def dec(x):
    if isinstance(x, RC):
        x.rc-=1
        if x.rc<=0:
            # hook: освобождаване
            x.obj=None
    return None
PY

echo "[4/9] core/compiler_bc.py (AST → байткод)…"
tee core/compiler_bc.py > /dev/null <<'PY'
from typing import Any, List, Tuple, Optional
from .bytecode import Instruction, Code

# Очаква tuple-AST от quick парсера:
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
    em.emit("RETURN")  # implicit
    return Code(em.consts, em.names, em.code, name="<module>")

def emit_block(em: Emitter, block):
    assert block[0]=="BLOCK"
    for st in block[1]:
        emit_stmt(em, st)

def emit_stmt(em: Emitter, s):
    tag = s[0]
    if tag=="PRINT":
        emit_expr(em, s[1]); em.emit("PRINT"); return
    if tag=="VAR":
        name, expr = s[1], s[2]
        emit_expr(em, expr)
        em.emit("STORE_NAME", em.add_name(name))
        return
    if tag=="VAR_ANN":
        name, ann, expr = s[1], s[2], s[3]
        if expr is not None:
            emit_expr(em, expr)
            em.emit("STORE_NAME", em.add_name(name))
        return
    if tag=="ASSIGN":
        name, expr = s[1], s[2]
        emit_expr(em, expr)
        em.emit("STORE_NAME", em.add_name(name))
        return
    if tag=="IF":
        cond, then_blk, else_blk = s[1], s[2], s[3]
        emit_expr(em, cond)
        jfalse = em.emit("JUMP_IF_FALSE", None)
        emit_block(em, then_blk)
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        if else_blk:
            emit_block(em, else_blk)
        em.patch(jend, len(em.code))
        return
    if tag=="WHILE":
        loop_start = len(em.code)
        emit_expr(em, s[1])
        jexit = em.emit("JUMP_IF_FALSE", None)
        emit_block(em, s[2])
        em.emit("JUMP", loop_start)
        em.patch(jexit, len(em.code))
        return
    if tag=="FUNC_DEF":
        # s = ("FUNC_DEF", name, params, body[, ret_ann])
        name, params, body = s[1], s[2], s[3]
        argnames = [p[0] if isinstance(p,tuple) else p for p in params]
        fem = Emitter(name)
        fem.argnames = argnames
        emit_block(fem, body)
        fem.emit("RETURN")  # implicit None
        fcode = Code(fem.consts, fem.names, fem.code, argnames=argnames, name=name)
        cidx = em.add_const(fcode)
        em.emit("MAKE_FUNCTION", cidx)
        em.emit("STORE_NAME", em.add_name(name))
        return
    if tag=="RETURN":
        emit_expr(em, s[1]); em.emit("RETURN"); return
    if tag=="BLOCK":
        emit_block(em, s); return
    # default: evaluate as expression (print in language semantics)
    emit_expr(em, s); em.emit("PRINT")

def emit_expr(em: Emitter, e):
    tag = e[0]
    if tag=="NUM":
        em.emit("LOAD_CONST", em.add_const(e[1])); return
    if tag=="STR":
        em.emit("LOAD_CONST", em.add_const(e[1])); return
    if tag=="VAR_REF":
        name = e[1]
        # булеви константи на ниво компилация
        low = str(name).lower()
        if low in ("истина","true","вярно","истинно"):
            em.emit("LOAD_CONST", em.add_const(True)); return
        if low in ("лъжа","false","невярно"):
            em.emit("LOAD_CONST", em.add_const(False)); return
        if low == "pi":
            em.emit("LOAD_CONST", em.add_const(3.141592653589793)); return
        if low == "e":
            em.emit("LOAD_CONST", em.add_const(2.718281828459045)); return
        em.emit("LOAD_NAME", em.add_name(name)); return
    if tag=="UNARY":
        op, x = e[1], e[2]
        emit_expr(em, x)
        if op == "-":
            em.emit("LOAD_CONST", em.add_const(-1))
            em.emit("BINARY_MUL")
        else:
            # унарно +
            pass
        return
    if tag=="CALL":
        name, args = e[1], e[2]
        em.emit("LOAD_NAME", em.add_name(name))
        for a in args: emit_expr(em, a)
        em.emit("CALL", len(args)); return
    if tag=="BIN_OP":
        op,a,b = e[1], e[2], e[3]
        emit_expr(em, a); emit_expr(em, b)
        if op in ("^","**"): em.emit("BINARY_POW")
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
        # кратка оценка: if not left -> jump
        emit_expr(em, e[1])
        jfalse = em.emit("JUMP_IF_FALSE", None)
        emit_expr(em, e[2])
        jend = em.emit("JUMP", None)
        # false клон
        em.patch(jfalse, len(em.code))
        em.emit("LOAD_CONST", em.add_const(False))
        em.patch(jend, len(em.code))
        return
    if tag=="OR":
        emit_expr(em, e[1])
        jfalse = em.emit("JUMP_IF_FALSE", None)
        # true → short-circuit
        em.emit("LOAD_CONST", em.add_const(True))
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        emit_expr(em, e[2])
        em.patch(jend, len(em.code))
        return
    raise RuntimeError(f"Неочакван израз {tag}")
PY

echo "[5/9] core/vm.py (изпълнител)…"
tee core/vm.py > /dev/null <<'PY'
from typing import Any, List, Dict, Optional
from .bytecode import Code, Instruction
import math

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
            "log10": math.log10, "exp": math.exp, "pow": pow,
            "корен": math.sqrt,
            "Диапазон": self._range_like,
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
        globals: Dict[str,Any] = dict(self.builtins)  # отделни глобали
        frame = Frame(code, globals)
        self.frames.append(frame)
        ret = self._exec_frame(frame)
        self.frames.pop()
        return ret

    def _exec_frame(self, fr: Frame) -> Any:
        code = fr.code
        instrs = code.instrs
        consts = code.consts
        names  = code.names

        while fr.ip < len(instrs):
            ins = instrs[fr.ip]; fr.ip += 1
            op, arg = ins.op, ins.arg

            if op == "LOAD_CONST":
                fr.stack.append(consts[arg]); continue
            if op == "LOAD_NAME":
                name = names[arg]
                if name in fr.locals: fr.stack.append(fr.locals[name])
                elif name in fr.globals: fr.stack.append(fr.globals[name])
                else: raise NameError(f"Неизвестно име: {name}")
                continue
            if op == "STORE_NAME":
                name = names[arg]; val = fr.stack.pop()
                fr.locals[name] = val
                continue

            if op == "BINARY_ADD":
                b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a+b); continue
            if op == "BINARY_SUB":
                b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a-b); continue
            if op == "BINARY_MUL":
                b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a*b); continue
            if op == "BINARY_DIV":
                b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a/b); continue
            if op == "BINARY_MOD":
                b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a%b); continue
            if op == "BINARY_POW":
                b=fr.stack.pop(); a=fr.stack.pop(); fr.stack.append(a**b); continue

            if op == "COMPARE_OP":
                b=fr.stack.pop(); a=fr.stack.pop()
                if arg=="==": fr.stack.append(a==b)
                elif arg=="!=": fr.stack.append(a!=b)
                elif arg=="<":  fr.stack.append(a<b)
                elif arg=="<=": fr.stack.append(a<=b)
                elif arg==">":  fr.stack.append(a>b)
                elif arg==">=": fr.stack.append(a>=b)
                else: raise RuntimeError(f"неподдържан CMP {arg}")
                continue

            if op == "UNARY_NOT":
                a = fr.stack.pop()
                fr.stack.append(not self.truth(a))
                continue

            if op == "JUMP":
                fr.ip = arg; continue
            if op == "JUMP_IF_FALSE":
                a = fr.stack.pop()
                if not self.truth(a): fr.ip = arg
                continue

            if op == "MAKE_FUNCTION":
                fcode: Code = consts[arg]
                fr.stack.append(Function(fcode, fr.globals.copy()))
                continue

            if op == "CALL":
                nargs = int(arg)
                args = [fr.stack.pop() for _ in range(nargs)][::-1]
                fn = fr.stack.pop()
                if isinstance(fn, Function):
                    # new frame with its globals; locals from args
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

            if op == "PRINT":
                v = fr.stack.pop()
                print(v)
                continue

            if op == "RETURN":
                return fr.stack.pop() if fr.stack else None

            raise RuntimeError(f"Неизвестна инструкция: {op}")
        return None
PY

echo "[6/9] core/compiler.py (фасада)…"
tee core/compiler.py > /dev/null <<'PY'
from typing import List, Tuple
from .bytecode import Code
from .compiler_bc import compile_program

def compile_to_vm(prog: List[Tuple]) -> Code:
    return compile_program(prog)
PY

echo "[7/9] tools/dis.py (дизасемблер)…"
mkdir -p tools
tee tools/dis.py > /dev/null <<'PY'
from core.bytecode import Code
from typing import Optional

def dis(code: Code, indent: int = 0):
    pad = " "*indent
    print(f"{pad}Code {code.name} (consts={len(code.consts)}, names={len(code.names)}, n={len(code.instrs)})")
    for i, ins in enumerate(code.instrs):
        print(f"{pad}  {i:04d}: {ins.op} {'' if ins.arg is None else ins.arg}")
    for i, c in enumerate(code.consts):
        if isinstance(c, Code):
            print(f"{pad}  const[{i}]: <Code {c.name}>")
            dis(c, indent+4)
        else:
            print(f"{pad}  const[{i}]: {c!r}")
PY

echo "[8/9] Обновявам cli/zhar.py за VM engine…"
tee cli/zhar.py > /dev/null <<'PY'
import os, sys, math, argparse
from importlib.metadata import version, PackageNotFoundError

from core.typecheck import typecheck_quick
from core.compiler import compile_to_vm
from core.vm import VM

PKG_NAME="zhar"
DEBUG = os.environ.get("ZHAR_DEBUG")=="1"

# ---------- Fallback лексер/парсер (tuple AST) (от 0.1.8, съкратена версия) ----------
class _Tok:
    __slots__=("type","value","line","col")
    def __init__(self,t,v=None,line=1,col=1): self.type,self.value,self.line,self.col=t,v,line,col

_KEYWORDS={"дай","променлива","върни","ако","тогава","иначе","край","докато","не","и","или","истина","лъжа","функция","крайфункция","нека"}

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
        ts.eat("PUNCT",":")
        return ts.eat(ts.cur().type).value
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
    if t.type=="KEYWORD" and t.value.lower()=="функция":
        ts.eat("KEYWORD")
        name=ts.eat("IDENT").value
        ts.eat("PUNCT","(")
        params=_parse_params(ts)
        ret_ann=None
        if ts.cur().type=="PUNCT" and ts.cur().value==":":
            ret_ann=_maybe_type_annot(ts)
        body=_p_block(ts, {"крайфункция"})
        end_kw=ts.eat("KEYWORD").value
        if end_kw.lower()!="крайфункция": raise SyntaxError("Очаквам 'КрайФункция'")
        return ("FUNC_DEF", name, params, body) if ret_ann is None else ("FUNC_DEF", name, params, body, ret_ann)

    if t.type=="KEYWORD" and t.value.lower()=="върни":
        ts.eat("KEYWORD"); expr=_p_expr(ts); return ("RETURN", expr)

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
        if ts.cur().type=="OP" and ts.cur().value=="=":
            ts.eat("OP","="); expr=_p_expr(ts)
        return ("VAR_ANN", name, ann, expr)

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

# ---------- Изпълнение ----------
def _run_vm(program):
    # типова проверка преди компилация
    errs = typecheck_quick(program)
    if errs:
        for e in errs: print(e, file=sys.stderr)
        raise SystemExit(2)
    code = compile_to_vm(program)
    vm = VM()
    vm.run(code)

def _run_ast_quick(program):
    # резервен бърз изпълнител (минимален): печат на изрази
    # тук целта е само да има AST engine за сравнение
    from math import pi, e
    env = {"pi":pi, "e":e, "истина":True, "лъжа":False}
    def truth(x): return not (x is None or x==0 or x==0.0 or x=="" or x is False)
    def eval_expr(n):
        if isinstance(n, tuple):
            tag=n[0]
            if tag=="NUM": return n[1]
            if tag=="STR": return n[1]
            if tag=="VAR_REF": return env.get(n[1], None)
            if tag=="UNARY": return (+eval_expr(n[2]) if n[1]=="+" else -eval_expr(n[2]))
            if tag=="BIN_OP":
                a=eval_expr(n[2]); b=eval_expr(n[3]); op=n[1]
                return {"^":a**b,"**":a**b,"+":a+b,"-":a-b,"*":a*b,"/":a/b,"%":a%b}[op]
            if tag=="CMP":
                a=eval_expr(n[2]); b=eval_expr(n[3]); op=n[1]
                return {"==":a==b,"!=":a!=b,"<":a<b,"<=":a<=b,">":a>b,">=":a>=b}[op]
            if tag=="NOT": return not truth(eval_expr(n[1]))
            if tag=="AND": return truth(eval_expr(n[1])) and truth(eval_expr(n[2]))
            if tag=="OR":  return truth(eval_expr(n[1])) or  truth(eval_expr(n[2]))
        return n
    for st in program:
        if st[0]=="PRINT": print(eval_expr(st[1]))
    return 0

def run_code(code: str, *, engine: str = "vm") -> int:
    program = _quick_parse(code)
    if engine == "vm":
        _run_vm(program); return 0
    else:
        _run_ast_quick(program); return 0

def main()->int:
    try: ver=version(PKG_NAME)
    except PackageNotFoundError: ver="0.0.0"
    p=argparse.ArgumentParser(prog="zhar", description="ЖАР — CLI")
    p.add_argument("file", nargs="?", help="Път до .zhar файл")
    p.add_argument("-e","--eval", dest="eval_code", help="Изпълни едноредов код")
    p.add_argument("-E","--engine", choices=["vm","ast"], default=os.environ.get("ZHAR_ENGINE","vm"), help="Изпълнител: vm (байткод) или ast (бърз)")
    p.add_argument("-v","--version", action="store_true", help="Покажи версията")
    args=p.parse_args()
    if args.version: print(ver); return 0
    if args.eval_code is not None: return run_code(args.eval_code, engine=args.engine)
    if args.file:
        with open(args.file,"r",encoding="utf-8") as f: return run_code(f.read(), engine=args.engine)
    p.print_help(); return 0

if __name__=="__main__":
    raise SystemExit(main())
PY

echo "[9/9] Инсталация и smoke тестове (VM)…"
python3 -m pip install -e .
echo -n "Версия: "; zhar -v || true

set +e
echo "---- Smoke VM ----"
zhar -E vm -e 'дай 2+3*4'               # 14
zhar -E vm -e 'ако (2<3) тогава дай "ok" край'
zhar -E vm -e $'променлива x=1; докато (x<4) дай x; x=x+1 край'
zhar -E vm -e $'Функция Фиб(n)\n ако (n<=1) тогава върни n край\n върни Фиб(n-1)+Фиб(n-2)\nКрайФункция\nдай Фиб(6)'
echo "--------------"
set -e

git add -A
git commit -m "v0.1.9: байткод + VM (скеле) + минимално RC; --engine=vm по подразбиране; дизасемблер tools/dis.py" || true
git tag -a v0.1.9-dev0 -m "0.1.9-dev0: bytecode+VM skeleton"
git push -u origin HEAD || true
git push origin v0.1.9-dev0 || true

echo "Готово: v0.1.9-dev0 (engine=vm)."
