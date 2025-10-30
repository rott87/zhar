#!/usr/bin/env bash
set -Eeuo pipefail

msg(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

ROOT="${1:-$PWD}"
[[ -f "$ROOT/cli/zhar.py" ]] || err "Не намерих cli/zhar.py; подай корена: ./update_parser_v1.sh /home/Ghost/Z/zhar"

mkdir -p "$ROOT/core/syntax" "$ROOT/examples" "$ROOT/tests/parser"
ts(){ date +%Y%m%d_%H%M%S; }

# -------- core/syntax/ast.py --------
AST="$ROOT/core/syntax/ast.py"
[[ -f "$AST" ]] && cp -f "$AST" "$AST.bak.$(ts)"
cat > "$AST" <<'PY'
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, List, Dict, Optional

@dataclass
class Node: line:int; col:int

@dataclass
class Program(Node):
    body: List["Stmt"]

class Stmt(Node): pass

@dataclass
class ExprStmt(Stmt):
    expr: "Expr"

@dataclass
class Assign(Stmt):
    name: str
    value: "Expr"

class Expr(Node): pass

@dataclass
class Name(Expr):
    id: str

@dataclass
class Number(Expr):
    value: float

@dataclass
class String(Expr):
    value: str

@dataclass
class ListExpr(Expr):
    elements: List[Expr]

@dataclass
class DictExpr(Expr):
    entries: List[tuple["Expr","Expr"]]

@dataclass
class Call(Expr):
    func: str
    args: List[Expr]
PY
msg "core/syntax/ast.py"

# -------- core/syntax/lexer.py --------
LEX="$ROOT/core/syntax/lexer.py"
[[ -f "$LEX" ]] && cp -f "$LEX" "$LEX.bak.$(ts)"
cat > "$LEX" <<'PY'
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

@dataclass
class Tok:
    kind: str
    value: str
    line: int
    col: int

class LexError(SyntaxError): pass

WHITESPACE = " \t\r"
DIGITS = "0123456789"
IDENT_START_EXTRA = "_"
IDENT_CONT_EXTRA = "_0123456789"
# Python re \w покрива Unicode букви, но тук ще работим ръчно през .isalpha()
# позволяваме кирилица/латиница: str.isalpha() == True

def tokenize(src: str):
    i = 0; line = 1; col = 1
    n = len(src)
    def peek(k=0): 
        j=i+k
        return src[j] if j<n else ""
    def adv():
        nonlocal i, col
        ch = src[i]; i+=1; col+=1
        return ch
    def newline():
        nonlocal line, col
        line += 1; col = 1
    while i < n:
        ch = peek()
        if ch == "\n":
            adv(); newline(); continue
        if ch in WHITESPACE:
            adv(); continue
        # коментари: #... или //...
        if ch == "#":
            while i<n and peek() != "\n": adv()
            continue
        if ch == "/" and (i+1<n) and src[i+1] == "/":
            while i<n and peek() != "\n": adv()
            continue
        # разделители
        if ch in "()[]{}:,;":
            adv()
            yield Tok(ch, ch, line, col-1); continue
        # оператори
        if ch in "+-*/%<>=!":
            start_col = col
            op = adv()
            if peek() == "=" and op in "<>!=":
                op += adv()
            elif peek() == "=" and op in "+-*/%=":
                # позволяваме +=, -= и т.н. (зарезервирано)
                op += adv()
            yield Tok("OP", op, line, start_col); continue
        # низове
        if ch in "\"'":
            quote = adv()
            start_col = col-1
            buf = []
            while True:
                if i>=n: raise LexError(f"Незатворен низ @ {line}:{start_col}")
                c = adv()
                if c == quote:
                    break
                if c == "\\":
                    if i>=n: raise LexError(f"Незаконен escape @ {line}:{col}")
                    e = adv()
                    buf.append({"n":"\n","t":"\t","r":"\r","\"":"\"","'":"'","\\":"\\"}.get(e, e))
                else:
                    buf.append(c)
            yield Tok("STRING", "".join(buf), line, start_col); continue
        # числа
        if ch.isdigit():
            start_col = col
            num = []
            dot_seen = False
            while i<n and (peek().isdigit() or (peek()=="." and not dot_seen)):
                if peek()==".":
                    dot_seen=True
                num.append(adv())
            yield Tok("NUMBER", "".join(num), line, start_col); continue
        # идентификатор (Unicode букви/подчертаване; не започва с цифра)
        if ch.isalpha() or ch in IDENT_START_EXTRA:
            start_col = col
            ident = [adv()]
            while i<n and (peek().isalpha() or peek() in IDENT_CONT_EXTRA):
                ident.append(adv())
            yield Tok("IDENT", "".join(ident), line, start_col); continue
        raise LexError(f"Непознат символ: {ch!r} @ {line}:{col}")
    yield Tok("EOF","", line, col)
PY
msg "core/syntax/lexer.py"

# -------- core/syntax/parser.py --------
PAR="$ROOT/core/syntax/parser.py"
[[ -f "$PAR" ]] && cp -f "$PAR" "$PAR.bak.$(ts)"
cat > "$PAR" <<'PY'
from __future__ import annotations
from typing import List
from .lexer import tokenize, Tok, LexError
from .ast import *

class ParseError(SyntaxError): pass

class Parser:
    def __init__(self, src:str):
        self.toks = list(tokenize(src))
        self.i = 0

    def cur(self) -> Tok: return self.toks[self.i]
    def peek(self, k=1) -> Tok:
        j = self.i+k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]
    def accept(self, kind:str, val:str|None=None) -> bool:
        t = self.cur()
        if t.kind==kind and (val is None or t.value==val):
            self.i+=1
            return True
        return False
    def expect(self, kind:str, val:str|None=None) -> Tok:
        t = self.cur()
        if t.kind==kind and (val is None or t.value==val):
            self.i+=1; return t
        exp = val if val is not None else kind
        raise ParseError(f"Очаквах {exp}, получих {t.kind}('{t.value}') @ {t.line}:{t.col}")

    def parse(self) -> Program:
        body: List[Stmt] = []
        while self.cur().kind!="EOF":
            body.append(self.statement())
            # опционална точка и запетая или нов ред (вече е погълнат)
            if self.accept(";", None): pass
        if self.cur().kind!="EOF":
            t=self.cur(); raise ParseError(f"Лишен текст @ {t.line}:{t.col}")
        # line/col = 1:1 за Program
        return Program(1,1, body)

    def statement(self) -> Stmt:
        # присвояване: Име = expr
        if self.cur().kind=="IDENT" and self.peek().kind=="OP" and self.peek().value=="=":
            name = self.expect("IDENT").value
            eq = self.expect("OP","=")
            expr = self.expr_bp(0)
            return Assign(eq.line, eq.col, name, expr)
        # иначе – израз
        e = self.expr_bp(0)
        return ExprStmt(e.line, e.col, e)

    # Pratt parser
    def lbp(self, tok:Tok) -> int:
        if tok.kind=="OP":
            return { "==":10,"!=":10,"<":10,">":10,"<=":10,">=":10,
                     "+":20,"-":20,"*":30,"/":30,"%":30 }.get(tok.value, 0)
        if tok.kind=="(":
            return 40  # повикване
        return 0

    def expr_bp(self, min_bp:int) -> Expr:
        t = self.cur()
        # prefix / primary
        if t.kind=="NUMBER":
            self.i+=1
            node = Number(t.line, t.col, float(t.value))
        elif t.kind=="STRING":
            self.i+=1
            node = String(t.line, t.col, t.value)
        elif t.kind=="IDENT":
            self.i+=1
            # позволяваме директни повиквания на функции с Unicode име
            node = Name(t.line, t.col, t.value)
        elif t.kind=="(":
            self.i+=1
            node = self.expr_bp(0)
            self.expect(")", None)
        elif t.kind=="[":
            node = self.list_lit()
        elif t.kind=="{":
            node = self.dict_lit()
        else:
            raise ParseError(f"Неочакван токен {t.kind}('{t.value}') @ {t.line}:{t.col}")
        # инфикс/сufix loop
        while True:
            t = self.cur()
            # повикване: Име( args )
            if t.kind=="(" and isinstance(node, Name):
                lpar = self.expect("(", None)
                args: List[Expr] = []
                if self.cur().kind != ")":
                    while True:
                        args.append(self.expr_bp(0))
                        if not self.accept(",", None): break
                self.expect(")", None)
                node = Call(lpar.line, lpar.col, node.id, args)
                continue
            if t.kind!="OP": break
            lbp = self.lbp(t)
            if lbp < min_bp: break
            op = t.value; self.i+=1
            rhs = self.expr_bp(lbp+1)
            # за 1.0-1α не строим бинарни възли; ще изпълним „на място“
            # чрез Call към специални имена, за да поддържаме простота в executor-а
            node = Call(t.line, t.col, f"__binop__{op}", [node, rhs])
        return node

    def list_lit(self) -> ListExpr:
        lbr = self.expect("[", None)
        els: List[Expr] = []
        if self.cur().kind != "]":
            while True:
                els.append(self.expr_bp(0))
                if not self.accept(",", None): break
        self.expect("]", None)
        return ListExpr(lbr.line, lbr.col, els)

    def dict_lit(self) -> DictExpr:
        lcb = self.expect("{", None)
        entries: List[tuple[Expr,Expr]] = []
        if self.cur().kind != "}":
            while True:
                key = self.expr_bp(0)
                self.expect(":", None)
                val = self.expr_bp(0)
                entries.append((key, val))
                if not self.accept(",", None): break
        self.expect("}", None)
        return DictExpr(lcb.line, lcb.col, entries)

def parse(src:str) -> Program:
    try:
        return Parser(src).parse()
    except (LexError, ParseError) as e:
        raise
PY
msg "core/syntax/parser.py"

# -------- patch cli/zhar.py (добавяме нов режим) --------
CLI="$ROOT/cli/zhar.py"
[[ -f "$CLI" ]] || err "Липсва $CLI"
cp -f "$CLI" "$CLI.bak.$(ts)"
python3 - "$CLI" <<'PY'
import io,sys,re
p=sys.argv[1]
s=open(p,'r',encoding='utf-8').read()

# 1) добаваме импорти към новия парсер и мостовете (ако ги няма)
if "core.syntax.parser import parse" not in s:
    s = re.sub(r'(\nfrom .+ import .+\n|^)', r'\1from core.syntax.parser import parse\nfrom core.syntax.ast import *\n', s, count=1)
if "from core.bridges.ruby_bridge" not in s:
    s = "from core.bridges.ruby_bridge import get_ruby_bridge\n" + s
if "from core.bridges.python_bridge" not in s:
    s = "from core.bridges.python_bridge import get_python_bridge\n" + s
if "from core.bridges.php_bridge" not in s:
    s = "from core.bridges.php_bridge import get_php_bridge\n" + s

# 2) добавяме аргументи --parser/--engine ако липсват
if "--parser" not in s:
    s = s.replace("def main():", "def main():\n    # V1 parser defaults\n    # (добавено в 1.0-1α)\n")
    s = s.replace(".add_subparsers(", ".add_subparsers(")
    s = s.replace("parser_run = sub.add_parser('run'", "parser_run = sub.add_parser('run'")
    s = s.replace("parser_run.add_argument('", "parser_run.add_argument('--parser', choices=['new','old'], default='new', help='нов Pratt парсер (new) или стар (old)')\n    parser_run.add_argument('--engine', choices=['ast','vm'], default='ast', help='изпълнител: нов AST или стар VM')\n    parser_run.add_argument('")
# 3) добавяме изпълнение на AST режима – функция eval_ast
if "def _eval_ast(" not in s:
    s += """

# ====== AST изпълнител (1.0-1α) ======
def _eval_ast(prog: Program):
    env = {}
    # базови оператори като повиквания
    binops = {
        "+": lambda a,b: a+b,
        "-": lambda a,b: a-b,
        "*": lambda a,b: a*b,
        "/": lambda a,b: a/b,
        "%": lambda a,b: a%b,
        "==": lambda a,b: a==b,
        "!=": lambda a,b: a!=b,
        "<": lambda a,b: a<b,
        ">": lambda a,b: a>b,
        "<=": lambda a,b: a<=b,
        ">=": lambda a,b: a>=b,
    }
    def eval_expr(e):
        from core.bridges.ruby_bridge import get_ruby_bridge
        from core.bridges.python_bridge import get_python_bridge
        from core.bridges.php_bridge import get_php_bridge
        if isinstance(e, Number): return e.value
        if isinstance(e, String): return e.value
        if isinstance(e, Name):
            if e.id in env: return env[e.id]
            # позволяваме директни builtins
            return e.id
        if isinstance(e, ListExpr):
            return [eval_expr(x) for x in e.elements]
        if isinstance(e, DictExpr):
            return { eval_expr(k): eval_expr(v) for (k,v) in e.entries }
        if isinstance(e, Call):
            # бинарни
            if e.func.startswith("__binop__"):
                op = e.func[len("__binop__"):]
                return binops[op](eval_expr(e.args[0]), eval_expr(e.args[1]))
            fname = e.func
            args  = [eval_expr(a) for a in e.args]
            # builtins: Печат и мостове
            if fname == "Печат":
                for a in args: print(a)
                return None
            if fname == "RubyВикай":
                return get_ruby_bridge().call(str(args[0]), list(args[1] if len(args)>1 else []))
            if fname == "RubyЗареди":
                return get_ruby_bridge().call("require", [str(args[0])])
            if fname == "PythonВикай":
                return get_python_bridge().call(str(args[0]), list(args[1] if len(args)>1 else []))
            if fname == "PythonЗареди":
                return get_python_bridge().import_module(str(args[0]))
            if fname == "PHPВикай":
                return get_php_bridge().call(str(args[0]), list(args[1] if len(args)>1 else []))
            if fname == "PHPЗареди":
                return get_php_bridge().require(str(args[0]))
            if fname == "PHPСъздай":
                return get_php_bridge().create(str(args[0]), list(args[1] if len(args)>1 else []))
            raise RuntimeError(f"Непозната функция: {fname}")
        raise RuntimeError("Неочакван израз")
    for st in prog.body:
        if isinstance(st, Assign):
            env[st.name] = eval_expr(st.value)
        elif isinstance(st, ExprStmt):
            eval_expr(st.expr)
        else:
            raise RuntimeError("Неочакван statement")
    return None
"""
# 4) пренасочваме run_source да използва новия парсер при --parser=new
s = re.sub(r"def run_source\((.*?)\):", r"def run_source(\1):", s)
if "_quick_parse" in s and "parser" not in s.split("def run_source",1)[1][:500]:
    s = s.replace("def run_source", "def run_source")
# Инжектираме логика при старта на run
if "def _cmd_run" in s and "engine=args.engine" in s:
    # ще променим вътрешността на _cmd_run минимално: ако parser=new -> parse + AST executor
    s = re.sub(
        r"def _cmd_run\((.*?)\):\n(.*?)\n\s*with open\(args.file, 'r', encoding='utf-8'\) as f:",
        r"""def _cmd_run(\1):
    if args.parser == 'new' and args.engine == 'ast':
        with open(args.file, 'r', encoding='utf-8') as f:
            src = f.read()
        prog = parse(src)
        return _eval_ast(prog)
    # иначе – старото поведение
    with open(args.file, 'r', encoding='utf-8') as f:""",
        s, flags=re.S)
open(p,'w',encoding='utf-8').write(s)
PY
msg "cli/zhar.py е пачнат (parser=new, engine=ast)."

# -------- примери за приемане --------
cat > "$ROOT/examples/parser_v1_demo.zhar" <<'Z'
# Демонстрация на вложени структури + мостове
Печат("== Parser V1 demo ==")
a = [1, 2, [3, 4], {"k": "v", "n": 7}]
Печат(a)
Печат( "sum=", 1 + 2 + 3 )
x = {"user": {"name": "Жар", "tags": ["bg","ai","lang"]}, "n": 5}
Печат(x)

# Ruby/Python/PHP през новия парсер
Печат( RubyВикай("Math::sqrt", [9]) )
Печат( RubyВикай("String#upcase", ["zhar"]) )
Печат( PythonВикай("math.sqrt", [16]) )
Печат( PHPВикай("strtoupper", ["alpha"]) )
Z
msg "examples/parser_v1_demo.zhar"

# -------- минимални тестови файлове --------
for k in {01..10}; do
  cat > "$ROOT/tests/parser/test_$k.zhar" <<Z
# sample $k
lst = [1, 2, [3, 4], {"a": 1}]
Печат(lst)
Z
done
msg "tests/parser/* (10 примера)"

echo
msg "Готово: Парсер V1 (1.0-1α) е инсталиран."
echo "Стартирай:"
echo "  cd \"$ROOT\""
echo "  zhar run --parser=new --engine=ast examples/parser_v1_demo.zhar"
echo "  # старият режим остава: zhar run --parser=old --engine=vm FILE"
