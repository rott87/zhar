from __future__ import annotations
import sys, os, argparse, importlib, json, traceback
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

# ---------- Опит за импортиране на езиковото ядро ----------
try:
    from core.syntax.parser import parse
except Exception as e:
    print("ГРЕШКА: Не мога да импортирам core.syntax.parser.parse", file=sys.stderr)
    raise

# lexer (по желание, за tokens)
try:
    from core.syntax.lexer import tokenize as _zhar_tokenize
except Exception:
    _zhar_tokenize = None

# AST класове (толерантен режим)
try:
    from core.syntax.ast import Number, String, Name, ListExpr, DictExpr, Call, Assign, ExprStmt
except Exception:
    Number = String = Name = ListExpr = DictExpr = Call = Assign = ExprStmt = object

# ---------- Конфигурация и константи ----------
APP = "zhar"
EXIT_OK=0; EXIT_COMPILE=2; EXIT_RUNTIME=3; EXIT_USAGE=64
CONFIG_PATHS = [
    os.path.expanduser("~/.config/zhar/config.toml"),
    os.path.expanduser("~/.zhar/config.toml"),
]

ANSI = {
    "red":"\033[31m","green":"\033[32m","yellow":"\033[33m","blue":"\033[34m",
    "magenta":"\033[35m","cyan":"\033[36m","reset":"\033[0m"
}
def _color(s, c):  return f"{ANSI.get(c,'')}{s}{ANSI['reset']}" if sys.stderr.isatty() else str(s)
def eprint(*a, **k): print(*a, file=sys.stderr, **k)

# ---------- TOML зареждане/запис (дефинирано ПРЕДИ да се ползва) ----------
def load_toml(path: str) -> Dict[str,Any]:
    if not os.path.exists(path): return {}
    try:
        if sys.version_info >= (3,11):
            import tomllib
            with open(path,"rb") as f: return tomllib.load(f)
    except Exception:
        pass
    data: Dict[str,Any] = {}
    cur = data
    try:
        with open(path,"r",encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"): continue
                if line.startswith("[") and line.endswith("]"):
                    cur = data.setdefault(line[1:-1],{})
                    continue
                if "=" in line:
                    k,v = [x.strip() for x in line.split("=",1)]
                    if v.startswith(("'",'"')) and v.endswith(("'",'"')): v=v[1:-1]
                    elif v.lower() in ("true","false"): v = (v.lower()=="true")
                    else:
                        try: v=int(v)
                        except:
                            try: v=float(v)
                            except: pass
                    cur[k]=v
    except Exception:
        return {}
    return data

def save_toml(path: str, data: Dict[str,Any]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines=[]
    for k,v in data.items():
        if isinstance(v, dict):
            lines.append(f"[{k}]")
            for kk,vv in v.items():
                if isinstance(vv,bool):
                    lines.append(f"{kk} = {'true' if vv else 'false'}")
                elif isinstance(vv,(int,float)):
                    lines.append(f"{kk} = {vv}")
                else:
                    s = str(vv).replace('"','\\"')
                    lines.append(f'{kk} = "{s}"')
            lines.append("")
        else:
            s = str(v).replace('"','\\"')
            lines.append(f'{k} = "{s}"')
    with open(path,"w",encoding="utf-8") as f: f.write("\n".join(lines))

def _load_cli_engine_default() -> str:
    cfg = {}
    for p in CONFIG_PATHS:
        cfg |= load_toml(p)
    cli = cfg.get("cli", {}) if isinstance(cfg, dict) else {}
    return str(cli.get("engine", os.environ.get("ZHAR_ENGINE", "vm")))

DEFAULT_ENGINE = _load_cli_engine_default()

# ---------- Конфигурация на Python моста ----------
@dataclass
class PyBridgeCfg:
    safe: bool = True
    allow: List[str] = None
    @staticmethod
    def from_env_and_file() -> "PyBridgeCfg":
        cfg_file: Dict[str,Any] = {}
        for p in CONFIG_PATHS:
            cfg_file |= load_toml(p)
        bridge = cfg_file.get("py_bridge", {}) if isinstance(cfg_file, dict) else {}
        env_safe = os.environ.get("ZHAR_PY_SAFE", "1").lower() not in ("","0","false","no")
        env_allow = os.environ.get("ZHAR_PY_ALLOW", bridge.get("allow","math"))
        allow = [x.strip() for x in (env_allow or "math").split(",") if x.strip()]
        return PyBridgeCfg(safe=env_safe, allow=allow)

# ---------- AST Engine (разширен) ----------
class AstEngine:
    def __init__(self, bridge: PyBridgeCfg, verbose: int = 0):
        self.bridge = bridge
        self.verbose = verbose
        self.env: Dict[str,Any] = {}
    def _py_call(self, spec: str, pos_args):
        if not isinstance(pos_args, list): pos_args = [pos_args]
        parts = str(spec).split(".") if spec else []
        mod_name = parts[0] if parts else ""
        if self.bridge.safe and mod_name not in set(self.bridge.allow):
            raise RuntimeError(f"Забранен модул за Python мост: {mod_name!r}. Разрешени: {','.join(self.bridge.allow)}")
        mod = importlib.import_module(mod_name)
        obj: Any = mod
        for p in parts[1:]:
            obj = getattr(obj, p)
        return obj(*pos_args)
    def _get(self, obj, *names):
        for n in names:
            if hasattr(obj, n): return getattr(obj, n)
        return None
    def _fname(self, f):
        if isinstance(f, Name):   return getattr(f,"id",None)
        if isinstance(f, String): return getattr(f,"value",None)
        return getattr(f, "name", f)
    def _ev(self, e):
        binops = {
            "+": lambda a,b: a+b, "-": lambda a,b: a-b, "*": lambda a,b: a*b, "/": lambda a,b: a/b,
            "%": lambda a,b: a%b, "**": lambda a,b: a**b,
            "<": lambda a,b: a<b, "<=": lambda a,b: a<=b, ">": lambda a,b: a>b, ">=": lambda a,b: a>=b,
            "==": lambda a,b: a==b, "!=": lambda a,b: a!=b,
        }
        if isinstance(e, Number): return getattr(e,"value",e)
        if isinstance(e, String): return getattr(e,"value",e)
        if isinstance(e, Name):   return self.env.get(getattr(e,"id",None), None)
        if isinstance(e, ListExpr):
            elems = self._get(e,"elements","items","elems","values") or []
            return [self._ev(x) for x in elems]
        if isinstance(e, DictExpr):
            pairs = self._get(e,"entries","items","pairs") or []
            out={}
            for it in pairs:
                if isinstance(it, tuple) and len(it)==2:
                    k,v = it
                else:
                    k = self._get(it,"key","k"); v=self._get(it,"value","v")
                out[self._ev(k)] = self._ev(v)
            return out
        if isinstance(e, Assign):
            name = getattr(getattr(e,"name",e),"id", getattr(e,"name",None))
            val = self._ev(getattr(e,"value",None))
            self.env[name]=val
            return val
        if isinstance(e, ExprStmt):
            sub = self._get(e,"value","expr","expression","e")
            return self._ev(sub)
        if isinstance(e, Call):
            fn = self._fname(getattr(e,"func",None))
            if isinstance(fn,str) and fn.startswith("__binop__"):
                op = fn[len("__binop__"):]
                a = self._ev(getattr(e,"args")[0]); b = self._ev(getattr(e,"args")[1])
                return binops[op](a,b)
            args = [self._ev(a) for a in getattr(e,"args",[])]
            if fn in ("Печат","Печати","Print"):
                print(*args); return None
            if fn in ("Дължина","Len"):
                return len(args[0]) if args else 0
            if fn in ("Вид","Type"):
                return type(args[0]).__name__ if args else "NoneType"
            if fn in ("Въведи","Input"):
                prompt = str(args[0]) if args else ""
                return input(prompt)
            if fn in ("PythonВикай","ПитонВикай"):
                spec = str(args[0]) if len(args)>=1 else ""
                call_args = args[1] if len(args)>=2 else []
                return self._py_call(spec, call_args)
            return None
        return None
    def run_source(self, src: str) -> Any:
        prog = parse(src)
        body = self._get(prog,"statements","stmts","body")
        if body is None and isinstance(prog,list): body = prog
        body = body or []
        last=None
        for st in body:
            last = self._ev(st)
        return last

# ---------- VM Engine (ако е наличен) ----------
class VmEngine:
    def __init__(self, verbose: int = 0):
        self.verbose = verbose
        try:
            from core.vm import VM, compile as vm_compile  # type: ignore
            self.VM = VM
            self._compile = vm_compile
        except Exception as e:
            raise RuntimeError("VM модулът не е наличен или е с грешка при импортиране.") from e
    def run_source(self, src: str) -> Any:
        code = self._compile(src)
        vm = self.VM()
        return vm.run(code)

# ---------- Помощни ----------
def read_text(path_or_dash: str) -> str:
    if path_or_dash in ("-","/dev/stdin"): return sys.stdin.read()
    with open(path_or_dash,"r",encoding="utf-8") as f: return f.read()
def write_text(path: str, text: str) -> None:
    with open(path,"w",encoding="utf-8") as f: f.write(text)
def choose_engine(name: str, bridge: PyBridgeCfg, verbose: int):
    if name == "vm":
        try:
            return VmEngine(verbose=verbose)
        except Exception:
            eprint(_color("Внимание: VM недостъпен → превключвам към AST.", "yellow"))
            return AstEngine(bridge, verbose=verbose)
    return AstEngine(bridge, verbose=verbose)
def simple_format(src: str) -> str:
    lines = []
    for line in src.splitlines():
        lines.append(line.replace("\t","    ").rstrip())
    out = "\n".join(lines)
    if not out.endswith("\n"): out += "\n"
    return out
def ast_to_json(node) -> Any:
    if node is None: return None
    if isinstance(node, (str,int,float,bool)): return node
    if isinstance(node, list): return [ast_to_json(x) for x in node]
    d={}
    for k in dir(node):
        if k.startswith("_"): continue
        try: v = getattr(node,k)
        except Exception: continue
        if callable(v): continue
        if k in ("parent",): continue
        try:
            json.dumps(v); d[k]=v
        except Exception:
            if isinstance(v,(list,tuple)):
                d[k]=[ast_to_json(x) for x in v]
            else:
                d[k]=str(v)
    d["__class__"]=node.__class__.__name__
    return d

# ---------- Подкоманди ----------
def cmd_run(args) -> int:
    bridge = PyBridgeCfg.from_env_and_file()
    eng = choose_engine(args.engine, bridge, args.verbose)
    try:
        src = read_text(args.file)
        eng.run_source(src)
        return EXIT_OK
    except Exception as e:
        if args.trace: traceback.print_exc()
        eprint(_color(f"ГРЕШКА (run): {e}", "red"))
        return EXIT_RUNTIME

def cmd_eval(args) -> int:
    bridge = PyBridgeCfg.from_env_and_file()
    eng = choose_engine(args.engine, bridge, args.verbose)
    try:
        result = eng.run_source(args.code)
        if result is not None and not args.quiet:
            print(result)
        return EXIT_OK
    except Exception as e:
        if args.trace: traceback.print_exc()
        eprint(_color(f"ГРЕШКА (eval): {e}", "red"))
        return EXIT_RUNTIME

def cmd_repl(args) -> int:
    bridge = PyBridgeCfg.from_env_and_file()
    eng = choose_engine(args.engine, bridge, args.verbose)
    try:
        import readline  # optional
    except Exception:
        pass
    if not isinstance(eng, AstEngine):
        eprint(_color("Забележка: REPL работи най-добре с AST; VM ще компилира всеки ред отделно.", "yellow"))
    print(_color("ЖАР REPL — :help  :env  :load <файл>  :reset  :quit", "cyan"))
    buf: List[str]=[]
    def balanced(s: str) -> bool:
        opens=0; in_str=None
        for ch in s:
            if in_str:
                if ch==in_str: in_str=None
                elif ch=="\\": continue
            else:
                if ch in ("'",'"'): in_str=ch
                elif ch in "([{": opens+=1
                elif ch in ")]}": opens=max(0,opens-1)
        return opens==0 and in_str is None
    while True:
        try:
            line = input("… " if buf else "ЖАР> ")
        except EOFError:
            print(); break
        if not buf and line.startswith(":"):
            cmd=line.strip().split()
            if cmd[0] in (":quit",":q"): break
            if cmd[0]==":help":
                print(":help  :env  :load <файл>  :reset  :quit"); continue
            if cmd[0]==":env":
                cfg = PyBridgeCfg.from_env_and_file()
                print(f"engine={args.engine}  safe={cfg.safe}  allow={','.join(cfg.allow)}"); continue
            if cmd[0]==":reset":
                if isinstance(eng, AstEngine): eng.env.clear(); print("ОК: средата е изчистена."); continue
            if cmd[0]==":load" and len(cmd)>=2:
                try:
                    src = read_text(cmd[1])
                    if isinstance(eng, AstEngine): eng.env.clear()
                    eng.run_source(src)
                except Exception as e:
                    if args.trace: traceback.print_exc()
                    eprint(_color(f"ГРЕШКА при :load: {e}", "red"))
                continue
            print("Непозната команда. :help"); continue
        buf.append(line)
        if not balanced("\n".join(buf)): continue
        src = "\n".join(buf); buf.clear()
        try:
            res = eng.run_source(src)
            if res is not None: print(_color(repr(res),"magenta"))
        except Exception as e:
            if args.trace: traceback.print_exc()
            eprint(_color(f"ГРЕШКА: {e}", "red"))
    return EXIT_OK

def cmd_ast(args) -> int:
    try:
        src = read_text(args.file)
        tree = parse(src)
        out = ast_to_json(tree)
        print(json.dumps(out, ensure_ascii=False, indent=2 if args.pretty else None))
        return EXIT_OK
    except Exception as e:
        if args.trace: traceback.print_exc()
        eprint(_color(f"ГРЕШКА (ast): {e}", "red"))
        return EXIT_COMPILE

def cmd_tokens(args) -> int:
    if _zhar_tokenize is None:
        eprint(_color("Токенизаторът не е наличен (core.syntax.lexer.tokenize).", "yellow"))
        return EXIT_USAGE
    try:
        src = read_text(args.file)
        for t in _zhar_tokenize(src): print(t)
        return EXIT_OK
    except Exception as e:
        if args.trace: traceback.print_exc()
        eprint(_color(f"ГРЕШКА (tokens): {e}", "red"))
        return EXIT_COMPILE

def cmd_check(args) -> int:
    try:
        parse(read_text(args.file))
        if not args.quiet: print("OK")
        return EXIT_OK
    except Exception as e:
        if args.trace: traceback.print_exc()
        eprint(_color(f"Синтактична грешка: {e}", "red"))
        return EXIT_COMPILE

def cmd_fmt(args) -> int:
    try:
        src = read_text(args.file)
        out = simple_format(src)
        if args.inplace: write_text(args.file, out)
        else: print(out, end="")
        return EXIT_OK
    except Exception as e:
        eprint(_color(f"ГРЕШКА (fmt): {e}", "red"))
        return EXIT_RUNTIME

def cmd_pybridge(args) -> int:
    cfg = PyBridgeCfg.from_env_and_file()
    if args.show:
        print(f"safe={cfg.safe}  allow={','.join(cfg.allow)}"); return EXIT_OK
    if args.safe is not None: cfg.safe = bool(args.safe)
    if args.allow is not None: cfg.allow = [x.strip() for x in args.allow.split(",") if x.strip()]
    if args.save:
        data = {}
        for p in CONFIG_PATHS: data |= load_toml(p)
        data["py_bridge"] = {"safe": cfg.safe, "allow": ",".join(cfg.allow)}
        save_toml(CONFIG_PATHS[0], data)
        print(f"Записано в {CONFIG_PATHS[0]}")
    else:
        print(f"(без запис) safe={cfg.safe} allow={','.join(cfg.allow)}")
    return EXIT_OK

def cmd_about(args) -> int:
    print("ЖАР CLI — разширен интерпретатор")
    print(f"Python {sys.version.split()[0]}  | cwd={os.getcwd()}")
    print(f"Default engine={DEFAULT_ENGINE} (превключва се с -E/--engine или [cli].engine)")
    return EXIT_OK

# ---------- Аргументи ----------
def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="zhar", description="ZHAR CLI (разширен)")
    ap.add_argument("-E","--engine", choices=["vm","ast"], default=DEFAULT_ENGINE, help="Избор на изпълнител")
    ap.add_argument("-v","--verbose", action="count", default=0, help="Повече информация (може многократно)")
    ap.add_argument("--trace", action="store_true", help="Пълен traceback при грешка")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Изпълнение на файл (или '-' за stdin)")
    p_run.add_argument("file"); p_run.set_defaults(func=cmd_run)

    p_eval = sub.add_parser("eval", help="Едноредов/кратък израз")
    p_eval.add_argument("code"); p_eval.add_argument("-q","--quiet", action="store_true")
    p_eval.set_defaults(func=cmd_eval)

    p_repl = sub.add_parser("repl", help="Интерактивна конзола")
    p_repl.set_defaults(func=cmd_repl)

    p_ast = sub.add_parser("ast", help="Печат на AST като JSON")
    p_ast.add_argument("file"); p_ast.add_argument("--pretty", action="store_true")
    p_ast.set_defaults(func=cmd_ast)

    p_tok = sub.add_parser("tokens", help="Лексеми/токени от входа")
    p_tok.add_argument("file"); p_tok.set_defaults(func=cmd_tokens)

    p_chk = sub.add_parser("check", help="Само синтактична проверка")
    p_chk.add_argument("file"); p_chk.add_argument("-q","--quiet", action="store_true")
    p_chk.set_defaults(func=cmd_check)

    p_fmt = sub.add_parser("fmt", help="Мини форматер (табове→интервали, trim, newline)")
    p_fmt.add_argument("file"); p_fmt.add_argument("-i","--inplace", action="store_true")
    p_fmt.set_defaults(func=cmd_fmt)

    p_py = sub.add_parser("py-bridge", help="Показва/настройва Python моста")
    p_py.add_argument("--show", action="store_true")
    p_py.add_argument("--safe", choices=["on","off"])
    p_py.add_argument("--allow")
    p_py.add_argument("--save", action="store_true")
    def _coerce_safe(ns):
        if ns.safe is None: return None
        return ns.safe == "on"
    p_py.set_defaults(func=cmd_pybridge, _coerce_safe=_coerce_safe)

    p_ab = sub.add_parser("about", help="Инфо за CLI")
    p_ab.set_defaults(func=cmd_about)
    return ap

def main(argv: Optional[List[str]] = None) -> int:
    ap = build_argparser()
    args = ap.parse_args(argv)
    if getattr(args, "func", None) is cmd_pybridge and hasattr(args, "_coerce_safe"):
        args.safe = args._coerce_safe(args); delattr(args, "_coerce_safe")
    try:
        return int(args.func(args))
    except KeyboardInterrupt:
        eprint(_color("\nПрекъснато от потребителя.", "yellow"))
        return 130

if __name__ == "__main__":
    raise SystemExit(main())
