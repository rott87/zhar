from .bridges.php_bridge import get_bridge as get_php_bridge, available as php_available
from .bridges.python_bridge import get_bridge as get_python_bridge, available as python_available
from core.bridges.ruby_bridge import get_ruby_bridge
from typing import Any, List, Dict, Optional
from .bytecode import Code
import math, time, random
import os, pathlib
from .bridges.php_bridge import get_bridge, available as php_available
from .bridges.ruby_bridge import get_bridge as get_ruby_bridge, available as ruby_available

import cmath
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

def create_zhar_exception(exc_type, message="", **kwargs):
    """Създава exception като речник за лесен достъп в Zhar"""
    exc = {
        "type": exc_type,
        "message": str(message),
        "stack_trace": [],
        "__str__": lambda: f"{exc_type}: {message}",
        "__repr__": lambda: f"{exc_type}('{message}')"
    }
    exc.update(kwargs)
    return exc

class VM:
    def __init__(self):
        self.frames: List[Frame] = []
        self.iterators: List = []  # Stack за итератори
        self.builtins = {
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "sqrt": math.sqrt, "abs": abs, "log": math.log, "ln": math.log,
            "log10": math.log10, "exp": math.exp, "pow": pow, "корен": math.sqrt,
            "Print": print, "Печат": print, "Печати": print,
            "Цяло": lambda x: int(x),
            "Закръгли": lambda x: round(x),
            "Случайно": lambda : random.random(),
            "СлучайноЦяло": lambda a,b: int(random.randint(int(a), int(b))),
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
            "ГорниБукви": lambda s: str(s).upper(),
            "ДолниБукви": lambda s: str(s).lower(),
            "Заглавни": lambda s: str(s).title(),
            "Брой": lambda s, sub: str(s).count(str(sub)),
            "Обръщане": lambda s: (str(s)[::-1] if isinstance(s,str) else list(reversed(list(s)))) ,

            # Списъци
            "Списък": lambda *xs: list(xs),
            "Елемент": lambda xs, i: xs[int(i)],
            "Задай": lambda xs, i, v: (xs.__setitem__(int(i), v) or v),
            "Добави": lambda xs, v: (xs.append(v) or len(xs)),
            "Премахни": lambda xs, i: xs.pop(int(i)),
            "Слей": lambda a, b: list(a)+list(b),
            "Клонирай": lambda xs: list(xs),
            "Сортирай": lambda xs: sorted(list(xs)),
            "Уникални": lambda xs: list(dict.fromkeys(list(xs))),
            "Реверсирай": lambda xs: list(reversed(list(xs))) if not isinstance(xs,str) else str(xs)[::-1],
            "Сума": lambda xs: (sum(xs) if not any(isinstance(x,(str,bytes)) for x in xs) else 0),
            "Средно": lambda xs: ( (sum(xs)/len(xs)) if (len(xs)>0 and not any(isinstance(x,(str,bytes)) for x in xs)) else 0 ),
        })

        # помощна константа за градуси→радиани
        self.builtins.setdefault("_DEG", 3.141592653589793/180.0)
        # формат на време
        self.builtins.setdefault("ФорматирайДата", lambda ms: __import__("time").strftime("%Y-%m-%d %H:%M:%S", __import__("time").localtime(float(ms)/1000.0)))

        # ---- Файлова система (sandbox) ----
        def _fs_root() -> str:
            return os.path.abspath(os.getenv('ZHAR_FS_ROOT', os.getcwd()))

        def _assert_in_root(path: str) -> str:
            root = _fs_root()
            p = os.path.abspath(path)
            # Защита срещу излизане извън root
            if os.path.commonpath([p, root]) != root:
                raise RuntimeError(f"FS sandbox: излизане извън разрешения корен {root}")
            return p

        def _read_text(path: str, max_kb: int = 256) -> str:
            p = _assert_in_root(path)
            max_bytes = int(max_kb)*1024
            size = os.path.getsize(p) if os.path.exists(p) else 0
            if size > max_bytes:
                raise RuntimeError("FS sandbox: файлът е твърде голям")
            with open(p, 'r', encoding='utf-8') as f:
                return f.read()

        def _write_text(path: str, text: Any, max_kb: int = 256) -> int:
            p = _assert_in_root(path)
            data = str(text)
            if len(data.encode('utf-8')) > int(max_kb)*1024:
                raise RuntimeError("FS sandbox: твърде голям запис")
            os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(data)
            return len(data)

        def _file_exists(path: str) -> bool:
            p = _assert_in_root(path)
            return os.path.exists(p)

        def _list_directory(path: str = ".") -> list:
            p = _assert_in_root(path)
            if not os.path.isdir(p):
                raise RuntimeError(f"Пътят '{path}' не е директория")
            return sorted(os.listdir(p))

        def _create_directory(path: str) -> bool:
            p = _assert_in_root(path)
            try:
                os.makedirs(p, exist_ok=True)
                return True
            except OSError as e:
                raise RuntimeError(f"Не може да се създаде директория: {e}")

        def _delete_file(path: str) -> bool:
            p = _assert_in_root(path)
            try:
                if os.path.isfile(p):
                    os.remove(p)
                elif os.path.isdir(p):
                    os.rmdir(p)  # Само празни директории
                else:
                    return False
                return True
            except OSError as e:
                raise RuntimeError(f"Не може да се изтрие файл/директория: {e}")

        def _get_file_info(path: str) -> dict:
            p = _assert_in_root(path)
            if not os.path.exists(p):
                raise RuntimeError(f"Файлът '{path}' не съществува")
            stat = os.stat(p)
            return {
                "размер": stat.st_size,
                "модифициран": int(stat.st_mtime * 1000),
                "създаден": int(stat.st_ctime * 1000),
                "тип": ("директория" if os.path.isdir(p) else "файл")
            }

        self.builtins.update({
            # Основни файлови операции
            "ПрочетиТекст": _read_text,
            "ЗапишиТекст": _write_text,
            "СъществуваФайл": _file_exists,
            "СписъкДиректория": _list_directory,
            "СъздайДиректория": _create_directory,
            "ИзтрийФайл": _delete_file,
            "ИнформацияФайл": _get_file_info,
            
            # Псевдоними с по-къси имена
            "ПрочетиФайл": _read_text,
            "ЗапишиФайл": _write_text,
        })

        # ---- std/time/ модул ----
        import time as time_module
        import datetime
        
        self.builtins.update({
            # Основни time функции
            "СегаТочно": lambda: int(time_module.time() * 1000),  # милисекунди от epoch
            "УниксВреме": lambda: int(time_module.time()),        # секунди от epoch
            "ФорматирайВреме": lambda timestamp, fmt="%Y-%m-%d %H:%M:%S": (
                datetime.datetime.fromtimestamp(float(timestamp)/1000 if timestamp > 1e10 else float(timestamp))
                .strftime(str(fmt))
            ),
            "ПарсирайВреме": lambda time_str, fmt="%Y-%m-%d %H:%M:%S": (
                int(datetime.datetime.strptime(str(time_str), str(fmt)).timestamp() * 1000)
            ),
            "СпиМилисекунди": lambda ms: time_module.sleep(float(ms) / 1000.0),
            "СпиСекунди": lambda s: time_module.sleep(float(s)),
            
            # Помощни функции 
            "МилисекундиВСекунди": lambda ms: float(ms) / 1000.0,
            "СекундиВМилисекунди": lambda s: int(float(s) * 1000),
            
            # Хронометър функции
            "НовХронометър": lambda: {"начало": int(time_module.time() * 1000)},
            "ИзмериХронометър": lambda хр: int(time_module.time() * 1000) - хр["начало"],
            "РестартирайХронометър": lambda хр: (хр.update({"начало": int(time_module.time() * 1000)}) or хр),
        })

        # ---- std/crypto/ модул ----
        import hashlib
        import base64
        
        def _sha256(data):
            if isinstance(data, str):
                data = data.encode('utf-8')
            elif isinstance(data, (list, tuple)):
                data = str(data).encode('utf-8')
            else:
                data = str(data).encode('utf-8')
            return hashlib.sha256(data).hexdigest()
        
        def _base64_encode(data):
            if isinstance(data, str):
                data = data.encode('utf-8')
            else:
                data = str(data).encode('utf-8')
            return base64.b64encode(data).decode('ascii')
        
        def _base64_decode(data):
            try:
                return base64.b64decode(str(data)).decode('utf-8')
            except Exception as e:
                raise RuntimeError(f"Грешка при Base64 декодиране: {e}")
        
        self.builtins.update({
            "SHA256": _sha256,
            "Base64Кодирай": _base64_encode,
            "Base64Декодирай": _base64_decode,
        })

        # ---- std/formats/ модул (JSON) ----
        import json
        
        def _json_parse(text):
            try:
                return json.loads(str(text))
            except json.JSONDecodeError as e:
                raise RuntimeError(f"Грешка при парсиране на JSON: {e}")
        
        def _json_stringify(obj):
            try:
                return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
            except TypeError as e:
                raise RuntimeError(f"Грешка при сериализиране на JSON: {e}")
        
        self.builtins.update({
            "JSONПарсирай": _json_parse,
            "JSONСериализирай": _json_stringify,
        })

        # ---- std/errors/ модул - Exception класове ----
        import traceback

        # Exception constructors като builtin функции
        self.builtins.update({
            "Грешка": lambda msg="": create_zhar_exception("Грешка", str(msg)),
            "ГрешкаТип": lambda msg="", expected="", got="": create_zhar_exception("ГрешкаТип", str(msg), expected_type=str(expected), got_type=str(got)),
            "ГрешкаСтойност": lambda msg="", value=None: create_zhar_exception("ГрешкаСтойност", str(msg), value=value),
            "ГрешкаИндекс": lambda msg="", index=None, bounds=None: create_zhar_exception("ГрешкаИндекс", str(msg), index=index, bounds=bounds),
            "ГрешкаКлюч": lambda msg="", key=None: create_zhar_exception("ГрешкаКлюч", str(msg), key=key),
            "ГрешкаФайл": lambda msg="", path="", op="": create_zhar_exception("ГрешкаФайл", str(msg), path=str(path), operation=str(op)),
        })

        # ---- PHP bridge builtins ----

        # ---- Ruby bridge builtins ----
        self.builtins.update({
            "ИмаRuby": lambda: ruby_available(),
            "RubyИзисквай": lambda path: get_ruby_bridge().require(str(path)),
            "RubyBundle": lambda *groups: get_ruby_bridge().bundle(list(groups)),
            "RubyВикай": lambda name, args=None: get_ruby_bridge().call(str(name), list(args or [])),
        "ИмаPython": lambda: python_available(),
        "PythonВикай": lambda name, args=None: get_python_bridge().call(str(name), list(args or [])),
        "PythonЗареди": lambda модул: get_python_bridge().import_module(str(модул)),
        "RubyЗареди": lambda lib: get_ruby_bridge().call("require", [str(lib)]),
            "RubyСпри": lambda: get_ruby_bridge().stop(),
        })

        self.builtins.update({
            "ИмаPHP": lambda : php_available(),
            "PHPАвтолоуд": lambda path: get_bridge().autoload(str(path)),
            "PHPВикай": lambda name, args=None: get_bridge().call(str(name), list(args or [])),
            "PHPСпри": lambda : get_bridge().stop(),
        })

        # ---- Unified Bridge API (Sprint 4) ----
        self.builtins.update({
            "БриджВикай": self._unified_bridge_call,
            "КонфигурирайБридж": self._configure_bridge,
        })


        # ---- Мост към NumPy (ако е наличен) + разширени мат. примитиви ----
        have_numpy = False
        try:
            import numpy as _np
            have_numpy = True
            self.builtins.update({
                "ИмаNumPy": lambda: True,
                "Вектор":  lambda *xs: _np.array(xs, dtype=float),
                "Матрица": lambda rows: _np.array(rows, dtype=float),
                "Форма":   lambda a: list(_np.shape(a)),
                "Т":       lambda a: _np.transpose(a),
                "Транспонирай": lambda a: _np.transpose(a),
                "Норма":   lambda a: float(_np.linalg.norm(a)),
                "СкалярноПроизведение": lambda a,b: float(_np.vdot(a,b)) if _np.ndim(a)==_np.ndim(b)==1 else float(_np.sum(_np.multiply(a,b))),
                "Детерминанта": lambda a: float(_np.linalg.det(a)),
                "Обърни":  lambda a: _np.linalg.inv(a),
                "Ранг":    lambda a: int(_np.linalg.matrix_rank(a)),
                "РешиЛин": lambda A,b: _np.linalg.solve(A,b),
                "СумаЕл":  lambda a: float(_np.sum(a)),
                "МаксЕл":  lambda a: float(_np.max(a)),
                "МинЕл":   lambda a: float(_np.min(a)),
                "СлучайноНормално": lambda mu=0.0, sigma=1.0: float(_np.random.normal(float(mu), float(sigma))),
            })
        except Exception:
            self.builtins.setdefault("ИмаNumPy", lambda: False)
            def _transpose(m):
                return [ [m[j][i] for j in range(len(m))] for i in range(len(m[0])) ] if m and hasattr(m[0],'__len__') else m
            def _dot(a,b): return sum(a[i]*b[i] for i in range(len(a)))
            def _norm(a):  return (sum(x*x for x in a))**0.5
            def _det(m):
                n=len(m)
                if n==2: (a,b),(c,d)=m; return a*d-b*c
                if n==3:
                    a,b,c=m[0]; d,e,f=m[1]; g,h,i=m[2]
                    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
                raise NotImplementedError("Детерминанта без NumPy: само 2x2/3x3")
            def _solve_2x2(A,b):
                if len(A)==2 and len(A[0])==2 and len(b)==2:
                    (a,b1),(c,d)=A; e,f=b; det=a*d-b1*c
                    if det==0: raise ZeroDivisionError("Сингулярна матрица")
                    return [ (e*d-b1*f)/det, (a*f-e*c)/det ]
                raise NotImplementedError("РешиЛин без NumPy: само 2x2")
            self.builtins.update({
                "Вектор":  lambda *xs: [float(x) for x in xs],
                "Матрица": lambda rows: [[float(x) for x in r] for r in rows],
                "Форма":   lambda a: [len(a), len(a[0])] if a and hasattr(a[0],'__len__') else [len(a)],
                "Транспонирай": _transpose, "Т": _transpose,
                "Норма": _norm, "СкалярноПроизведение": _dot,
                "Детерминанта": _det, "РешиЛин": _solve_2x2,
                "СумаЕл": lambda a: (sum(sum(r) for r in a) if a and hasattr(a[0],'__len__') else sum(a)),
                "МаксЕл": lambda a: (max(max(r) for r in a) if a and hasattr(a[0],'__len__') else max(a)),
                "МинЕл":  lambda a: (min(min(r) for r in a) if a and hasattr(a[0],'__len__') else min(a)),
            })
        self.builtins.update({
            "Компл": lambda a,b=0.0: complex(a,b),
            "Ре": lambda z: float((z).real), "Им": lambda z: float((z).imag),
            "Конюгат": lambda z: (z).conjugate(), "Аргумент": lambda z: float(cmath.phase(z)),
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "asinh": math.asinh, "acosh": math.acosh, "atanh": math.atanh,
            "atan2": math.atan2, "hypot": math.hypot,
            "deg2rad": lambda x: float(x)*(math.pi/180.0),
            "rad2deg": lambda x: float(x)*(180.0/math.pi),
            "tau": (math.tau if hasattr(math,"tau") else 2*math.pi),
            "Inf": float("inf"), "NaN": float("nan"),
            "Gamma": math.gamma, "Beta": lambda x,y: math.gamma(x)*math.gamma(y)/math.gamma(x+y),
            "Erf": getattr(math,"erf", lambda _: (_ for _ in ()).throw(RuntimeError("math.erf липсва"))),
            "Erfc": getattr(math,"erfc", lambda _: (_ for _ in ()).throw(RuntimeError("math.erfc липсва"))),
            "Комбинации": (lambda n,k: (math.comb(int(n),int(k)) if hasattr(math,"comb") else (math.factorial(int(n))//(math.factorial(int(k))*math.factorial(int(n)-int(k)))))),
        })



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
                    result = fn(*args)
                    if fn in (print, self.builtins['Печат'], self.builtins['Печати']):
                        fr.stack.append(None)  # Изчистваме None резултата от print
                    else:
                        fr.stack.append(result)
                else:
                    raise TypeError(f"Обектът не е функция: {fn}")
                continue

            if op == "BINARY_SUBSCR":
                index = fr.stack.pop()
                obj = fr.stack.pop()
                try:
                    if isinstance(obj, (list, tuple, str)):
                        idx = int(index)
                        if idx < 0:
                            idx += len(obj)
                        if idx < 0 or idx >= len(obj):
                            exc = create_zhar_exception("ГрешкаИндекс", 
                                f"Индексът {index} извън границите на {type(obj).__name__} с дължина {len(obj)}", 
                                index=index, bounds=len(obj))
                            raise RuntimeError(f"ZharException:{exc}")
                        fr.stack.append(obj[idx])
                    elif isinstance(obj, dict):
                        if index not in obj:
                            exc = create_zhar_exception("ГрешкаКлюч",
                                f"Ключът '{index}' не е намерен в речника",
                                key=index)
                            raise RuntimeError(f"ZharException:{exc}")
                        fr.stack.append(obj[index])
                    else:
                        exc = create_zhar_exception("ГрешкаТип",
                            f"Обектът от тип {type(obj).__name__} не поддържа индексация",
                            expected_type="list/dict/str", got_type=type(obj).__name__)
                        raise RuntimeError(f"ZharException:{exc}")
                except (IndexError, KeyError, TypeError) as e:
                    raise RuntimeError(str(e)) from e
                continue

            if op == "SLICE_SUBSCR":
                # Стекът: obj start end step
                step = fr.stack.pop()
                end = fr.stack.pop()
                start = fr.stack.pop()
                obj = fr.stack.pop()
                

                
                try:
                    if isinstance(obj, (list, tuple, str)):
                        # Конвертираме в int където е необходимо
                        s = int(start) if start is not None else None
                        e = int(end) if end is not None else None  
                        st = int(step) if step is not None else 1
                        
                        if st == 0:
                            raise ValueError("Стъпката за срез не може да бъде нула")
                        
                        result = obj[s:e:st]
                        fr.stack.append(result)
                    else:
                        raise TypeError(f"Обектът от тип {type(obj).__name__} не поддържа срезове")
                except (ValueError, TypeError) as e:
                    raise RuntimeError(str(e)) from e
                continue

            if op == "BUILD_LIST":
                count = int(arg)
                elements = []
                for _ in range(count):
                    elements.append(fr.stack.pop())
                elements.reverse()  # Поправяме реда
                fr.stack.append(elements)
                continue

            if op == "BUILD_DICT":
                count = int(arg)
                pairs = {}
                for _ in range(count):
                    value = fr.stack.pop()
                    key = fr.stack.pop()
                    pairs[key] = value
                fr.stack.append(pairs)
                continue

            if op == "GET_ITER":
                obj = fr.stack.pop()
                try:
                    if isinstance(obj, (list, tuple, str)):
                        # За списъци/низове използваме прост индексен iterator
                        iterator = {'obj': obj, 'index': 0, 'type': 'sequence'}
                    elif isinstance(obj, dict):
                        # За речници итерираме ключовете
                        iterator = {'obj': list(obj.keys()), 'index': 0, 'type': 'sequence'}
                    else:
                        raise TypeError(f"Обектът от тип {type(obj).__name__} не поддържа итерация")
                    self.iterators.append(iterator)
                except TypeError as e:
                    raise RuntimeError(str(e)) from e
                continue

            if op == "FOR_ITER":
                if not self.iterators:
                    raise RuntimeError("Няма iterator за FOR_ITER")
                iterator = self.iterators[-1]  # Последният iterator
                try:
                    obj = iterator['obj']
                    index = iterator['index']
                    if index < len(obj):
                        # Има още елементи
                        next_item = obj[index]
                        iterator['index'] = index + 1
                        fr.stack.append(next_item)
                    else:
                        # Няма повече елементи - скачаме
                        self.iterators.pop()  # Махаме iterator-а
                        fr.ip = int(arg)
                except (KeyError, IndexError) as e:
                    raise RuntimeError(f"Грешка в итератора: {e}") from e
                continue

            if op == "DUP_TOP":
                if fr.stack:
                    fr.stack.append(fr.stack[-1])
                continue

            if op == "POP_TOP":
                if fr.stack:
                    fr.stack.pop()
                continue

            if op == "RETURN": return fr.stack.pop() if fr.stack else None
            raise RuntimeError(f"Неизвестна инструкция: {op}")
        return None

    # ---- Sprint 4: Unified Bridge API ----
    
    def _parse_bridge_specifier(self, spec: str) -> tuple[str, str, str]:
        """
        Парсва bridge спецификатор във формат:
        - "python::math.sqrt" -> ("python", "function", "math.sqrt")
        - "ruby::String.upcase" -> ("ruby", "class_method", "String.upcase") 
        - "php::hash" -> ("php", "function", "hash")
        - "python::str.upper" -> ("python", "builtin_method", "str#upper") (special case за builtins)
        
        Връща (bridge_type, call_type, target)
        """
        if "::" not in spec:
            raise RuntimeError(f"Невалиден bridge спецификатор: '{spec}'. Очакван формат: 'bridge::target'")
        
        bridge_type, target = spec.split("::", 1)
        bridge_type = bridge_type.lower()
        
        if bridge_type not in ["python", "ruby", "php"]:
            raise RuntimeError(f"Неподдържан bridge тип: '{bridge_type}'. Поддържани: python, ruby, php")
        
        # Специални случаи за Python builtins
        if bridge_type == "python":
            # Builtin функции
            builtin_functions = ["len", "abs", "min", "max", "sum", "sorted", "reversed", "enumerate", "zip", "range", "type", "isinstance", "hasattr", "getattr", "setattr"]
            if target in builtin_functions:
                return bridge_type, "builtin_function", target
                
            # Builtin типове с методи  
            builtin_types = ["str", "int", "float", "list", "dict", "set", "tuple", "bool"]
            for bt in builtin_types:
                if target.startswith(f"{bt}."):
                    # Конвертираме str.upper -> str#upper за builtin методи
                    method = target[len(bt)+1:]
                    return bridge_type, "builtin_method", f"{bt}#{method}"
        
        # Определяме типа на извикването
        if "#" in target:
            call_type = "instance_method"
        elif "." in target and target[0].isupper():
            call_type = "class_method"
        else:
            call_type = "function"
        
        # Специални корекции за Ruby
        if bridge_type == "ruby":
            # За Ruby, String.upcase трябва да стане String#upcase с args[0] като receiver
            ruby_builtin_types = ["String", "Array", "Hash", "Integer", "Float"]
            for rt in ruby_builtin_types:
                if target.startswith(f"{rt}."):
                    method = target[len(rt)+1:]
                    call_type = "ruby_instance_method"
                    target = f"{rt}#{method}"
                    break
            
        return bridge_type, call_type, target

    def _unified_bridge_call(self, spec: str, *args):
        """
        Единен bridge call използвайки спецификатор.
        
        Примери:
        БриджВикай("python::math.sqrt", 16)
        БриджВикай("ruby::Time.now")  
        БриджВикай("php::strtoupper", "hello")
        """
        bridge_type, call_type, target = self._parse_bridge_specifier(str(spec))
        
        # Получаваме правилния bridge
        if bridge_type == "python":
            if not python_available():
                raise RuntimeError("Python bridge не е наличен")
            bridge = get_python_bridge()
        elif bridge_type == "ruby":
            if not ruby_available():
                raise RuntimeError("Ruby bridge не е наличен")
            bridge = get_ruby_bridge()
        elif bridge_type == "php":
            if not php_available():
                raise RuntimeError("PHP bridge не е наличен")
            bridge = get_bridge()  # PHP bridge
        else:
            raise RuntimeError(f"Неизвестен bridge тип: {bridge_type}")
        
        # Извикваме с timeout (5s по подразбиране)
        import threading
        import time
        
        timeout = getattr(self, '_bridge_timeout', {}).get(bridge_type, 5.0)
        result = [None]
        error = [None]
        
        def call_with_timeout():
            try:
                # Специално обработване за различни типове извиквания
                if bridge_type == "python" and call_type == "builtin_function":
                    # Директно извикване на builtin функции
                    import builtins
                    builtin_func = getattr(builtins, target)
                    result[0] = builtin_func(*args)
                elif bridge_type == "ruby" and call_type == "ruby_instance_method":
                    # Ruby instance методи - първият аргумент е receiver
                    if not args:
                        raise RuntimeError(f"Ruby instance метод {target} изисква поне 1 аргумент (receiver)")
                    result[0] = bridge.call(target, list(args))
                else:
                    result[0] = bridge.call(target, list(args))
            except Exception as e:
                error[0] = e
        
        thread = threading.Thread(target=call_with_timeout, daemon=True)
        thread.start()
        thread.join(timeout)
        
        if thread.is_alive():
            # Timeout - хвърляме грешка
            timeout_error = {
                "type": "ГрешкаTimeout", 
                "съобщение": f"Bridge извикването изтече ({timeout}s)",
                "bridge": bridge_type,
                "target": target,
                "timeout": timeout
            }
            raise RuntimeError(f"Bridge timeout: {spec}")
        
        if error[0]:
            raise error[0]
            
        return result[0]

    def _configure_bridge(self, bridge_type: str, setting: str, value):
        """
        Конфигурира bridge параметри.
        
        КонфигурирайБридж("python", "timeout", 10)
        """
        bridge_type = str(bridge_type).lower()
        setting = str(setting).lower()
        
        if not hasattr(self, '_bridge_config'):
            self._bridge_config = {}
        if not hasattr(self, '_bridge_timeout'):
            self._bridge_timeout = {}
            
        if bridge_type not in ["python", "ruby", "php"]:
            raise RuntimeError(f"Неизвестен bridge тип: {bridge_type}")
        
        if setting == "timeout":
            try:
                timeout_val = float(value)
                if timeout_val <= 0:
                    raise ValueError("Timeout трябва да е положително число")
                self._bridge_timeout[bridge_type] = timeout_val
            except ValueError as e:
                raise RuntimeError(f"Невалиден timeout: {value}") from e
        else:
            # Общи настройки
            if bridge_type not in self._bridge_config:
                self._bridge_config[bridge_type] = {}
            self._bridge_config[bridge_type][setting] = value
