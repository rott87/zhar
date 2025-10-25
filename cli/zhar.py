import os
import sys
import math
import argparse
import inspect
from importlib.metadata import version, PackageNotFoundError
from collections.abc import Iterable

from core.runtime.interp import run_program

PKG_NAME = "zhar"
DEBUG = os.environ.get("ZHAR_DEBUG") == "1"

# ======================= FALLBACK LEXER =======================
class _TokF:
    __slots__ = ("type","value","line","col")
    def __init__(self, t, v=None, line=1, col=1):
        self.type, self.value, self.line, self.col = t, v, line, col
    def __repr__(self): return f"_TokF({self.type!r},{self.value!r},{self.line},{self.col})"

_KEYWORDS = {"дай","променлива","върни","ако","тогава","иначе","начало","край"}

def _fallback_lex(src: str):
    out = []
    i = 0; n = len(src)
    ln = 1; col = 1
    def adv(k=1):
        nonlocal i, ln, col
        for _ in range(k):
            if i < n and src[i] == "\n":
                ln += 1; col = 1
            else:
                col += 1
            i += 1
    def peek(k=0): 
        j = i+k
        return src[j] if j < n else ""
    def is_ident_start(ch): return ch == '_' or ch.isalpha()
    def is_ident_part(ch):  return ch == '_' or ch.isalpha() or ch.isdigit()

    while i < n:
        ch = peek()
        if ch.isspace(): adv(); continue
        # коментар до края на реда
        if ch == "#":
            while i < n and peek() != "\n": adv()
            continue
        # ';' → разделител на изречения
        if ch == ";":
            out.append(_TokF("SEMI",";",ln,col)); adv(); continue
        # числа: int, float, float с експонента; допуска '.' като начало (напр. .5)
        if ch.isdigit() or (ch == "." and peek(1).isdigit()):
            j = i; jj = col
            has_dot = False
            adv()
            while i < n and peek().isdigit(): adv()
            if i < n and peek() == ".":
                has_dot = True; adv()
                while i < n and peek().isdigit(): adv()
            if i < n and peek().lower() == "e":
                adv()
                if peek() in "+-": adv()
                if not peek().isdigit():
                    raise SyntaxError(f"Грешна експонента при число @ {ln}:{col}")
                while i < n and peek().isdigit(): adv()
            text = src[j:i]
            out.append(_TokF("NUMBER", text, ln, jj))
            continue
        # низове
        if ch in ('"', "'"):
            quote = ch; j = i; jj = col
            adv()
            buf = []
            while i < n and peek() != quote:
                if peek() == "\\" and i+1 < n:
                    buf.append(src[i+1]); adv(2); continue
                buf.append(peek()); adv()
            if i < n and peek() == quote: adv()
            out.append(_TokF("STRING", quote + "".join(buf) + quote, ln, jj))
            continue
        # идентификатори/ключови думи и функции
        if is_ident_start(ch):
            j = i; jj = col
            adv()
            while i < n and is_ident_part(peek()): adv()
            ident = src[j:i]
            if ident in _KEYWORDS:
                out.append(_TokF("KEYWORD", ident, ln, jj))
            else:
                out.append(_TokF("IDENT", ident, ln, jj))
            continue
        # скоби и пунктуация
        if ch in "() ,:.":
            out.append(_TokF("PUNCT", ch, ln, col)); adv(); continue
        # оператори: **, ^, + - * / % =
        if ch in "+-*/%=^":
            j = i; jj = col
            if ch == "*" and peek(1) == "*":
                out.append(_TokF("OP","**",ln,jj)); adv(2); continue
            out.append(_TokF("OP", ch, ln, jj)); adv(); continue
        # друго → непознат символ
        raise SyntaxError(f"Непознат символ: {ch!r} @ {ln}:{col}")
    out.append(_TokF("EOF","",ln,col))
    return out

# ======================= QUICK PARSER (RD) =======================
class _TokenStream:
    def __init__(self, toks): self.toks = toks; self.i = 0
    def cur(self): return self.toks[self.i]
    def eat(self, kind=None, val=None):
        t = self.cur()
        if kind and t.type != kind: raise SyntaxError(f"Очаквам {kind}, получих {t}")
        if val and t.value != val:  raise SyntaxError(f"Очаквам {val}, получих {t}")
        self.i += 1; return t
    def match(self, kind, *vals):
        t = self.cur()
        if t.type != kind: return False
        if vals and t.value not in vals: return False
        self.i += 1; return t
    def look(self, k=1): 
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]

# AST: ("NUM", x), ("STR", s), ("VAR_REF", name), ("UNARY", op, expr)
#      ("BIN_OP", op, a, b), ("CALL", name, [args...])
#      ("VAR", name, expr), ("PRINT", expr)
def _qp_primary(ts:_TokenStream):
    t = ts.cur()
    if t.type == "NUMBER":
        ts.eat("NUMBER")
        txt = t.value
        node = ("NUM", float(txt) if (("." in txt) or ("e" in txt.lower())) else int(txt))
        return node
    if t.type == "STRING":
        ts.eat("STRING")
        s = t.value
        if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
            s = s[1:-1]
        return ("STR", s)
    if t.type == "OP" and t.value in ("+","-"):
        op = ts.eat("OP").value
        expr = _qp_primary(ts)
        return ("UNARY", op, expr)
    if t.type == "PUNCT" and t.value == "(":
        ts.eat("PUNCT","(")
        expr = _qp_expr(ts)
        ts.eat("PUNCT",")")
        return expr
    if t.type in ("IDENT","KEYWORD"):  # позволяваме pi,e като 'ключови'
        name = ts.eat(t.type).value
        # функция?
        if ts.match("PUNCT","("):
            args=[]
            if not ts.match("PUNCT",")"):
                while True:
                    args.append(_qp_expr(ts))
                    if ts.match("PUNCT",")"):
                        break
                    ts.eat("PUNCT",",")
            return ("CALL", name, args)
        return ("VAR_REF", name)
    raise SyntaxError(f"Неочакван токен в израз: {t}")

def _qp_power(ts):
    # right-assoc: a ^ b ^ c == a ^ (b ^ c)
    node = _qp_primary(ts)
    while ts.cur().type == "OP" and ts.cur().value in ("^","**"):
        op = ts.eat("OP").value
        rhs = _qp_power(ts)  # рекурсия за right-assoc
        node = ("BIN_OP", op, node, rhs)
    return node

def _qp_factor(ts):
    return _qp_power(ts)

def _qp_term(ts):
    node = _qp_factor(ts)
    while ts.cur().type == "OP" and ts.cur().value in ("*","/","%"):
        op = ts.eat("OP").value
        rhs = _qp_factor(ts)
        node = ("BIN_OP", op, node, rhs)
    return node

def _qp_expr(ts):
    node = _qp_term(ts)
    while ts.cur().type == "OP" and ts.cur().value in ("+","-"):
        op = ts.eat("OP").value
        rhs = _qp_term(ts)
        node = ("BIN_OP", op, node, rhs)
    return node

def _qp_stmt(ts):
    t = ts.cur()
    # променлива x = expr
    if t.type == "KEYWORD" and t.value == "променлива":
        ts.eat("KEYWORD")
        name = ts.eat("IDENT").value
        ts.eat("OP","=")
        expr = _qp_expr(ts)
        return ("VAR", name, expr)
    # печат
    if t.type == "KEYWORD" and t.value == "дай":
        ts.eat("KEYWORD")
        expr = _qp_expr(ts)
        return ("PRINT", expr)
    # assignment без ключова дума
    if t.type == "IDENT" and ts.look().type == "OP" and ts.look().value == "=":
        name = ts.eat("IDENT").value
        ts.eat("OP","=")
        expr = _qp_expr(ts)
        return ("VAR", name, expr)
    # иначе — позволи чист израз → PRINT
    expr = _qp_expr(ts)
    return ("PRINT", expr)

def _quick_parse(code:str):
    toks = _fallback_lex(code)
    ts = _TokenStream(toks)
    program = []
    while ts.cur().type != "EOF":
        if ts.cur().type == "SEMI":
            ts.eat("SEMI"); continue
        program.append(_qp_stmt(ts))
        if ts.cur().type == "SEMI":
            ts.eat("SEMI")
    return program

# ======================= FALLBACK EXECUTOR =======================
def _eval_expr(node, env):
    if isinstance(node, tuple):
        tag = node[0]
        if tag == "NUM": return node[1]
        if tag == "STR": return node[1]
        if tag == "VAR_REF":
            name = node[1]
            if name in env: return env[name]
            # константи
            if name == "pi": return math.pi
            if name == "e":  return math.e
            raise NameError(f"Неизвестна променлива: {name}")
        if tag == "UNARY":
            op, expr = node[1], node[2]
            v = _eval_expr(expr, env)
            return (+v) if op == "+" else (-v)
        if tag == "CALL":
            name, args = node[1], node[2]
            argv = [_eval_expr(a, env) for a in args]
            funs = {
                "sin": math.sin, "cos": math.cos, "tan": math.tan,
                "sqrt": math.sqrt, "abs": abs,
                "log": math.log, "ln": math.log, "log10": math.log10,
                "exp": math.exp, "pow": pow,
                # български алиаси (ако ползваш латиница в кода — ок)
                "корен": math.sqrt,
            }
            f = funs.get(name)
            if not f:
                raise NameError(f"Неизвестна функция: {name}")
            return f(*argv)
        if tag == "BIN_OP":
            op, a, b = node[1], node[2], node[3]
            la = _eval_expr(a, env); rb = _eval_expr(b, env)
            if   op in ("^","**"): return la ** rb
            elif op == "+": return la + rb
            elif op == "-": return la - rb
            elif op == "*": return la * rb
            elif op == "/": return la / rb
            elif op == "%": return la % rb
            else:
                raise RuntimeError(f"Неподдържан оператор: {op}")
    return node

def _exec_stmt(node, env):
    if isinstance(node, tuple):
        tag = node[0]
        if tag == "PRINT":
            print(_eval_expr(node[1], env)); return
        if tag == "VAR":
            name, expr = node[1], node[2]
            env[name] = _eval_expr(expr, env); return
        # изолиран израз
        _ = _eval_expr(node, env); return
    raise RuntimeError(f"Неподдържано изречение: {type(node).__name__}")

def _run_program_quick(ast_root):
    env = {}
    for node in ast_root:
        _exec_stmt(node, env)
    return env.get("_return", None)

# ======================= NORMALIZER (само за лог) =======================
def _normalize_tokens(seq):
    # само за dbg принтове ако искаш да видиш „тъмни“ токени
    if not isinstance(seq, Iterable) or isinstance(seq, (str, bytes)):
        return []
    out = []
    for x in seq:
        try:
            t = getattr(x,"type",None) or getattr(x,"kind",None) or x.get("type")
            v = getattr(x,"value",None) or getattr(x,"val",None) or x.get("value")
            l = getattr(x,"line",0) or getattr(x,"lineno",0) or getattr(x,"row",0) or 0
            c = getattr(x,"col",0) or getattr(x,"column",0) or getattr(x,"pos",0) or 0
        except Exception:
            t=v=l=c=None
        out.append(_TokF(t,v,l,c))
    return out

# ======================= PARSER RESOLVER =======================
def _resolve_parse():
    from core.syntax import parser as zparser
    # Ще пробваме „истинския“ парсер първо. Ако хвърли грешка – минаваме на quick parser.
    tok_fn = None
    try:
        from core.syntax import lexer as zlexer
        tok_fn = getattr(zlexer,"tokenize",None) or getattr(zlexer,"lex",None)
    except Exception:
        tok_fn = None

    def _try_with_parser(src):
        # Ако имаме токенизатор – ще го пуснем за да се видят dbg токените (ако са „тъмни“)
        if DEBUG and tok_fn:
            raw = list(tok_fn(src))
            norm = _normalize_tokens(raw)
            print("NORMALIZED TOKENS:", file=sys.stderr)
            for t in norm[:30]: print(" ", t, file=sys.stderr)
        Parser = getattr(zparser,"Parser")
        if tok_fn:
            tokens = list(tok_fn(src))  # парсерът си знае вида
            obj = Parser(tokens=tokens)
        else:
            obj = Parser()
        for m in ("parse","parse_program","run","__call__"):
            meth = getattr(obj,m,None)
            if callable(meth):
                return meth() if m!="__call__" else meth(src)
        raise RuntimeError("Parser без parse/run.")

    return _try_with_parser

# ======================= CLI CORE =======================
def run_code(code: str) -> int:
    parse_fn = _resolve_parse()
    try:
        ast_root = parse_fn(code)
        if DEBUG:
            try: print("[debug] AST root type:", type(ast_root).__name__, file=sys.stderr)
            except Exception: pass
        # Ако AST е list от tuple-и — ползваме бързия изпълнител
        if isinstance(ast_root, list) and (not ast_root or isinstance(ast_root[0], tuple)):
            _run_program_quick(ast_root)
            return 0
        # иначе — стандартния интерпретатор
        run_program(ast_root)
        return 0
    except Exception as e:
        if DEBUG:
            print("[fallback-quick] Парсърът отказа → минавам на quick parser:", e, file=sys.stderr)
        program = _quick_parse(code)
        _run_program_quick(program)
        return 0

def main() -> int:
    try: ver = version(PKG_NAME)
    except PackageNotFoundError: ver = "0.0.0"

    p = argparse.ArgumentParser(prog="zhar", description="ЖАР — CLI (парсер → AST → интерпретатор)")
    p.add_argument("file", nargs="?", help="Път до .zhar файл")
    p.add_argument("-e","--eval", dest="eval_code", help="Изпълни едноредов код")
    p.add_argument("-v","--version", action="store_true", help="Покажи версията")
    args = p.parse_args()

    if args.version: print(ver); return 0
    if args.eval_code is not None: return run_code(args.eval_code)
    if args.file:
        with open(args.file,"r",encoding="utf-8") as f: return run_code(f.read())
    p.print_help(); return 0

if __name__ == "__main__":
    raise SystemExit(main())
