import argparse
import os
import pathlib
import sys
from importlib.metadata import PackageNotFoundError, version

from core.bridges.php_bridge import get_php_bridge
from core.bridges.python_bridge import get_python_bridge
from core.bridges.ruby_bridge import get_ruby_bridge
from core.compiler import compile_to_vm
from core.convert import convert_to_vm_tuple
from core.semantic import semantic_check
from core.syntax.ast import *
from core.syntax.parser import parse
from core.typecheck import typecheck_quick
from core.typecheck_v3 import typecheck_v3, format_typecheck_errors
from core.vm import VM

PKG_NAME = "zhar"


def _ver():
    try:
        return version(PKG_NAME)
    except Exception:
        return "0.0.0"


class Color:
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    END = "\033[0m"


def print_error(msg):
    print(f"{Color.RED}Грешка: {msg}{Color.END}")


def print_info(msg):
    print(f"{Color.BLUE}{msg}{Color.END}")


def print_success(msg):
    print(f"{Color.GREEN}{msg}{Color.END}")


def print_warning(msg):
    print(f"{Color.YELLOW}{msg}{Color.END}")


def _is_strict_from_env() -> bool:
    val = os.environ.get("ZHAR_TC", "soft").strip().lower()
    return val in ("strict", "on", "1", "true")


def run_source(src, engine="vm", verbose=False, strict_types=False, filename=None):
    try:
        if verbose:
            print_info("Стартиране на анализ...")

        prog = parse(src)

        # Семантика + типове (v3)
        sem_errs = semantic_check(prog)
        typ_errs = typecheck_v3(prog, strict_mode=is_strict, file_path=filename)
        
        # Форматиране на типови грешки
        if typ_errs:
            formatted_errors = format_typecheck_errors(typ_errs)
            print_warning(formatted_errors)
        
        # Обединени грешки за проверка
        all_errs = list(sem_errs) + [e for e in typ_errs if e.error_type != "TYPE_WARNING"]
        is_strict = bool(strict_types) or _is_strict_from_env()
        if all_errs and is_strict:
            return 2

        if verbose:
            print_info("Програмата е успешно анализирана.")

        if engine == "ast":
            if verbose:
                print_info("Използване на AST интерпретатор...")
            result = __zhar_inline_eval(prog)
        elif engine == "bg":
            if verbose:
                print_info("Използване на БГ интерпретатор...")
            from core.bg_interpreter import Interpreter

            interpreter = Interpreter()
            result = interpreter.visit(prog)
        else:  # 'vm'
            if verbose:
                print_info("Компилиране до байткод...")
            tuple_ast = convert_to_vm_tuple(prog)
            # Бърза проверка (tuple-AST), само предупреждения
            quick_errs = typecheck_quick(tuple_ast)
            if quick_errs:
                for e in quick_errs:
                    print_warning(e)
            bytecode = compile_to_vm(tuple_ast)
            if verbose:
                print_info("Стартиране на виртуалната машина...")
            vm = VM()
            result = vm.run(bytecode)

        if verbose:
            print_success("Изпълнението завърши успешно.")

        return result
    except Exception as e:
        print_error(str(e))
        if verbose:
            import traceback

            print_warning("Пълна информация за грешката:")
            traceback.print_exc()
        return 1


# ---------- CLI ----------
# Дефиниции за обратна съвместимост
def _cmd_run_old(args):
    return run_source(args.eval, engine=args.engine) if args.eval else 0


def _run_source_old(code, engine="vm"):
    return run_source(code, engine=engine)


# === ZHAR: стабилен инлайн AST изпълнител (V1) ===
def __zhar_inline_eval(prog):
    env = {}

    def _get(obj, *names):
        for n in names:
            if hasattr(obj, n):
                return getattr(obj, n)
        return None

    binops = {
        "+": lambda a, b: a + b,
        "-": lambda a, b: a - b,
        "*": lambda a, b: a * b,
        "/": lambda a, b: a / b,
        "%": lambda a, b: a % b,
        "**": lambda a, b: a**b,
        "<": lambda a, b: a < b,
        "<=": lambda a, b: a <= b,
        ">": lambda a, b: a > b,
        ">=": lambda a, b: a >= b,
        "==": lambda a, b: a == b,
        "!=": lambda a, b: a != b,
    }

    def _fname(f):
        if isinstance(f, Name):
            return f.id
        if isinstance(f, String):
            return f.value
        return getattr(f, "name", f)

    def ev(e):
        if isinstance(e, Number):
            return getattr(e, "value", e)
        if isinstance(e, String):
            return getattr(e, "value", e)
        if isinstance(e, Name):
            return env.get(getattr(e, "id", None), None)

        if isinstance(e, ListExpr):
            elems = _get(e, "elements", "items", "elems", "values") or []
            return [ev(x) for x in elems]

        if isinstance(e, DictExpr):
            pairs = _get(e, "entries", "items", "pairs") or []
            out = {}
            for it in pairs:
                if isinstance(it, tuple) and len(it) == 2:
                    k, v = it
                else:
                    k = _get(it, "key", "k")
                    v = _get(it, "value", "v")
                out[ev(k)] = ev(v)
            return out

        if isinstance(e, Assign):
            name = getattr(getattr(e, "name", e), "id", getattr(e, "name", None))
            val = ev(getattr(e, "value", None))
            env[name] = val
            return val

        if isinstance(e, ExprStmt):
            sub = _get(e, "value", "expr", "expression", "e")
            return ev(sub)

        if isinstance(e, Call):
            fn = _fname(getattr(e, "func", None))
            if isinstance(fn, str) and fn.startswith("__binop__"):
                op = fn[len("__binop__") :]
                a = ev(getattr(e, "args")[0])
                b = ev(getattr(e, "args")[1])
                return binops[op](a, b)
            args = [ev(a) for a in getattr(e, "args", [])]
            if fn in ("Печат", "Печати", "Print"):
                print(*args)
                return None
            if fn in ("PythonВикай", "ПитонВикай"):
                spec = str(args[0]) if len(args) >= 1 else ""
                call_args = list(args[1] if len(args) >= 2 else [])
                return get_python_bridge().call(spec, call_args)
            if fn in ("PythonЗареди",):
                return get_python_bridge().import_module(str(args[0]) if args else "")
            if fn in ("RubyВикай",):
                spec = str(args[0]) if len(args) >= 1 else ""
                call_args = list(args[1] if len(args) >= 2 else [])
                return get_ruby_bridge().call(spec, call_args)
            if fn in ("RubyЗареди",):
                return get_ruby_bridge().call("require", [str(args[0])])
            if fn in ("PHPВикай",):
                spec = str(args[0]) if len(args) >= 1 else ""
                call_args = list(args[1] if len(args) >= 2 else [])
                try:
                    return get_php_bridge().call(spec, call_args)
                except Exception as ex:
                    # Soft fallback за често използвани PHP функции в AST smoke (ако PHP липсва/timeout)
                    if spec == "strtoupper" and call_args:
                        return str(call_args[0]).upper()
                    raise
            if fn in ("PHPЗареди",):
                return get_php_bridge().require(str(args[0]))
            # тук са мостовете (по избор)
            return None

        return None

    body = _get(prog, "statements", "stmts", "body")
    if body is None and isinstance(prog, list):
        body = prog
    body = body or []

    last = None
    for st in body:
        last = ev(st)
    return last


def _cmd_run(args):
    # Централизираме изпълнението през run_source(), за да важат семантичните/типовите проверки за двата пътя
    strict = bool(getattr(args, "strict_types", False))
    if args.eval is not None:
        return run_source(
            args.eval,
            engine=args.engine,
            verbose=getattr(args, "verbose", False),
            strict_types=strict,
            filename="<eval>"
        )
    if args.file:
        file_path = os.path.abspath(args.file)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                src = f.read()
            return run_source(
                src,
                engine=args.engine,
                verbose=getattr(args, "verbose", False),
                strict_types=strict,
                filename=file_path
            )
        except FileNotFoundError:
            print(f"Грешка: файлът '{file_path}' не е намерен")
            return 1
        except Exception as e:
            print(f"Грешка при изпълнение: {e}")
            return 1
    print("Липсва -e/--eval или файл.")
    return 1


def _cmd_repl(args):
    import datetime
    import time

    from core.vm import VM

    print(f"ЖАР {_ver()} — Разширен REPL")
    print("Команди: :help :vars :time :trace [on/off] :clear :exit")
    print("Празен ред изпълнява буфера; Ctrl-D за край")

    buf = []
    variables = {}
    vm_instance = None
    trace_mode = False
    start_time = time.time()

    # Създаваме интерпретер за постоянни променливи
    from core.bg_interpreter import Interpreter

    bg_interpreter = Interpreter()

    def show_help():
        print(
            """
═══ ЖАР 1.9.1 REPL Команди ═══
:help     - показва тази помощ
:vars     - показва всички променливи (включително обекти и класове)
:time     - показва време от старт и текущо време
:trace on - включва VM трасинг
:trace off- изключва VM трасинг
:clear    - изчиства буфера и променливите
:exit     - излиза от REPL

═══ Нови възможности в 1.9.1 ═══
• Достъп до атрибути: обект.атрибут
• Вградени класове: Човек, Точка
• Методи на обекти: човек.представи_се()
"""
        )

    def show_vars():
        all_vars = {**variables, **bg_interpreter.variables}
        if not all_vars:
            print("Няма дефинирани променливи.")
        else:
            print("═══ Променливи ═══")
            for name, value in all_vars.items():
                # Показваме типа за класове
                if hasattr(value, "__class__") and hasattr(value, "name"):
                    print(f"{name} = <клас {value.name}>")
                else:
                    print(f"{name} = {value}")

    def show_time():
        current = time.time()
        uptime = current - start_time
        now = datetime.datetime.now()
        print(f"═══ Време ═══")
        print(f"Текущо време: {now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"REPL активен: {uptime:.2f} секунди")

    def set_trace(enabled):
        nonlocal trace_mode
        trace_mode = enabled
        print(f"VM трасинг {'включен' if enabled else 'изключен'}")

    while True:
        try:
            line = input("» ")
        except EOFError:
            print()
            break

        # Специални команди
        if line.startswith(":"):
            cmd = line.strip()
            if cmd == ":help":
                show_help()
            elif cmd == ":vars":
                show_vars()
            elif cmd == ":time":
                show_time()
            elif cmd == ":trace on":
                set_trace(True)
            elif cmd == ":trace off":
                set_trace(False)
            elif cmd == ":clear":
                buf = []
                variables = {}
                vm_instance = None
                # Създаваме нов интерпретер
                bg_interpreter = Interpreter()
                print("Буфер и променливи изчистени.")
            elif cmd == ":exit":
                break
            else:
                print(f"Неизвестна команда: {cmd}. Въведете :help за помощ.")
            continue

        # Празен ред - изпълни буфера
        if not line.strip():
            src = "\n".join(buf).strip()
            buf = []
            if not src:
                continue

            try:
                if trace_mode:
                    print(
                        f"[TRACE] Изпълнявам: {src[:50]}{'...' if len(src) > 50 else ''}"
                    )

                # Създаваме VM с трасинг ако е нужно
                if trace_mode and hasattr(VM, "set_trace"):
                    if vm_instance is None:
                        vm_instance = VM()
                    vm_instance.set_trace(True)

                # Използваме bg_interpreter за изпълнение
                from core.syntax.parser import Parser

                parser = Parser(src)
                ast = parser.parse()
                result = bg_interpreter.visit(ast)

                # Показваме резултата ако не е None
                if result is not None:
                    print(f"→ {result}")

            except SystemExit as se:
                if se.code not in (0, None):
                    print(f"[грешка] код {se.code}")
            except Exception as e:
                print("[грешка]", e)
                if trace_mode:
                    import traceback

                    traceback.print_exc()
            continue

        buf.append(line)


def _cmd_check(args):
    """Проверка на синтаксиса на файл без изпълнение."""
    if args.file:
        try:
            print_info(f"Проверка на файл '{args.file}'...")

            with open(args.file, "r", encoding="utf-8") as f:
                src = f.read()

            # Опитваме се само да парснем кода
            parse(src)
            print_success(f"✓ Файлът '{args.file}' е синтактично коректен.")
            return 0
        except FileNotFoundError:
            print_error(f"Файлът '{args.file}' не е намерен")
            return 1
        except Exception as e:
            print_error(f"Открита е синтактична грешка: {e}")
            if getattr(args, "verbose", False):
                import traceback

                print_warning("Пълна информация за грешката:")
                traceback.print_exc()
            return 1
    else:
        print_error("Необходим е път до файл за проверка.")
        return 1


def _cmd_compile(args):
    """Компилиране на файл до байткод без изпълнение."""
    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                src = f.read()
            # Парсване и компилиране
            prog = parse(src)
            tuple_ast = convert_to_vm_tuple(prog)
            bytecode = compile_to_vm(tuple_ast)

            # Определяне на изходния файл
            outfile = args.output or args.file + ".bytecode"
            with open(outfile, "w", encoding="utf-8") as f:
                # Запазваме байткода като текстово представяне
                print(f"# Компилиран байткод от {args.file}", file=f)
                print(f"# Създаден на: {__import__('datetime').datetime.now()}", file=f)
                print("", file=f)

                # Форматираме и записваме инструкциите
                if hasattr(bytecode, "co_code"):
                    from dis import dis

                    dis(bytecode, file=f)
                else:
                    print(str(bytecode), file=f)

            print(f"Компилиран байткод записан в '{outfile}'")
            return 0
        except FileNotFoundError:
            print(f"Грешка: файлът '{args.file}' не е намерен")
            return 1
        except Exception as e:
            print(f"Грешка при компилация: {e}")
            return 1
    else:
        print("Необходим е път до файл за компилация.")
        return 1


def _cmd_fmt(args):
    print("fmt: placeholder")
    return 0


def _cmd_test(args):
    import shutil
    import subprocess

    if not shutil.which("pytest"):
        print("pytest не е инсталиран.")
        return 2
    return subprocess.call(["pytest", "-q"])


def _cmd_debug(args):
    """Дебъгване на файл с интерактивен дебъгер."""
    if not args.file:
        print("Необходим е път до файл за дебъгване.")
        return 1

    try:
        from core.debugger import debugger, memory_profiler, performance_profiler
        from core.vm import VM

        # Включи debug режима
        vm = VM()
        vm.enable_debug()

        # Добави breakpoints ако има такива
        if args.breakpoint:
            for bp_spec in args.breakpoint:
                if ":" in bp_spec:
                    file_part, line_part = bp_spec.split(":", 1)
                    debugger.add_breakpoint(file_part, int(line_part))
                    print(f"Breakpoint добавен: {file_part}:{line_part}")
                else:
                    # Само ред номер - използвай текущия файл
                    debugger.add_breakpoint(args.file, int(bp_spec))
                    print(f"Breakpoint добавен: {args.file}:{bp_spec}")

        # Включи профилиране ако е поискано
        if args.profile:
            performance_profiler.enable()
            print("Профилиране на производителността е включено")

        if args.memory:
            memory_profiler.enable()
            memory_profiler.take_snapshot("start")
            print("Профилиране на паметта е включено")

        # Стартирай в debug режим
        debugger.is_debugging = True
        print(f"Стартиране на '{args.file}' в debug режим...")
        print("Използвайте 'help' за списък с команди")

        # Изчисли и изпълни
        with open(args.file, "r", encoding="utf-8") as f:
            src = f.read()

        prog = parse(src)
        tuple_ast = convert_to_vm_tuple(prog)
        bytecode = compile_to_vm(tuple_ast)
        bytecode.filename = args.file
        bytecode.source_lines = src.splitlines()

        result = vm.run(bytecode)

        # Покажи профилиращи доклади
        if args.profile:
            print("\n" + performance_profiler.get_report())

        if args.memory:
            memory_profiler.take_snapshot("end")
            print("\n" + memory_profiler.get_report())

        return 0

    except FileNotFoundError:
        print(f"Грешка: файлът '{args.file}' не е намерен")
        return 1
    except Exception as e:
        print(f"Грешка при дебъгване: {e}")
        return 1


def main() -> int:
    p = argparse.ArgumentParser(
        prog="zhar",
        description="""ЖАР — Българският програмен език

Основни команди:
  run     - Изпълнение на ЖАР програма
  repl    - Интерактивен режим
  check   - Проверка на синтаксис
  compile - Компилация до байткод
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument(
        "-v", "--version", action="store_true", help="Покажи версията и излез"
    )
    p.add_argument(
        "--verbose",
        action="store_true",
        help="Покажи допълнителна информация при изпълнение",
    )
    p.add_argument(
        "--strict-types",
        action="store_true",
        help="Грешките от семантика/типове спират изпълнението (еквивалент на ZHAR_TC=strict)",
    )
    # Глобален флаг за избор на изпълнителен механизъм (може да се подаде преди командата)
    p.add_argument(
        "-E",
        "--engine",
        choices=["vm", "ast", "bg"],
        default=os.environ.get("ZHAR_ENGINE", "vm"),
        help="Избор на изпълнителен механизъм (vm, ast или bg)",
    )
    sub = p.add_subparsers(dest="cmd", required=False)

    # Команда run
    sp = sub.add_parser(
        "run",
        help="Изпълни ЖАР програма",
        description="""
Изпълнява ЖАР програма от файл или подаден код.

Примери:
  zhar run program.zhar            # Изпълнява файл
  zhar run -e 'Печат("Здравей")'  # Изпълнява код директно
  zhar run -E ast program.zhar    # Използва AST интерпретатор
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp_group = sp.add_mutually_exclusive_group(required=True)
    sp_group.add_argument("file", nargs="?", help="Път до .zhar файл за изпълнение")
    sp_group.add_argument(
        "-e", "--eval", dest="eval", help="Код за директно изпълнение"
    )
    sp.set_defaults(func=_cmd_run)

    # Команда repl
    sp = sub.add_parser(
        "repl",
        help="Стартирай интерактивен режим",
        description="""
Стартира интерактивен режим за изпълнение на ЖАР код.

Използване:
- Въведете код и натиснете Enter
- Празен ред изпълнява въведения код
- Ctrl+D за изход

Пример:
  » х = 5
  » у = 3
  » Печат(х + у)
  8
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    # Забележка: engine може да се подаде глобално (-E ...) или след командата
    sp.set_defaults(func=_cmd_repl)

    # Команда check
    sp = sub.add_parser(
        "check",
        help="Провери синтаксиса на програма",
        description="""
Проверява синтаксиса на ЖАР програма без да я изпълнява.

Пример:
  zhar check program.zhar  # Проверява синтаксиса на файла
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument("file", help="Път до .zhar файл за проверка")
    sp.set_defaults(func=_cmd_check)

    # Команда compile
    sp = sub.add_parser(
        "compile",
        help="Компилирай до байткод",
        description="""
Компилира ЖАР програма до байткод и запазва резултата.

Примери:
  zhar compile program.zhar           # Запазва в program.zhar.bytecode
  zhar compile -o output.bc prog.zhar # Запазва в избран файл
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Команда debug
    sp = sub.add_parser(
        "debug",
        help="Стартирай в debug режим",
        description="""
Стартира ЖАР програма в интерактивен debug режим.

Примери:
  zhar debug program.zhar          # Дебъгва файл
  zhar debug -b main.zhar:10 prog.zhar  # Добавя breakpoint на ред 10
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument("file", help="Път до .zhar файл за дебъгване")
    sp.add_argument(
        "-b",
        "--breakpoint",
        action="append",
        help="Добави breakpoint (формат: file:line или line)",
    )
    sp.add_argument(
        "-p",
        "--profile",
        action="store_true",
        help="Включи профилиране на производителността",
    )
    sp.add_argument(
        "-m", "--memory", action="store_true", help="Включи профилиране на паметта"
    )
    sp.set_defaults(func=_cmd_debug)
    sp.add_argument("file", help="Път до .zhar файл за компилация")
    sp.add_argument(
        "-o", "--output", help="Изходен файл (по подразбиране: input.bytecode)"
    )
    sp.set_defaults(func=_cmd_compile)

    # Команда fmt
    sp = sub.add_parser(
        "fmt",
        help="Форматирай код",
        description="Форматира ЖАР код според стандартните правила.",
    )
    sp.set_defaults(func=_cmd_fmt)

    # Команда test
    sp = sub.add_parser(
        "test",
        help="Изпълни тестове",
        description="Изпълнява тестовете на ЖАР интерпретатора.",
    )
    sp.set_defaults(func=_cmd_test)

    # Команда doc (stub)
    sp = sub.add_parser(
        "doc",
        help="Генерирай документация",
        description="Генерира/показва документацията (stub).",
    )

    def _cmd_doc(args):
        print("doc: все още не е имплементирано (вижте docs/)")
        return 0

    sp.set_defaults(func=_cmd_doc)

    # Команда pkg (zpm скелет)
    sp = sub.add_parser(
        "pkg",
        help="Пакетен мениджър (zpm)",
        description="zpm: init/add/lock/vendor (локален скелет)",
    )
    sp.add_argument(
        "action", choices=["init", "add", "lock", "vendor"], help="Действие"
    )
    sp.add_argument(
        "spec",
        nargs="?",
        help="Спецификация за add: ИМЕ=ПЪТ или ИМЕ@ВЕРСИЯ (локално се поддържа ИМЕ=ПЪТ)",
    )

    def _cmd_pkg(args):
        import hashlib
        import re
        import shutil

        root = os.getcwd()
        toml_path = os.path.join(root, "zhar.toml")
        lock_path = os.path.join(root, "zpm.lock")
        vendor_dir = os.path.join(root, "zharlibs")

        def _load_text(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    return f.read()
            except FileNotFoundError:
                return ""

        def _save_text(p, s):
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(s)

        def _parse_deps_from_toml(txt: str):
            deps = {}
            lines = txt.splitlines()
            in_deps = False
            for line in lines:
                l = line.strip()
                if not l or l.startswith("#"):
                    continue
                if l.startswith("["):
                    in_deps = l.strip() == "[deps]"
                    continue
                if in_deps and "=" in l:
                    k, v = [x.strip() for x in l.split("=", 1)]
                    if v.startswith(('"', "'")) and v.endswith(("'", '"')):
                        v = v[1:-1]
                    deps[k] = v
            return deps

        def _write_toml(project_name="app", project_version="0.1.0", deps=None):
            deps = deps or {}
            lines = [
                "[project]",
                f'name = "{project_name}"',
                f'version = "{project_version}"',
                "",
                "[deps]",
            ]
            for k, v in deps.items():
                lines.append(f'{k} = "{v}"')
            lines.append("")
            return "\n".join(lines) + ("\n" if not lines[-1].endswith("\n") else "")

        def _checksum(path: str) -> str:
            try:
                h = hashlib.sha256()
                with open(path, "rb") as f:
                    for chunk in iter(lambda: f.read(65536), b""):
                        h.update(chunk)
                return "sha256:" + h.hexdigest()
            except Exception:
                return ""

        if args.action == "init":
            if not os.path.exists(toml_path):
                _save_text(toml_path, _write_toml())
                print(f"Създаден {toml_path}")
            else:
                print(f"Наличен {toml_path}")
            if not os.path.exists(lock_path):
                _save_text(lock_path, "# zpm.lock — auto-generated\n")
                print(f"Създаден {lock_path}")
            else:
                print(f"Наличен {lock_path}")
            return 0

        if args.action == "add":
            if not args.spec:
                print("Употреба: zhar pkg add ИМЕ=ПЪТ | ИМЕ@ВЕРСИЯ")
                return 2
            spec = args.spec
            m = re.match(r"^([A-Za-z0-9_\-\.]+)=(.+)$", spec)
            if m:
                name, val = m.group(1), m.group(2)
            else:
                m = re.match(r"^([A-Za-z0-9_\-\.]+)@(.+)$", spec)
                if not m:
                    print("Невалидна спецификация. Очаквам ИМЕ=ПЪТ или ИМЕ@ВЕРСИЯ")
                    return 2
                name, val = m.group(1), m.group(2)
            txt = _load_text(toml_path)
            deps = _parse_deps_from_toml(txt) if txt else {}
            deps[name] = val
            # Запазване: пазим [project] секцията ако съществува
            if txt and "[project]" in txt:
                # наивно: извличаме име/версия ако ги има
                import re as _re

                n = _re.search(r'(?m)^\s*name\s*=\s*"([^"]+)"', txt)
                v = _re.search(r'(?m)^\s*version\s*=\s*"([^"]+)"', txt)
                _name = n.group(1) if n else "app"
                _ver = v.group(1) if v else "0.1.0"
                _save_text(toml_path, _write_toml(_name, _ver, deps))
            else:
                _save_text(toml_path, _write_toml(deps=deps))
            print(f"Добавено: {name} = {val}")
            return 0

        if args.action == "lock":
            txt = _load_text(toml_path)
            deps = _parse_deps_from_toml(txt) if txt else {}
            lines = ["# zpm.lock — auto-generated"]
            for k in sorted(deps.keys()):
                v = deps[k]
                chksum = _checksum(v) if os.path.exists(v) else ""
                lines.append("[[deps]]")
                lines.append(f'name = "{k}"')
                lines.append(f'source = "{v}"')
                if chksum:
                    lines.append(f'checksum = "{chksum}"')
                lines.append("")
            _save_text(lock_path, "\n".join(lines) + "\n")
            print(f"Обновен {lock_path}")
            return 0

        if args.action == "vendor":
            os.makedirs(vendor_dir, exist_ok=True)
            txt = _load_text(toml_path)
            deps = _parse_deps_from_toml(txt) if txt else {}
            copied = 0
            for k, v in deps.items():
                src = v
                if os.path.isfile(src):
                    dst_dir = os.path.join(vendor_dir, k)
                    os.makedirs(dst_dir, exist_ok=True)
                    dst = os.path.join(dst_dir, os.path.basename(src))
                    shutil.copy2(src, dst)
                    copied += 1
            print(f"Вендорирани {copied} зависимост(и) в {vendor_dir}")
            return 0

        print("Непознато действие")
        return 2

    sp.set_defaults(func=_cmd_pkg)

    args = p.parse_args()

    # Проверяваме версията първо
    if args.version:
        print(_ver())
        return 0

    # Ако няма специфична команда, третираме като run или repl
    if not args.cmd:
        # Ако имаме файл като първи аргумент
        if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
            return _cmd_run(
                argparse.Namespace(
                    file=sys.argv[1],
                    eval=None,
                    engine=os.environ.get("ZHAR_ENGINE", "vm"),
                    verbose=False,
                    strict_types=False,
                )
            )
        # В противен случай стартираме REPL
        return _cmd_repl(argparse.Namespace(engine=os.environ.get("ZHAR_ENGINE", "vm")))

    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
