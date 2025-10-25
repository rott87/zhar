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
