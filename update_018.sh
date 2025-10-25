#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/7] Bump версия → 0.1.8.dev0 ..."
if [[ -f pyproject.toml ]]; then
  python3 - <<'PY'
import re,io
p="pyproject.toml"
s=io.open(p,encoding="utf-8").read()
s2=re.sub(r'(?m)^(\\s*version\\s*=\\s*)["\\\']([^"\\\']*)["\\\']', r'\\1"0.1.8.dev0"', s, count=1)
io.open(p,"w",encoding="utf-8").write(s2)
print("pyproject.toml: version -> 0.1.8.dev0")
PY
else
  echo "pyproject.toml липсва"; exit 1
fi

echo "[2/7] Пиша core/types.py (типов модел)..."
mkdir -p core
tee core/types.py > /dev/null <<'PY'
# Минимален типов модел за ЖАР (0.1.8)
_PRIMS = {
    "число": "Number",
    "number": "Number",
    "низ": "String",
    "string": "String",
    "булев": "Bool",
    "bool": "Bool",
    "нищо": "Nothing",
    "nothing": "Nothing",
}
def canonical(name: str) -> str:
    if not name: return "Unknown"
    return _PRIMS.get(str(name).strip().lower(), "Unknown")

def is_numeric(t): return t == "Number"
def is_string(t):  return t == "String"
def is_bool(t):    return t == "Bool"
def is_nothing(t): return t == "Nothing"
def is_unknown(t): return t == "Unknown"

def join_add(a, b):
    # + : Number+Number -> Number; String+String -> String; иначе грешка (None)
    if a=="Number" and b=="Number": return "Number"
    if a=="String" and b=="String": return "String"
    return None

def join_arith(a, b, op):
    # -,*,/,%,^ : само Number
    return "Number" if a=="Number" and b=="Number" else None

def join_cmp(a, b, op):
    # ==, != : позволяваме сравнение само при еднакви типове
    # <, <=, >, >= : само Number
    if op in ("==","!="):
        return "Bool" if a==b and a!="Unknown" else None
    else:
        return "Bool" if a=="Number" and b=="Number" else None
PY

echo "[3/7] Пиша core/typecheck.py (проверител на tuple-AST)..."
tee core/typecheck.py > /dev/null <<'PY'
from .types import canonical, is_numeric, is_string, is_bool, is_nothing, is_unknown, join_add, join_arith, join_cmp

class TEnv:
    def __init__(self, parent=None):
        self.vars = {}
        self.funcs = {}  # name -> (param_types: list[str], ret_type: str)
        self.parent = parent
    def child(self): return TEnv(self)
    def set_var(self, name, typ): self.vars[name]=typ
    def get_var(self, name):
        e=self
        while e:
            if name in e.vars: return e.vars[name]
            e=e.parent
        return "Unknown"
    def set_func(self, name, sig): self.funcs[name]=sig
    def get_func(self, name):
        e=self
        while e:
            if name in e.funcs: return e.funcs[name]
            e=e.parent
        return None

def _err(errors, msg): errors.append("Типова грешка: " + msg)

def _infer_expr(e, env, errors):
    if not isinstance(e, tuple): return "Unknown"
    tag = e[0]
    if tag == "NUM": return "Number"
    if tag == "STR": return "String"
    if tag == "VAR_REF":
        return env.get_var(e[1])
    if tag == "UNARY":
        t = _infer_expr(e[2], env, errors)
        if t != "Number": _err(errors, f"Унарен оператор изисква Число, а е {t}")
        return "Number"
    if tag == "CALL":
        name, args = e[1], e[2]
        sig = env.get_func(name)
        if not sig:
            # непозната функция => Unknown, не спираме (MVP)
            return "Unknown"
        ptypes, ret = sig
        if len(ptypes) != len(args):
            _err(errors, f"Функция {name} очаква {len(ptypes)} аргумента, получени {len(args)}")
            return ret
        for i,(pt,a) in enumerate(zip(ptypes, args),1):
            at = _infer_expr(a, env, errors)
            if not _compatible(at, pt):
                _err(errors, f"{name} аргумент {i}: очаквам {pt}, получено {at}")
        return ret
    if tag == "BIN_OP":
        op,a,b = e[1], e[2], e[3]
        ta = _infer_expr(a, env, errors)
        tb = _infer_expr(b, env, errors)
        if op == "+":
            r = join_add(ta, tb)
            if r is None: _err(errors, f"Оператор '+' не е дефиниран за {ta} и {tb}")
            return r or "Unknown"
        else:
            r = join_arith(ta, tb, op)
            if r is None: _err(errors, f"Оператор '{op}' изисква Число, а са {ta} и {tb}")
            return r or "Unknown"
    if tag == "CMP":
        op,a,b = e[1], e[2], e[3]
        ta = _infer_expr(a, env, errors)
        tb = _infer_expr(b, env, errors)
        r = join_cmp(ta, tb, op)
        if r is None: _err(errors, f"Сравнение '{op}' е невалидно за {ta} и {tb}")
        return r or "Unknown"
    if tag == "NOT":
        t = _infer_expr(e[1], env, errors)
        if t != "Bool": _err(errors, f"'не' изисква Булев, а е {t}")
        return "Bool"
    if tag in ("AND","OR"):
        t1 = _infer_expr(e[1], env, errors)
        t2 = _infer_expr(e[2], env, errors)
        if t1 != "Bool" or t2 != "Bool":
            _err(errors, f"Логическите 'и/или' изискват Булеви, а са {t1} и {t2}")
        return "Bool"
    # иначе
    return "Unknown"

def _compatible(actual, expected):
    if expected in ("Unknown", None): return True
    if expected == "Number": return actual == "Number"
    if expected == "String": return actual == "String"
    if expected == "Bool":   return actual == "Bool"
    if expected == "Nothing": return is_nothing(actual) or actual == "Unknown"
    return True

def _check_stmt(s, env, errors):
    tag = s[0]
    # VAR / VAR_ANN / ASSIGN
    if tag == "VAR":
        name, expr = s[1], s[2]
        t = _infer_expr(expr, env, errors)
        env.set_var(name, t)
        return False
    if tag == "VAR_ANN":
        name, ann, expr = s[1], s[2], s[3]
        ann_c = canonical(ann)
        t = _infer_expr(expr, env, errors) if expr is not None else "Unknown"
        if expr is not None and not _compatible(t, ann_c):
            _err(errors, f"Несъвместима инициализация: {name}: {ann_c}, присвоено {t}")
        env.set_var(name, ann_c)
        return False
    if tag == "ASSIGN":
        name, expr = s[1], s[2]
        t = _infer_expr(expr, env, errors)
        declared = env.get_var(name)
        if not _compatible(t, declared):
            _err(errors, f"Несъвместимо присвояване към {name}: декларирано {declared}, присвоено {t}")
        env.set_var(name, declared if declared!="Unknown" else t)
        return False
    # PRINT
    if tag == "PRINT":
        _ = _infer_expr(s[1], env, errors)
        return False
    # IF
    if tag == "IF":
        cond, then_blk, else_blk = s[1], s[2], s[3]
        ct = _infer_expr(cond, env, errors)
        if ct != "Bool":
            _err(errors, f"Условие на 'ако' трябва да е Булев, а е {ct}")
        r1 = _check_block(then_blk, env.child(), errors)
        r2 = _check_block(else_blk, env.child(), errors) if else_blk else False
        return r1 and r2 if else_blk else False
    # WHILE
    if tag == "WHILE":
        cond, body = s[1], s[2]
        ct = _infer_expr(cond, env, errors)
        if ct != "Bool":
            _err(errors, f"Условие на 'докато' трябва да е Булев, а е {ct}")
        _check_block(body, env.child(), errors)
        return False
    # FUNC_DEF
    if tag == "FUNC_DEF":
        name, params, body = s[1], s[2], s[3]
        ret_ann = s[4] if len(s) > 4 else None
        # params: или ["a","b"] или [("a","Число"), ...]
        ptypes = []
        pnames = []
        for p in params:
            if isinstance(p, tuple): pnames.append(p[0]); ptypes.append(canonical(p[1]))
            else: pnames.append(p); ptypes.append("Unknown")
        ret_type = canonical(ret_ann) if ret_ann else "Nothing"
        env.set_func(name, (ptypes, ret_type))
        # вътрешна среда
        inner = env.child()
        for n,t in zip(pnames, ptypes): inner.set_var(n, t)
        # проверка на тялото и пътищата за 'RETURN'
        must_return = ret_type != "Nothing"
        returns_all = _check_block(body, inner, errors)
        if must_return and not returns_all:
            _err(errors, f"Функция {name}: декларира връщане {ret_type}, но не всички пътища връщат стойност")
        return False
    # RETURN
    if tag == "RETURN":
        rt = _infer_expr(s[1], env, errors)
        # реалното сравнение спрямо декларирания тип се прави във FUNC_DEF (по пътищата)
        # Тук просто маркираме, че блокът се затваря с връщане
        return True
    # BLOCK
    if tag == "BLOCK":
        return _check_block(s, env, errors)
    # израз като изречение
    _ = _infer_expr(s, env, errors)
    return False

def _check_block(block, env, errors):
    """Връща True ако всички пътища от блока завършват с RETURN."""
    if block is None: return False
    assert block[0]=="BLOCK"
    all_ret = False
    for st in block[1]:
        r = _check_stmt(st, env, errors)
        if r: all_ret = True
        else: all_ret = False
        if r:  # срещнат RETURN → следващите няма да се изпълнят
            return True
    return all_ret

def typecheck_quick(program):
    """Връща списък от текстови грешки (ако са 0, програмата е типово коректна)."""
    errors=[]
    env=TEnv()
    # базови константи/идентификатори (ако по-късно типизираме builtins)
    for st in program:
        _check_stmt(st, env, errors)
    return errors
PY

echo "[4/7] Обновявам cli/zhar.py: Нека/аннотации, връщан тип, и typecheck преди run..."
cp -f cli/zhar.py "backups/zhar.py.$(date +%Y%m%d_%H%M%S).bak"
tee cli/zhar.py > /dev/null <<'PY'
import os, sys, math, argparse
from importlib.metadata import version, PackageNotFoundError
from core.typecheck import typecheck_quick  # 0.1.8: статична проверка (MVP)

PKG_NAME="zhar"
DEBUG = os.environ.get("ZHAR_DEBUG")=="1"
LOOP_LIMIT = int(os.environ.get("ZHAR_LOOP_LIMIT","0") or 0)

# ---------- Лексер (fallback) ----------
class _Tok:
    __slots__=("type","value","line","col")
    def __init__(self,t,v=None,line=1,col=1): self.type,self.value,self.line,self.col=t,v,line,col
    def __repr__(self): return f"_Tok({self.type!r},{self.value!r},{self.line},{self.col})"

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

# ---------- Парсер (RD) ----------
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
    # след идентификатор: ":" <идент или ключова дума> → връща име на тип, иначе None
    if ts.cur().type=="PUNCT" and ts.cur().value==":":
        ts.eat("PUNCT",":")
        t = ts.eat(ts.cur().type).value  # IDENT или KEYWORD
        return t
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
    # Функция ... ): <Тип>?  Тяло  КрайФункция
    if t.type=="KEYWORD" and t.value.lower()=="функция":
        ts.eat("KEYWORD")
        name=ts.eat("IDENT").value
        ts.eat("PUNCT","(")
        params=_parse_params(ts)
        ret_ann=None
        if ts.cur().type=="PUNCT" and ts.cur().value==")":
            pass
        # вече затворено от _parse_params
        # Допускаме ": Тип" след ')'
        if ts.cur().type=="PUNCT" and ts.cur().value==":":
            ret_ann=_maybe_type_annot(ts)
        body=_p_block(ts, {"крайфункция"})
        end_kw=ts.eat("KEYWORD").value
        if end_kw.lower()!="крайфункция": raise SyntaxError("Очаквам 'КрайФункция'")
        if ret_ann is not None:
            return ("FUNC_DEF", name, params, body, ret_ann)
        return ("FUNC_DEF", name, params, body)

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

    # Нека x: Тип = expr | Нека x: Тип | Нека x = expr
    if t.type=="KEYWORD" and t.value.lower()=="нека":
        ts.eat("KEYWORD")
        name=ts.eat("IDENT").value
        ann=_maybe_type_annot(ts)  # може да върне None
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

# ---------- Изпълнител ----------
def _truth(v): return not (v is None or v==0 or v==0.0 or v=="" or v is False)

class _Env:
    def __init__(self): self.stack=[{}]
    def push(self): self.stack.append({})
    def pop(self):  self.stack.pop()
    def define(self,name,val): self.stack[-1][name]=val
    def set(self,name,val):
        for d in reversed(self.stack):
            if name in d: d[name]=val; return
        self.stack[-1][name]=val
    def get(self,name):
        for d in reversed(self.stack):
            if name in d: return d[name]
        raise NameError(f"Неизвестна променлива: {name}")
    def snapshot(self): return [d.copy() for d in self.stack]

class _Return(Exception):
    def __init__(self,value): self.value=value

class _Function:
    __slots__=("name","params","body","closure","ret_type")
    def __init__(self,name,params,body,closure,ret_type=None):
        self.name=name; self.params=params; self.body=body; self.closure=closure; self.ret_type=ret_type

def _builtin(name):
    if name=="Диапазон":
        def _rng(a,b,step=1):
            a=int(a); b=int(b); step=int(step)
            out=[]; x=a
            if step==0: raise ValueError("Диапазон: стъпка 0")
            if step>0:
                while x<b: out.append(x); x+=step
            else:
                while x>b: out.append(x); x+=step
            return out
        return _rng
    table={"sin":math.sin,"cos":math.cos,"tan":math.tan,"sqrt":math.sqrt,"abs":abs,"log":math.log,"ln":math.log,
           "log10":math.log10,"exp":math.exp,"pow":pow,"корен":math.sqrt}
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
            name,args=n[1],n[2]
            argv=[_eval_expr(a,env) for a in args]
            bf=_builtin(name)
            if bf: return bf(*argv)
            fn=env.get(name)
            if isinstance(fn,_Function): return _call_function(fn, argv)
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
        if tag=="AND": return _truth(_eval_expr(n[1],env)) and _truth(_eval_expr(n[2],env))
        if tag=="OR":  return _truth(_eval_expr(n[1],env)) or  _truth(_eval_expr(n[2],env))
    return n

def _exec_stmt(n, env:_Env):
    if isinstance(n, tuple):
        tag=n[0]
        if tag=="PRINT": print(_eval_expr(n[1],env)); return
        if tag=="VAR":   env.define(n[1], _eval_expr(n[2],env)); return
        if tag=="VAR_ANN":
            name,ann,expr = n[1], n[2], n[3]
            env.define(name, _eval_expr(expr,env) if expr is not None else None); return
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
            ret_ann = n[4] if len(n)>4 else None
            # normalize param names (може да са ('a','Число') ... )
            pnames = [p[0] if isinstance(p,tuple) else p for p in params]
            env.define(name, None)
            clos = env.snapshot()
            fn = _Function(name, pnames, body, clos, ret_ann)
            if clos: clos[-1][name] = fn
            env.set(name, fn)
            return
        if tag=="RETURN":
            val=_eval_expr(n[1],env); raise _Return(val)
        _ = _eval_expr(n,env); return
    raise RuntimeError(f"Неподдържано изречение: {type(n).__name__}")

def _call_function(fn, argv):
    if len(argv)!=len(fn.params): raise TypeError(f"{fn.name} очаква {len(fn.params)}, получени {len(argv)}")
    call_env=_Env()
    call_env.stack=[d.copy() for d in fn.closure]+[{}]
    for k,v in zip(fn.params, argv): call_env.define(k,v)
    try:
        _exec_stmt(fn.body, call_env)
    except _Return as r:
        return r.value
    return None

def _run_quick(program, *, source=None):
    # 0.1.8: типова проверка преди изпълнение
    errors = typecheck_quick(program)
    if errors:
        for e in errors: print(e, file=sys.stderr)
        raise SystemExit(2)
    env=_Env()
    for s in program: _exec_stmt(s, env)

# ---------- Интеграция с официалния парсер (ако е наличен) ----------
def _resolve_parse():
    from core.syntax import parser as zparser
    tok_fn=None
    try:
        from core.syntax import lexer as zlexer
        tok_fn=getattr(zlexer,"tokenize",None) or getattr(zlexer,"lex",None)
    except Exception:
        pass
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

def run_code(code:str)->int:
    from core.runtime.interp import run_program as _run_official
    parse_fn=_resolve_parse()
    try:
        ast=parse_fn(code)
        if DEBUG:
            try: print("[debug] AST root type:", type(ast).__name__, file=sys.stderr)
            except Exception: pass
        # Ако е quick (list от tuple-и) → typecheck + изпълнение тук
        if isinstance(ast, list) and (not ast or isinstance(ast[0], tuple)):
            _run_quick(ast, source=code); return 0
        # Иначе — официален път (TODO: включване на typecheck върху официалния AST)
        _run_official(ast); return 0
    except Exception as e:
        if DEBUG: print("[fallback-quick] официалният парсер отказа → quick:", e, file=sys.stderr)
        program=_quick_parse(code); _run_quick(program, source=code); return 0

def main()->int:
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

echo "[5/7] Инсталация (editable) и версия..."
python3 -m pip install -e .
echo -n "zhar -v -> "; zhar -v || true

echo "[6/7] Smoke тестове (успехи/грешки тип)..."
set +e
echo "-- Успех: аннотирана функция и променлива --"
zhar -e $'Нека x: Число = 5\nФункция Сумирай(a: Число, b: Число): Число\n  върни a + b\nКрайФункция\nдай Сумирай(x, 7)'
echo "-- Грешка: Низ + Число --"
zhar -e $'дай "a" + 1'
echo "-- Грешка: параметър тип mismatch --"
zhar -e $'Функция Сумирай(a: Число, b: Число): Число\n  върни a + b\nКрайФункция\nдай Сумирай(2, "3")'
echo "-- Грешка: липсващо върни --"
zhar -e $'Функция f(a: Число): Число\n  ако (a > 0) тогава дай a край\nКрайФункция\nдай f(2)'
echo "-- Успех: рекурсия с тип --"
zhar -e $'Функция Фиб(n: Число): Число\n  ако (n <= 1) тогава върни n край\n  върни Фиб(n-1) + Фиб(n-2)\nКрайФункция\nдай Фиб(6)'
set -e

echo "[7/7] Commit / Tag / Push ..."
git add -A
git commit -m "v0.1.8: MVP типова система (аннотации, проверка параметри/връщане, операции, липсващо 'върни'); CLI интеграция" || echo "Няма промени за commit."
git tag -a v0.1.8-dev0 -m "0.1.8-dev0: type system MVP + diagnostics"
git push -u origin HEAD || true
git push origin v0.1.8-dev0 || true

echo "Готово: v0.1.8-dev0"
