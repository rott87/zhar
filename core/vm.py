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
            "Дължина": lambda s: (len(s) if hasattr(s,"__len__") else len(str(s))),
            "Подниз": lambda s,a,b=None: str(s)[int(a): int(a)+int(b) if b is not None else None],
            "Индекс": lambda s,x: (str(s).find(str(x)) if isinstance(x,str) else str(s)[int(x)]),
            "Диапазон": self._range_like,
            "Сега": lambda : int(time.time()*1000),
            "Спи": lambda ms: time.sleep(float(ms)/1000.0),
            "pi": math.pi, "e": math.e,
        }

        # ---- stdlib fast-path: низове и списъци ----
        self.builtins.update({
            # Низове
            "Съедини": lambda xs, sep="": str(sep).join([str(x) for x in (xs if isinstance(xs,(list,tuple)) else [xs])]),
            "Раздели": lambda s, sep=None: str(s).split(sep),
            "Замени": lambda s, old, new, count=None: (str(s).replace(str(old), str(new), int(count)) if count is not None else str(s).replace(str(old), str(new))),
            "КъмНиз": lambda x: str(x),
            "Подстрижи": lambda s: str(s).strip(),
            "ЗапочваС": lambda s, pref: str(s).startswith(str(pref)),
            "СвършваС": lambda s, suf: str(s).endswith(str(suf)),

            # Списъци
            "Списък": lambda *xs: list(xs),
            "Елемент": lambda xs, i: xs[int(i)],
            "Задай": lambda xs, i, v: (xs.__setitem__(int(i), v) or v),
            "Добави": lambda xs, v: (xs.append(v) or len(xs)),
            "Премахни": lambda xs, i: xs.pop(int(i)),
            "Слей": lambda a, b: list(a)+list(b),
        })

        # помощна константа за градуси→радиани
        self.builtins.setdefault("_DEG", 3.141592653589793/180.0)
        # формат на време
        self.builtins.setdefault("ФорматирайДата", lambda ms: __import__("time").strftime("%Y-%m-%d %H:%M:%S", __import__("time").localtime(float(ms)/1000.0)))


        # ---- stdlib fast-path: низове и списъци ----
        self.builtins.update({
            # Низове
            "Съедини": lambda xs, sep="": str(sep).join([str(x) for x in (xs if isinstance(xs,(list,tuple)) else [xs])]),
            "Раздели": lambda s, sep=None: str(s).split(sep),
            "Замени": lambda s, old, new, count=None: (str(s).replace(str(old), str(new), int(count)) if count is not None else str(s).replace(str(old), str(new))),
            "КъмНиз": lambda x: str(x),
            "Подстрижи": lambda s: str(s).strip(),
            "ЗапочваС": lambda s, pref: str(s).startswith(str(pref)),
            "СвършваС": lambda s, suf: str(s).endswith(str(suf)),

            # Списъци
            "Списък": lambda *xs: list(xs),
            "Елемент": lambda xs, i: xs[int(i)],
            "Задай": lambda xs, i, v: (xs.__setitem__(int(i), v) or v),
            "Добави": lambda xs, v: (xs.append(v) or len(xs)),
            "Премахни": lambda xs, i: xs.pop(int(i)),
            "Слей": lambda a, b: list(a)+list(b),
        })

        # помощна константа за градуси→радиани
        self.builtins.setdefault("_DEG", 3.141592653589793/180.0)
        # формат на време
        self.builtins.setdefault("ФорматирайДата", lambda ms: __import__("time").strftime("%Y-%m-%d %H:%M:%S", __import__("time").localtime(float(ms)/1000.0)))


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
        frame = Frame(code, globals, globals)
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
                fr.stack.append(Function(fcode, fr.globals))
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
