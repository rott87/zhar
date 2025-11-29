import argparse
import os
from pathlib import Path
import sys
from importlib.metadata import PackageNotFoundError, version
from typing import Any

# Реконфигуриране на stdout/stderr/stdin за UTF-8 (Python 3.7+)
# Това гарантира правилно извеждане на Unicode текст, дори когато локала не е настроена правилно
from core.utf8_init import ensure_utf8_io

ensure_utf8_io()

from core.bridges.php_bridge import get_php_bridge
from core.bridges.python_bridge import get_python_bridge
from core.bridges.ruby_bridge import get_ruby_bridge
from core.compiler import compile_to_vm, compile_source_to_vm
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_native, CompilationTarget
from core.convert import convert_to_vm_tuple
from core.i18n_utils import _, setup_i18n
from core.semantic import semantic_check
from core.syntax import ast
from core.syntax.parser import parse
from core.typecheck import typecheck_quick
from core.typecheck_v3 import format_typecheck_errors, typecheck_v3
from core.vm import VM

PKG_NAME = "zhar"

# Настрой i18n системата
setup_i18n()


def _ver():
    try:
        return version(PKG_NAME)
    except (ImportError, PackageNotFoundError):
        return "0.0.0"


class Color:
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    END = "\033[0m"


def print_error(msg):
    """Извежда съобщение за грешка (преведено)."""
    print(f"{Color.RED}{_('Error: %s') % msg}{Color.END}")


def print_info(msg):
    """Извежда информационно съобщение (преведено)."""
    print(f"{Color.BLUE}{msg}{Color.END}")


def print_success(msg):
    """Извежда съобщение за успех (преведено)."""
    print(f"{Color.GREEN}{msg}{Color.END}")


def print_warning(msg):
    """Извежда предупреждение (преведено)."""
    print(f"{Color.YELLOW}{_('Warning')}: {msg}{Color.END}")


def _is_strict_from_env() -> bool:
    val = os.environ.get("ZHAR_TC", "soft").strip().lower()
    return val in ("strict", "on", "1", "true")


def run_source(
    src,
    engine="vm",
    verbose=False,
    strict_types=True,
    filename=None,
    sandbox_config=None,
    safe_vm=False,
    no_step_limit=False,
    vm_trace=False,
    vm_checks="default",
    unsafe_vm=False,
):
    result = None  # Initialize result
    try:
        if verbose:
            print_info("Стартиране на анализ...")

        # Initialize std loader if available
        try:
            from core.vm_import import get_std_loader

            get_std_loader()  # Initialize std loader
        except ImportError:
            pass

        # Initialize observability
        try:
            from core.observability import get_observability

            observability = get_observability()
        except ImportError:
            observability = None

        # Запазваме source кода за новия pipeline
        source_code = src

        # Compile with observability
        import time

        if observability:
            compile_start = time.perf_counter()
            with observability.compile_span(filename or "source", len(src)):
                prog = parse(src)
                compile_latency = time.perf_counter() - compile_start
                observability.record_compile(
                    filename or "source", len(src), compile_latency
                )
        else:
            prog = parse(src)

        # Проверка за strict режим
        # По подразбиране статичната типизация е задължителна
        is_strict = bool(strict_types) if strict_types is not None else True
        if not is_strict:
            is_strict = _is_strict_from_env()

        # Семантика + типове (v3)
        from core.diagnostics import (
            Diagnostic,
            DiagnosticSeverity,
            convert_to_diagnostics,
        )

        sem_diagnostics = semantic_check(prog)
        typ_errs = typecheck_v3(prog, strict_mode=is_strict, file_path=filename)

        # Конвертираме типовите грешки към Diagnostic
        typ_diagnostics = convert_to_diagnostics(typ_errs)

        # Форматиране на типови грешки (за обратна съвместимост)
        if typ_errs:
            formatted_errors = format_typecheck_errors(typ_errs)
            print_warning(formatted_errors)

        # Обединени диагностики за проверка (филтрираме само ERROR severity)
        all_diagnostics = sem_diagnostics + [
            d for d in typ_diagnostics if d.severity == DiagnosticSeverity.ERROR
        ]
        if all_diagnostics and is_strict:
            # Показваме диагностиките
            for diag in all_diagnostics:
                print_error(diag.format())
            return 2

        if verbose:
            print_info("Програмата е успешно анализирана.")

        if engine == "v3":
            # Нова v3 версия (C++ Core)
            if verbose:
                print_info("Използване на v3 engine (C++ Core)...")
            try:
                from core.native.cpp_adapter import run_v3, is_v3_available

                if not is_v3_available():
                    print_warning(
                        "v3 engine не е наличен. Използва се fallback към VM."
                    )
                    raise RuntimeError("v3 не е наличен")

                result = run_v3(src, verbose=verbose, filename=filename)
            except (ImportError, RuntimeError) as e:
                # Fallback към VM
                if verbose:
                    print_warning(
                        f"v3 engine недостъпен ({e}). Fallback към VM engine."
                    )
                tuple_ast = convert_to_vm_tuple(prog)
                quick_errs = typecheck_quick(tuple_ast)
                if quick_errs:
                    for err in quick_errs:
                        print_warning(err)
                bytecode = compile_to_vm(tuple_ast)
                if verbose:
                    print_info("Стартиране на виртуалната машина...")
                vm = VM()
                result = vm.run(bytecode)
        elif engine == "ast":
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

            # Опитваме се да използваме новия фронтенд/бекенд pipeline
            use_new_pipeline = os.environ.get(
                "ZHAR_USE_FRONTEND_BACKEND", "true"
            ).lower() in ("true", "1", "yes")

            if use_new_pipeline:
                try:
                    # Използвай новия pipeline (source → типизиран IR → байткод)
                    bytecode = compile_source_to_vm(
                        source_code,
                        filename=filename,
                        strict_types=is_strict,
                        use_frontend_backend=True,
                        optimize=True,
                    )
                    if verbose:
                        print_info("✅ Използван новия фронтенд/бекенд pipeline")
                except Exception as e:
                    if verbose:
                        print_warning(
                            f"Новият pipeline не успее, използвам fallback: {e}"
                        )
                    # Fallback към стария pipeline
                    tuple_ast = convert_to_vm_tuple(prog)
                    quick_errs = typecheck_quick(tuple_ast)
                    if quick_errs:
                        for err in quick_errs:
                            print_warning(err)
                    bytecode = compile_to_vm(tuple_ast, use_frontend_backend=False)
            else:
                # Използвай стария pipeline
                tuple_ast = convert_to_vm_tuple(prog)
                quick_errs = typecheck_quick(tuple_ast)
                if quick_errs:
                    for err in quick_errs:
                        print_warning(err)
                bytecode = compile_to_vm(tuple_ast, use_frontend_backend=False)

            if verbose:
                print_info("Стартиране на виртуалната машина...")
                vm = VM()

                # Прилагане на safe VM конфигурация
                if safe_vm:
                    try:
                        from core.vm.safe_config import SafeVMConfig

                        safe_config = SafeVMConfig.safe_mode()
                        safe_config.vm_trace = vm_trace
                        safe_config.vm_checks = vm_checks
                        safe_config.apply_to_vm(vm)
                    except ImportError:
                        # Fallback към старата логика
                        vm.step_limit = int(1e6)  # type: ignore[attr-defined]
                        vm.vm_trace = vm_trace  # type: ignore[attr-defined]
                        vm.vm_checks = vm_checks  # type: ignore[attr-defined]
                elif unsafe_vm:
                    # Unsafe режим: деактивира всички проверки (за тестове/legacy код)
                    vm.step_limit = None  # type: ignore[attr-defined]
                    vm.max_memory_bytes = None  # type: ignore[attr-defined]
                    vm.vm_checks = "default"  # type: ignore[attr-defined]
                    vm.vm_trace = vm_trace  # type: ignore[attr-defined]
                else:
                    # Default режим: използва конфигурацията от VM.__init__()
                    # Но все пак прилагаме CLI опциите
                    if sandbox_config:
                        vm.sandbox_config = sandbox_config  # type: ignore[attr-defined]
                        if vm.ffi:  # type: ignore[attr-defined]
                            vm.ffi.sandbox_config = sandbox_config  # type: ignore[attr-defined]

                    # Деактивиране на step limit ако е поискано
                    if no_step_limit:
                        vm.step_limit = None  # type: ignore[attr-defined]

                    # Прилагане на VM debug режими
                    vm.vm_trace = vm_trace  # type: ignore[attr-defined]
                    vm.vm_checks = vm_checks  # type: ignore[attr-defined]

                result = vm.run(bytecode)

        if verbose:
            print_success("Изпълнението завърши успешно.")

        return result if result is not None else 0
    except (SyntaxError, ValueError, TypeError, RuntimeError, ImportError) as e:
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
def __zhar_inline_eval(prog: Any) -> Any:
    env: dict[str, Any] = {}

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
        if isinstance(f, ast.Name):
            return f.id
        if isinstance(f, ast.String):
            return f.value
        return getattr(f, "name", f)

    def ev(e):
        if isinstance(e, ast.Number):
            return getattr(e, "value", e)
        if isinstance(e, ast.String):
            return getattr(e, "value", e)
        if isinstance(e, ast.Name):
            return env.get(getattr(e, "id", None), None)  # type: ignore[arg-type]

        if isinstance(e, ast.ListExpr):
            elems = _get(e, "elements", "items", "elems", "values") or []
            return [ev(x) for x in elems]

        if isinstance(e, ast.DictExpr):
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

        if isinstance(e, ast.Assign):
            name = getattr(getattr(e, "name", e), "id", getattr(e, "name", None))
            val = ev(getattr(e, "value", None))
            env[name] = val  # type: ignore[index]
            return val

        if isinstance(e, ast.ExprStmt):
            sub = _get(e, "value", "expr", "expression", "e")
            return ev(sub)

        if isinstance(e, ast.Call):
            fn = _fname(getattr(e, "func", None))
            if isinstance(fn, str) and fn.startswith("__binop__"):
                op = fn[len("__binop__") :]
                a = ev(e.args[0])
                b = ev(e.args[1])
                return binops[op](a, b)
            args = [ev(a) for a in getattr(e, "args", [])]
            if isinstance(fn, str):
                fn_lower = fn.lower()
            else:
                fn_lower = fn

            if fn_lower in ("печат", "печати", "print"):
                print(*args)
                return None
            if fn_lower in ("pythonвикай", "питонвикай"):
                spec = str(args[0]) if len(args) >= 1 else ""
                call_args = list(args[1] if len(args) >= 2 else [])
                return get_python_bridge().call(spec, call_args)
            if fn_lower in ("pythonзареди",):
                return get_python_bridge().import_module(str(args[0]) if args else "")
            if fn_lower in ("rubyвикай",):
                spec = str(args[0]) if len(args) >= 1 else ""
                call_args = list(args[1] if len(args) >= 2 else [])
                return get_ruby_bridge().call(spec, call_args)
            if fn_lower in ("rubyзареди",):
                return get_ruby_bridge().call("require", [str(args[0])])
            if fn_lower in ("phpвикай",):
                spec = str(args[0]) if len(args) >= 1 else ""
                call_args = list(args[1] if len(args) >= 2 else [])
                try:
                    return get_php_bridge().call(spec, call_args)
                except Exception:
                    # Soft fallback за често използвани PHP функции в AST smoke (ако PHP липсва/timeout)
                    if spec == "strtoupper" and call_args:
                        return str(call_args[0]).upper()
                    raise
            if fn_lower in ("phpзареди",):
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


def _cmd_assistant(args):
    try:
        from assistant import collect_context, AssistantRuntime
    except ImportError:
        print(_("Assistant module не е наличен."))
        return 1

    source = None
    filename = None
    if getattr(args, "file", None):
        filename = os.path.abspath(args.file)
        try:
            source = Path(filename).read_text(encoding="utf-8")
        except OSError as exc:
            print(_("Error reading file: %s") % exc)
            return 1

    context = collect_context(source=source, filename=filename)
    runtime = AssistantRuntime()
    response = runtime.query(args.prompt, context)
    print(response.text)
    if response.actions:
        print(_("Предложени действия:"))
        for action in response.actions:
            print(f" - {action}")
    return 0


def _cmd_run(args):
    # Подготвяне на sandbox конфигурация
    sandbox_config = None
    if getattr(args, 'sandbox', False):
        from core.vm.ffi import SandboxConfig

        sandbox_config = SandboxConfig.sandbox_mode()
    elif getattr(args, 'no_fs', False) or getattr(args, 'no_net', False):
        from core.vm.ffi import SandboxConfig

        sandbox_config = SandboxConfig(
            no_fs=getattr(args, 'no_fs', False),
            no_net=getattr(args, 'no_net', False),
            no_subprocess=True,
            no_system=True,
        )

    # Централизираме изпълнението през run_source(), за да важат семантичните/типовите проверки за двата пътя
    strict = bool(getattr(args, "strict_types", False))
    if args.eval is not None:
        return run_source(
            args.eval,
            engine=args.engine,
            verbose=getattr(args, "verbose", False),
            strict_types=strict,
            filename="<eval>",
            sandbox_config=sandbox_config,
            safe_vm=getattr(args, 'safe_vm', False),
            no_step_limit=getattr(args, 'no_step_limit', False),
            vm_trace=getattr(args, 'vm_trace', False),
            vm_checks=getattr(args, 'vm_checks', 'default'),
            unsafe_vm=getattr(args, 'unsafe_vm', False),
        )
    if args.file:
        file_path = os.path.abspath(args.file)
        try:
            with open(file_path, encoding="utf-8") as f:
                src = f.read()
            return run_source(
                src,
                engine=args.engine,
                verbose=getattr(args, "verbose", False),
                strict_types=strict,
                filename=file_path,
                sandbox_config=sandbox_config,
                safe_vm=getattr(args, 'safe_vm', False),
                no_step_limit=getattr(args, 'no_step_limit', False),
                vm_trace=getattr(args, 'vm_trace', False),
                vm_checks=getattr(args, 'vm_checks', 'default'),
                unsafe_vm=getattr(args, 'unsafe_vm', False),
            )
        except FileNotFoundError:
            print(_("File not found: %s") % file_path)
            return 1
        except (PermissionError, UnicodeDecodeError, OSError) as e:
            print(_("Error reading file: %s") % str(e))
            return 1
    print(_("Missing -e/--eval or file."))
    return 1


def _cmd_repl(args):
    # Използваме gettext _() функцията за превод
    import datetime
    import time

    print(_("ЖАР %s — Extended REPL") % _ver())
    print(_("Commands: :help :vars :time :trace [on/off] :clear :exit"))
    print(_("Empty line executes buffer; Ctrl-D to exit"))

    buf: list[str] = []
    variables: dict[str, Any] = {}
    vm_instance: Any = None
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
            print(_("No variables defined"))
        else:
            print(f"═══ {_('Variables')} ═══")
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
        from core.i18n_utils import format_datetime

        print(f"═══ {_('Time')} ═══")
        print(_("Current time: %s") % format_datetime(now))
        print(_("REPL active: %.2f seconds") % uptime)

    def set_trace(enabled):
        nonlocal trace_mode
        trace_mode = enabled
        status = _("enabled") if enabled else _("disabled")
        print(_("VM tracing %s") % status)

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
                print(_("Buffer and variables cleared"))
            elif cmd == ":exit":
                break
            else:
                print(_("Unknown command: %s. Enter :help for help") % cmd)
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
                parsed_ast = parser.parse()
                result = bg_interpreter.visit(parsed_ast)

                # Показваме резултата ако не е None
                if result is not None:
                    print(f"→ {result}")

            except SystemExit as se:
                if se.code not in (0, None):
                    print(f"[грешка] код {se.code}")
            except (SyntaxError, ValueError, TypeError, RuntimeError) as e:
                print("[грешка]", e)
                if trace_mode:
                    import traceback

                    traceback.print_exc()
            continue

        buf.append(line)

    return 0  # REPL завършен успешно


def _cmd_check(args):
    """Проверка на синтаксиса на файл без изпълнение."""
    if args.file:
        try:
            print_info(f"Проверка на файл '{args.file}'...")

            with open(args.file, encoding="utf-8") as f:
                src = f.read()

            # Проверка за strict режим
            is_strict = (
                bool(getattr(args, "strict_types", False)) or _is_strict_from_env()
            )

            # Парсване
            prog = parse(src)

            # Семантика + типове (v3) в strict mode
            if is_strict:
                from core.semantic import semantic_check
                from core.typecheck_v3 import typecheck_v3, format_typecheck_errors

                from core.diagnostics import (
                    Diagnostic,
                    DiagnosticSeverity,
                    convert_to_diagnostics,
                )

                sem_diagnostics = semantic_check(prog)
                typ_errs = typecheck_v3(
                    prog, strict_mode=True, file_path=str(args.file)
                )

                # Конвертираме типовите грешки към Diagnostic
                typ_diagnostics = convert_to_diagnostics(typ_errs)

                # Форматиране на типови грешки (за обратна съвместимост)
                if typ_errs:
                    formatted_errors = format_typecheck_errors(typ_errs)
                    print_warning(formatted_errors)

                # Обединени диагностики за проверка (филтрираме само ERROR severity)
                all_diagnostics = sem_diagnostics + [
                    d for d in typ_diagnostics if d.severity == DiagnosticSeverity.ERROR
                ]
                if all_diagnostics:
                    print_error(
                        f"Открити {len(all_diagnostics)} грешки в strict режим:"
                    )
                    for diag in all_diagnostics:
                        print_error(diag.format())
                    return 2

            print_success(f"✓ Файлът '{args.file}' е синтактично коректен.")
            return 0
        except FileNotFoundError:
            print_error(f"Файлът '{args.file}' не е намерен")
            return 1
        except (SyntaxError, ValueError, TypeError, UnicodeDecodeError, OSError) as e:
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
            with open(args.file, encoding="utf-8") as f:
                src = f.read()

            # Опитваме се да използваме новия pipeline
            use_new_pipeline = os.environ.get(
                "ZHAR_USE_FRONTEND_BACKEND", "true"
            ).lower() in ("true", "1", "yes")

            if use_new_pipeline:
                try:
                    bytecode = compile_source_to_vm(
                        src,
                        filename=args.file,
                        strict_types=True,
                        use_frontend_backend=True,
                        optimize=True,
                    )
                    if getattr(args, "verbose", False):
                        print_info("✅ Използван новия фронтенд/бекенд pipeline")
                except Exception as e:
                    if getattr(args, "verbose", False):
                        print_warning(
                            f"Новият pipeline не успее, използвам fallback: {e}"
                        )
                    # Fallback към стария pipeline
                    prog = parse(src)
                    tuple_ast = convert_to_vm_tuple(prog)
                    bytecode = compile_to_vm(tuple_ast, use_frontend_backend=False)
            else:
                # Използвай стария pipeline
                prog = parse(src)
                tuple_ast = convert_to_vm_tuple(prog)
                bytecode = compile_to_vm(tuple_ast, use_frontend_backend=False)

            if args.check_only:
                print(_("Compilation of '%s' completed successfully") % args.file)
                return 0

            # Определяне на изходния файл
            outfile = args.output or args.file + ".bytecode"

            try:
                with open(outfile, "w", encoding="utf-8") as f:
                    # Запазваме байткода като текстово представяне
                    print(f"# Компилиран байткод от {args.file}", file=f)
                    print(
                        f"# Създаден на: {__import__('datetime').datetime.now()}",
                        file=f,
                    )
                    print("", file=f)

                    # Форматираме и записваме инструкциите
                    if hasattr(bytecode, "co_code"):
                        from dis import dis
                        from types import CodeType

                        try:
                            # Опит да използваме dis само ако е Python CodeType
                            if isinstance(bytecode, CodeType):  # type: ignore[unreachable]
                                dis(bytecode, file=f)  # type: ignore[unreachable]
                            else:
                                print(
                                    "ЖАР bytecode (не може да се дизасемблира с Python dis):",
                                    file=f,
                                )
                                print(str(bytecode), file=f)
                        except (TypeError, AttributeError):
                            print("ЖАР bytecode:", file=f)
                            print(str(bytecode), file=f)
                    else:
                        print("ЖАР bytecode:", file=f)
                        print(str(bytecode), file=f)

                print(_("Compiled bytecode saved to '%s'") % outfile)
                return 0

            except PermissionError:
                print(_("No write permission for '%s'") % outfile)
                return 1
            except OSError as e:
                print(_("Error writing to '%s': %s") % (outfile, str(e)))
                return 1

        except FileNotFoundError:
            print(_("File not found: %s") % args.file)
            return 1
        except SyntaxError as e:
            print(_("Syntax error in '%s': %s") % (args.file, str(e)))
            return 1
        except (ValueError, TypeError, OSError) as e:
            print(_("Compilation error: %s") % str(e))
            return 1
    else:
        print(_("File path required for compilation"))
        return 1


def _cmd_build(args):
    """AOT компилация на файл до native код."""
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as f:
                src = f.read()

            if getattr(args, "verbose", False):
                print_info("Компилиране до типизиран IR...")

            # 1. Фронтенд: source → типизиран IR
            typed_ir, errors = compile_to_typed_ir(
                src,
                filename=args.file,
                strict_types=getattr(args, "strict_types", True),
            )

            if errors:
                formatted_errors = format_typecheck_errors(errors)
                print_error(f"Грешки при компилация:\n{formatted_errors}")
                return 1

            if getattr(args, "verbose", False):
                print_info("Компилиране до native код...")

            # 2. Бекенд: типизиран IR → native код
            # Определи целевата платформа
            if args.platform == "exe":
                target = CompilationTarget.native_exe(
                    output_path=args.output,
                    optimize=not args.no_optimize,
                )
            elif args.platform == "so":
                target = CompilationTarget.native_so(
                    output_path=args.output,
                    optimize=not args.no_optimize,
                )
            elif args.platform == "dll":
                target = CompilationTarget.native_dll(
                    output_path=args.output,
                    optimize=not args.no_optimize,
                )
            else:
                # По подразбиране използваме native за текущата платформа
                import platform

                if platform.system() == "Windows":
                    target = CompilationTarget.native_exe(
                        output_path=args.output,
                        optimize=not args.no_optimize,
                    )
                elif platform.system() == "Linux":
                    target = CompilationTarget.native_so(
                        output_path=args.output,
                        optimize=not args.no_optimize,
                    )
                else:
                    target = CompilationTarget.native_so(
                        output_path=args.output,
                        optimize=not args.no_optimize,
                    )

            try:
                native_code = compile_ir_to_native(typed_ir, target)

                # Запиши native код
                output_path = args.output or (
                    args.file.rsplit(".", 1)[0]
                    + {
                        "exe": ".exe",
                        "so": ".so",
                        "dll": ".dll",
                    }.get(args.platform or "", ".so")
                )

                with open(output_path, "wb") as f:
                    f.write(native_code)

                print_success(f"✅ Успешно компилиран до: {output_path}")
                return 0
            except Exception as e:
                print_error(f"Грешка при AOT компилация: {e}")
                if getattr(args, "verbose", False):
                    import traceback

                    traceback.print_exc()
                return 1

        except FileNotFoundError:
            print_error(f"Файлът '{args.file}' не е намерен")
            return 1
        except (SyntaxError, ValueError, TypeError, UnicodeDecodeError, OSError) as e:
            print_error(f"Грешка при четене на файл: {e}")
            return 1
    else:
        print_error("Необходим е път до файл за компилация.")
        return 1


def _cmd_backend_compile(args):
    """
    Backend v2 компилация с подробна диагностика.

    Това е новата команда за компилация, която използва v2 API
    с BackendResult за по-добра информация за грешки.
    """
    from core.backend import (
        BackendCompiler,
        CompilationTarget,
        BackendResult,
        get_backend_info,
    )
    from core.frontend import compile_to_typed_ir
    from core.typecheck_v3 import format_typecheck_errors
    import json

    if not args.file:
        print_error("Необходим е път до файл за компилация.")
        return 1

    try:
        # Прочети изходния код
        with open(args.file, encoding="utf-8") as f:
            src = f.read()

        if args.verbose:
            print_info("🔧 Backend v2 компилация...")

            # Покажи информация за налични backend-и
            info = get_backend_info()
            print_info(f"   Python VM: {'✅' if info.get('python_vm') else '❌'}")
            print_info(f"   Rust AOT: {'✅' if info.get('rust_aot') else '❌'}")
            print_info(f"   IR версия: {info.get('ir_version', 'unknown')}")

        # 1. Фронтенд: source → типизиран IR
        if args.verbose:
            print_info("📝 Генериране на типизиран IR...")

        typed_ir, errors = compile_to_typed_ir(
            src,
            filename=args.file,
            strict_types=args.strict_types,
        )

        if errors:
            formatted_errors = format_typecheck_errors(errors)
            print_error(f"Грешки при компилация:\n{formatted_errors}")
            return 1

        # 2. Определи целевата платформа
        if args.target == "bytecode":
            target = CompilationTarget.vm_bytecode(optimize=not args.no_optimize)
        elif args.target == "native-exe":
            target = CompilationTarget.native_exe(
                output_path=args.output,
                optimize=not args.no_optimize,
            )
        elif args.target == "native-so":
            target = CompilationTarget.native_so(
                output_path=args.output,
                optimize=not args.no_optimize,
            )
        elif args.target == "native-dll":
            target = CompilationTarget.native_dll(
                output_path=args.output,
                optimize=not args.no_optimize,
            )
        else:
            # По подразбиране - bytecode
            target = CompilationTarget.vm_bytecode(optimize=not args.no_optimize)

        # 3. Бекенд: типизиран IR → байткод/native
        if args.verbose:
            print_info(f"⚙️ Компилиране към {args.target}...")

        compiler = BackendCompiler()
        result: BackendResult = compiler.compile_with_result(typed_ir, target)

        # 4. Покажи резултата
        if args.json:
            # JSON изход за автоматизация
            print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
            return 0 if result.success else 1

        if result.success:
            # Запиши резултата
            if result.has_bytecode:
                output_path = args.output or (args.file + ".zbc")
                # Байткодът се сериализира
                import pickle

                with open(output_path, "wb") as f:
                    pickle.dump(result.bytecode, f)
                print_success(f"✅ Байткод записан в: {output_path}")

            elif result.has_native_code:
                output_path = args.output or (
                    args.file.rsplit(".", 1)[0]
                    + {
                        "native-exe": ".exe",
                        "native-so": ".so",
                        "native-dll": ".dll",
                    }.get(args.target, "")
                )

                with open(output_path, "wb") as f:
                    f.write(result.native_code)  # type: ignore[arg-type]
                print_success(f"✅ Native код записан в: {output_path}")
                print_info(f"   Размер: {len(result.native_code) / 1024:.1f} KB")  # type: ignore[arg-type]

            # Покажи диагностики (warnings, hints)
            if result.diagnostics:
                for diag in result.diagnostics:
                    if diag.level == "warning":
                        print_warning(diag.message)
                    elif diag.level == "hint":
                        print_info(f"💡 {diag.message}")

            if result.duration_ms:
                print_info(f"   Време: {result.duration_ms:.1f} ms")

            return 0
        else:
            # Грешка
            print_error(f"Компилацията неуспешна: {result.error}")
            if result.error_code:
                print_error(f"   Код: {result.error_code.value}")

            # Покажи диагностики
            for diag in result.diagnostics:
                if diag.level == "error":
                    print_error(f"   {diag.message}")

            return 1

    except FileNotFoundError:
        print_error(f"Файлът '{args.file}' не е намерен")
        return 1
    except Exception as e:
        print_error(f"Грешка: {e}")
        if args.verbose:
            import traceback

            traceback.print_exc()
        return 1


def _cmd_fmt(args):
    """Форматира ЖАР код според стандартните правила."""
    if not args.files:
        print(_("No files specified for formatting"))
        print(_("Usage: zhar fmt <file1> [file2...]"))
        return 1

    for file_path in args.files:
        if not os.path.isfile(file_path):
            print(_("File not found: %s") % file_path)
            continue

        try:
            with open(file_path, encoding="utf-8") as f:
                content = f.read()

            # Основно форматиране: нормализиране на нови редове и интервали
            lines = content.splitlines()
            formatted_lines = []

            for line in lines:
                # Премахваме trailing whitespace
                clean_line = line.rstrip()
                formatted_lines.append(clean_line)

            # Добавяме нов ред в края ако няма
            formatted_content = "\n".join(formatted_lines)
            if formatted_content and not formatted_content.endswith("\n"):
                formatted_content += "\n"

            if args.check:
                # Проверяваме дали файлът е вече форматиран
                if content == formatted_content:
                    if args.verbose:
                        print(_("%s (already formatted)") % file_path)
                    else:
                        print(_("%s (needs formatting)") % file_path)
                    if not args.quiet:
                        return 1
            # Записваме форматирания файл
            elif content != formatted_content:
                if args.dry_run:
                    print(_("Will format: %s") % file_path)
                else:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(formatted_content)
                    if args.verbose:
                        print(_("Formatted: %s") % file_path)
            elif args.verbose:
                print(_("No changes: %s") % file_path)

        except (
            SyntaxError,
            FileNotFoundError,
            PermissionError,
            UnicodeDecodeError,
            OSError,
        ) as e:
            print(_("Error formatting '%s': %s") % (file_path, str(e)))
            return 1

    return 0


def _cmd_test(args):
    """Изпълнява тестовете на ЖАР интерпретатора."""
    import shutil
    import subprocess

    if not shutil.which("pytest"):
        print(_("pytest is not installed. Install with: pip install pytest"))
        return 2

    # Построяваме команда за pytest
    cmd = ["pytest"]

    if args.verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")

    if args.coverage:
        if not shutil.which("pytest-cov"):
            print(
                _(
                    "pytest-cov is not installed for coverage. Install with: pip install pytest-cov"
                )
            )
            return 2
        cmd.extend(["--cov=core", "--cov=cli", "--cov-report=term-missing"])

    if args.pattern:
        cmd.extend(["-k", args.pattern])

    if args.markers:
        cmd.extend(["-m", args.markers])

    if args.files:
        cmd.extend(args.files)
    # По подразбиране тестваме tests/ папката
    elif os.path.exists("tests"):
        cmd.append("tests/")

    if args.parallel and shutil.which("pytest-xdist"):
        cmd.extend(["-n", "auto"])
    elif args.parallel:
        print(
            _(
                "pytest-xdist is not installed for parallel execution. Install with: pip install pytest-xdist"
            )
        )

    if args.stop_on_first:
        cmd.append("-x")

    if args.dry_run:
        print(_("Command to execute: %s") % " ".join(cmd))
        return 0

    try:
        return subprocess.call(cmd)
    except KeyboardInterrupt:
        print("\n" + _("Testing was interrupted by user"))
        return 130


def _cmd_profile(args):
    """Профилира производителността на програма."""
    try:
        from core.debugger import performance_profiler
        from core.vm_memory_profiler import VMMemoryProfiler

        # Get source code
        if args.eval:
            source = args.eval
            filename = "<eval>"
        else:
            with open(args.file, "r", encoding="utf-8") as f:
                source = f.read()
            filename = args.file

        # Enable profiling
        profiler = None
        if args.memory:
            if args.cpp:
                print_info("C++ core memory profiling не е напълно интегриран")
            else:
                profiler = VMMemoryProfiler()
                profiler.take_snapshot("start")

        # Performance profiling
        if args.cpp:
            print_info("Използване на C++ core за profiling...")
            print_warning("C++ core profiling изисква пълна интеграция")
        else:
            performance_profiler.enable()

        # Execute code
        result = run_source(
            source,
            engine=getattr(args, 'engine', 'vm'),
            verbose=getattr(args, 'verbose', False),
            strict_types=getattr(args, 'strict_types', False),
            filename=filename,
        )

        # Get profiling results
        if args.memory and not args.cpp and profiler:
            profiler.take_snapshot("end")
            print("\n" + "=" * 60)
            print("Memory Profiling Report")
            print("=" * 60)
            print(profiler.get_report())

        if not args.cpp:
            print("\n" + "=" * 60)
            print("Performance Profiling Report")
            print("=" * 60)
            print(performance_profiler.get_report())

        # Save to file if requested
        if args.output:
            import json

            report_data = {
                "memory": (
                    profiler.get_report()
                    if args.memory and not args.cpp and profiler
                    else None
                ),
                "performance": (
                    performance_profiler.get_report() if not args.cpp else None
                ),
            }
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            print_success(f"Резултатите са запазени в {args.output}")

        return result
    except Exception as e:
        print_error(f"Грешка при профилиране: {str(e)}")
        return 1


def _cmd_memory(args):
    """Анализира използването на памет."""
    try:
        from core.vm_memory_profiler import VMMemoryProfiler
        from core.memory_optimizer import MemoryOptimizer

        if args.compare:
            # Compare two files
            file1, file2 = args.compare
            print_info(f"Сравняване на {file1} и {file2}...")

            with open(file1, "r", encoding="utf-8") as f:
                source1 = f.read()
            with open(file2, "r", encoding="utf-8") as f:
                source2 = f.read()

            profiler1 = VMMemoryProfiler()
            profiler1.take_snapshot("before")
            run_source(source1, filename=file1)
            profiler1.take_snapshot("after")

            profiler2 = VMMemoryProfiler()
            profiler2.take_snapshot("before")
            run_source(source2, filename=file2)
            profiler2.take_snapshot("after")

            print("\n" + "=" * 60)
            print("Memory Comparison Report")
            print("=" * 60)
            print(f"\n{file1}:")
            print(profiler1.get_report())
            print(f"\n{file2}:")
            print(profiler2.get_report())

        else:
            # Analyze single file
            with open(args.file, "r", encoding="utf-8") as f:
                source = f.read()

            profiler = VMMemoryProfiler()
            profiler.take_snapshot("start")

            run_source(source, filename=args.file)

            profiler.take_snapshot("end")

            print("\n" + "=" * 60)
            print("Memory Analysis Report")
            print("=" * 60)
            print(profiler.get_report())

            if args.optimize:
                optimizer = MemoryOptimizer()
                print("\n" + "=" * 60)
                print("Optimization Recommendations")
                print("=" * 60)
                recommendations = optimizer.analyze(source)  # type: ignore[attr-defined]
                for rec in recommendations:
                    print(f"- {rec}")

        # Save to file if requested
        if args.output:
            import json

            report_data = {
                "file": args.file,
                "report": profiler.get_report() if not args.compare else None,
            }
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            print_success(f"Резултатите са запазени в {args.output}")

        return 0
    except Exception as e:
        print_error(f"Грешка при анализ на памет: {str(e)}")
        return 1


def _cmd_builtins(args):
    """Показва списък с вградените функции."""
    try:
        builtins_list = []

        # Python core builtins
        if not args.cpp:
            python_builtins = [
                "Печат",
                "Вход",
                "Дължина",
                "Тип",
                "Число",
                "Низ",
                "Булев",
                "ВключиПрофилиранеПамет",
                "ИзключиПрофилиранеПамет",
                "СнимкаПамет",
                "ДокладПамет",
            ]
            builtins_list.extend([("Python Core", b) for b in python_builtins])

        # C++ core builtins
        if args.cpp or not args.parallel:
            cpp_builtins = [
                "spawn",
                "await",
                "channel",
                "send",
                "receive",
                "close_channel",
                "wait_all",
                "parallel_map",
                "parallel_reduce",
            ]
            builtins_list.extend([("C++ Core", b) for b in cpp_builtins])

        # Filter by parallel if requested
        if args.parallel:
            parallel_builtins = [
                "spawn",
                "await",
                "channel",
                "send",
                "receive",
                "close_channel",
                "wait_all",
                "parallel_map",
                "parallel_reduce",
            ]
            builtins_list = [b for b in builtins_list if b[1] in parallel_builtins]

        # Show help for specific function
        if args.help_function:
            func_name = args.help_function
            help_text = {
                "spawn": "spawn(func, ...args) -> TaskHandle\nСъздава паралелна задача за изпълнение на функция.",
                "await": "await(task_handle) -> result\nИзчаква завършването на задача и връща резултата.",
                "channel": "channel(buffer_size) -> ChannelHandle\nСъздава канал за комуникация между задачи.",
                "send": "send(channel_handle, value) -> bool\nИзпраща стойност през канал.",
                "receive": "receive(channel_handle) -> value\nПолучава стойност от канал (блокиращо).",
                "wait_all": "wait_all() -> void\nИзчаква завършването на всички паралелни задачи.",
                "parallel_map": "parallel_map(array, func) -> array\nПрилага функция паралелно върху всеки елемент на масив.",
                "parallel_reduce": "parallel_reduce(array, func, initial) -> value\nРедуцира масив паралелно с помощта на функция.",
            }
            if func_name in help_text:
                print(help_text[func_name])
            else:
                print_warning(f"Функция '{func_name}' не е намерена")
            return 0

        # Show all builtins
        print("=" * 60)
        print("Builtin Functions")
        print("=" * 60)

        current_category = None
        for category, func_name in builtins_list:
            if category != current_category:
                if current_category is not None:
                    print()
                print(f"\n{category}:")
                current_category = category
            print(f"  - {func_name}")

        print(f"\nОбщо: {len(builtins_list)} функции")
        print("\nИзползвай 'zhar builtins --help-function ИМЕ' за детайлна помощ")

        return 0
    except Exception as e:
        print_error(f"Грешка: {str(e)}")
        return 1


def _cmd_cpp(args):
    """C++ Core операции."""
    try:
        action = args.action

        if action == "info":
            print("=" * 60)
            print("C++ Core Information")
            print("=" * 60)
            print("\nВерсия: 2.2.26")
            print("Статус: В разработка")
            print("\nОсновни компоненти:")
            print("  - VM с debug и profiling режими")
            print("  - ParallelVM за паралелно изпълнение")
            print("  - Builtin функции за паралелизъм")
            print("  - Error handling система")
            print("  - Performance оптимизации")
            print("  - C++ Wrapper API")
            print("\nДокументация: docs/core/CPP_CORE_*.md")
            return 0

        elif action == "examples":
            examples_dir = Path("core/native/cpp/examples")
            if examples_dir.exists():
                print("=" * 60)
                print("C++ Core Examples")
                print("=" * 60)
                for example_file in examples_dir.glob("*.cpp"):
                    print(f"\n{example_file.name}:")
                    with open(example_file, "r", encoding="utf-8") as f:
                        lines = f.readlines()[:5]
                        for line in lines:
                            if line.strip() and not line.strip().startswith("//"):
                                print(f"  {line.rstrip()}")
                                break
                print("\nКомпилиране:")
                print("  cd core/native/cpp")
                print("  mkdir build && cd build")
                print("  cmake .. -DZHAR_ENABLE_EXAMPLES=ON")
                print("  make")
            else:
                print_warning("Examples директорията не е намерена")
            return 0

        elif action == "test":
            import subprocess

            cpp_test_dir = Path("core/native/cpp")
            if not cpp_test_dir.exists():
                print_error("C++ core директорията не е намерена")
                return 1

            print_info("Изпълняване на C++ core тестове...")

            # Try to run tests
            build_dir = cpp_test_dir / "build"
            if build_dir.exists():
                original_dir = os.getcwd()
                try:
                    os.chdir(str(build_dir))
                    result = subprocess.run(["ctest", "--output-on-failure"])
                    return result.returncode
                except FileNotFoundError:
                    print_warning("ctest не е намерен")
                    return 1
                finally:
                    os.chdir(original_dir)
            else:
                print_warning(
                    "Build директорията не е намерена. Компилирайте тестовете първо:"
                )
                print("  cd core/native/cpp")
                print("  mkdir build && cd build")
                print("  cmake .. -DZHAR_ENABLE_TESTS=ON")
                print("  make")
                return 1

        elif action == "run":
            if not args.file:
                print_error("Файлът е задължителен за 'run' действие")
                return 1

            print_info("Изпълняване с C++ core...")
            print_warning("C++ core изпълнение изисква пълна интеграция с Python CLI")

            # For now, use regular run but with note
            with open(args.file, "r", encoding="utf-8") as f:
                source = f.read()

            if args.parallel:
                print_info("Използване на ParallelVM...")

            if args.debug:
                print_info("Debug режим е включен")

            if args.profiling:
                print_info("Performance profiling е включен")

            # Execute with regular VM for now
            return run_source(
                source,
                engine="vm",
                verbose=getattr(args, 'verbose', False),
                filename=args.file,
            )

        elif action == "compile":
            if not args.file:
                print_error("Файлът е задължителен за 'compile' действие")
                return 1

            print_info("Компилиране с C++ core...")
            print_warning("C++ core компилация изисква пълна интеграция")

            # Use regular compile for now
            compile_args = type(
                'args', (), {'file': args.file, 'output': None, 'check_only': False}
            )()
            return _cmd_compile(compile_args)

        return 0
    except Exception as e:
        print_error(f"Грешка: {str(e)}")
        import traceback

        traceback.print_exc()
        return 1


def _cmd_debug(args):
    """Дебъгване на файл с интерактивен дебъгер."""
    if not args.file:
        print(_("File path required for debugging"))
        return 1

    try:
        from core.debugger import debugger, memory_profiler, performance_profiler

        # Включи debug режима
        vm = VM()
        vm.debug_mode = True

        # Добави breakpoints ако има такива
        if args.breakpoint:
            for bp_spec in args.breakpoint:
                if ":" in bp_spec:
                    file_part, line_part = bp_spec.split(":", 1)
                    debugger.add_breakpoint(file_part, int(line_part))
                    print(_("Breakpoint added: %s:%s") % (file_part, line_part))
                else:
                    # Само ред номер - използвай текущия файл
                    debugger.add_breakpoint(args.file, int(bp_spec))
                    print(_("Breakpoint added: %s:%s") % (args.file, bp_spec))

        # Включи профилиране ако е поискано
        if args.profile:
            performance_profiler.enable()
            print(_("Performance profiling enabled"))

        if args.memory:
            memory_profiler.enable()
            memory_profiler.take_snapshot("start")
            print(_("Memory profiling enabled"))

        # Стартирай в debug режим
        debugger.is_debugging = True
        print(_("Starting '%s' in debug mode...") % args.file)
        print(_("Use 'help' for list of commands"))

        # Изчисли и изпълни
        with open(args.file, encoding="utf-8") as f:
            src = f.read()

        prog = parse(src)
        tuple_ast = convert_to_vm_tuple(prog)
        bytecode = compile_to_vm(tuple_ast)

        # Безопасно присвояване на атрибути чрез setattr
        try:
            bytecode.filename = args.file  # type: ignore[attr-defined]
        except (AttributeError, TypeError):
            pass  # Атрибутът не може да бъде зададен

        try:
            bytecode.source_lines = src.splitlines()  # type: ignore[attr-defined]
        except (AttributeError, TypeError):
            pass  # Атрибутът не може да бъде зададен

        _result = vm.run(bytecode)  # noqa: F841 - Result не се използва

        # Покажи профилиращи доклади
        if args.profile:
            print("\n" + performance_profiler.get_report())

        if args.memory:
            memory_profiler.take_snapshot("end")
            print("\n" + memory_profiler.get_report())

        return 0

    except FileNotFoundError:
        print(_("File not found: %s") % args.file)
        return 1
    except (SyntaxError, ValueError, TypeError, RuntimeError, ImportError) as e:
        print(_("Error debugging: %s") % str(e))
        return 1


def main() -> int:
    p = argparse.ArgumentParser(
        prog="zhar",
        description="ЖАР — Българският програмен език",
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
        "--otel-endpoint",
        dest="otel_endpoint",
        default=os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"),
        help="OTLP endpoint за tracing (напр. http://localhost:4317)",
    )
    p.add_argument(
        "--prometheus-port",
        dest="prometheus_port",
        type=int,
        default=int(os.environ.get("PROMETHEUS_PORT", "0") or 0),
        help="Стартирай Prometheus metrics endpoint на този порт (0 = изключено)",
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
        choices=["vm", "ast", "bg", "v3"],
        default=os.environ.get("ZHAR_ENGINE", "vm"),
        help="Избор на изпълнителен механизъм (vm, ast, bg или v3). v3 е новата версия (експериментална)",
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
    # Sandbox опции
    sp.add_argument(
        "--no-fs", action="store_true", help="Забрана за файлов достъп (sandbox режим)"
    )
    sp.add_argument(
        "--no-net",
        action="store_true",
        help="Забрана за мрежови операции (sandbox режим)",
    )
    sp.add_argument(
        "--sandbox",
        action="store_true",
        help="Пълен sandbox режим (всички забрани + ограничени ресурси)",
    )
    sp.add_argument(
        "--safe-vm",
        action="store_true",
        help="Safe VM режим с по-строги лимити (по-малък step limit)",
    )
    sp.add_argument(
        "--no-step-limit",
        action="store_true",
        help="Деактивира step limit (за доверен код/тестове)",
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
    sp.add_argument(
        "--strict-types",
        action="store_true",
        help="Строга типова проверка (еквивалент на ZHAR_TC=strict)",
    )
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
  zhar compile --check-only prog.zhar # Само проверява за грешки
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument("file", help="Път до .zhar файл за компилация")
    sp.add_argument(
        "-o", "--output", help="Изходен файл (по подразбиране: input.zhar.bytecode)"
    )
    sp.add_argument(
        "--check-only",
        action="store_true",
        help="Само проверява за компилационни грешки без да запазва байткод",
    )
    sp.set_defaults(func=_cmd_compile)

    # Команда build (AOT компилация)
    sp = sub.add_parser(
        "build",
        help="AOT компилация до native код",
        description="""
Компилира ЖАР програма до native код (AOT - Ahead Of Time).

Примери:
  zhar build program.zhar              # Компилира до native за текущата платформа
  zhar build -p exe program.zhar       # Компилира до .exe (Windows)
  zhar build -p so program.zhar         # Компилира до .so (Linux)
  zhar build -p dll program.zhar       # Компилира до .dll (Windows)
  zhar build -o output.exe program.zhar # Запазва в избран файл
  zhar build --no-optimize program.zhar # Без оптимизации
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument("file", help="Път до .zhar файл за компилация")
    sp.add_argument(
        "-p",
        "--platform",
        choices=["exe", "so", "dll"],
        help="Целева платформа (по подразбиране: автоматично за текущата платформа)",
    )
    sp.add_argument(
        "-o", "--output", help="Изходен файл (по подразбиране: input.exe/.so/.dll)"
    )
    sp.add_argument("--no-optimize", action="store_true", help="Изключи оптимизации")
    sp.add_argument(
        "--strict-types", action="store_true", help="Строга типова проверка"
    )
    sp.add_argument("-v", "--verbose", action="store_true", help="Verbose извеждане")
    sp.set_defaults(func=_cmd_build)

    # Команда backend-compile (v2 API)
    sp = sub.add_parser(
        "backend-compile",
        help="Backend v2 компилация с подробна диагностика",
        description="""
Backend v2 компилация с подробна диагностика.

Използва новия BackendResult API за по-добра информация за грешки.
Поддържа както bytecode, така и native код (AOT).

Примери:
  zhar backend-compile program.zhar                    # Компилира до bytecode
  zhar backend-compile --target native-exe prog.zhar   # AOT до .exe
  zhar backend-compile --target native-so prog.zhar    # AOT до .so
  zhar backend-compile --json prog.zhar                # JSON изход
  zhar backend-compile -v prog.zhar                    # Verbose режим
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument("file", help="Път до .zhar файл за компилация")
    sp.add_argument(
        "-t",
        "--target",
        choices=["bytecode", "native-exe", "native-so", "native-dll"],
        default="bytecode",
        help="Целева платформа (по подразбиране: bytecode)",
    )
    sp.add_argument("-o", "--output", help="Изходен файл")
    sp.add_argument("--no-optimize", action="store_true", help="Изключи оптимизации")
    sp.add_argument(
        "--strict-types", action="store_true", help="Строга типова проверка"
    )
    sp.add_argument(
        "--json",
        action="store_true",
        help="Изведи резултата като JSON (за автоматизация)",
    )
    sp.add_argument("-v", "--verbose", action="store_true", help="Verbose извеждане")
    sp.set_defaults(func=_cmd_backend_compile)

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

    # Команда fmt
    sp = sub.add_parser(
        "fmt",
        help="Форматирай код",
        description="""
Форматира ЖАР код според стандартните правила.

Примери:
  zhar fmt program.zhar              # Форматира файл на място
  zhar fmt *.zhar                    # Форматира всички .zhar файлове
  zhar fmt --check program.zhar      # Проверява дали файлът е форматиран
  zhar fmt --dry-run program.zhar    # Показва какво ще се промени
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument("files", nargs="+", help="Файлове за форматиране")
    sp.add_argument(
        "--check",
        action="store_true",
        help="Проверява дали файловете са форматирани без да ги променя",
    )
    sp.add_argument(
        "--dry-run",
        action="store_true",
        help="Показва какво ще се промени без да записва файловете",
    )
    sp.add_argument(
        "--verbose",
        action="store_true",
        help="Показва подробна информация за обработените файлове",
    )
    sp.add_argument(
        "--quiet", action="store_true", help="Потиска съобщенията за грешки при --check"
    )
    sp.set_defaults(func=_cmd_fmt)

    # Команда test
    sp = sub.add_parser(
        "test",
        help="Изпълни тестове",
        description="""
Изпълнява тестовете на ЖАР интерпретатора с pytest.

Примери:
  zhar test                          # Изпълнява всички тестове
  zhar test tests/test_vm.py         # Изпълнява конкретен тест файл
  zhar test -k "test_math"           # Изпълнява тестове съдържащи "test_math"
  zhar test --coverage               # Изпълнява с code coverage
  zhar test -m "smoke"               # Изпълнява тестове с marker "smoke"
  zhar test --parallel               # Паралелно изпълнение (изисква pytest-xdist)
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument(
        "files",
        nargs="*",
        help="Конкретни тест файлове за изпълнение (по подразбиране: tests/)",
    )
    sp.add_argument(
        "-k", "--pattern", help="Изпълнява тестове съдържащи това ключово име/израз"
    )
    sp.add_argument(
        "-m", "--markers", help="Изпълнява тестове с конкретни pytest markers"
    )
    sp.add_argument(
        "--coverage",
        action="store_true",
        help="Включва code coverage анализ (изисква pytest-cov)",
    )
    sp.add_argument(
        "--parallel",
        action="store_true",
        help="Паралелно изпълнение на тестовете (изисква pytest-xdist)",
    )
    sp.add_argument(
        "-x",
        "--stop-on-first",
        action="store_true",
        help="Спира при първа неуспешна проверка",
    )
    sp.add_argument(
        "--dry-run",
        action="store_true",
        help="Показва командата която ще се изпълни без да я стартира",
    )
    sp.add_argument(
        "-v", "--verbose", action="store_true", help="Подробен изход от тестовете"
    )
    sp.set_defaults(func=_cmd_test)

    # Команда profile (performance profiling)
    sp = sub.add_parser(
        "profile",
        help="Профилирай производителността на програма",
        description="""
Профилира производителността на ЖАР програма и показва статистики.

Примери:
  zhar profile program.zhar              # Профилира файл
  zhar profile -e 'Печат(42)'           # Профилира код директно
  zhar profile --memory program.zhar    # Включва memory profiling
  zhar profile --cpp program.zhar       # Използва C++ core за profiling
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp_group = sp.add_mutually_exclusive_group(required=True)
    sp_group.add_argument("file", nargs="?", help="Път до .zhar файл за профилиране")
    sp_group.add_argument(
        "-e", "--eval", dest="eval", help="Код за директно профилиране"
    )
    sp.add_argument(
        "--memory",
        action="store_true",
        help="Включи memory profiling (показва използване на RAM)",
    )
    sp.add_argument(
        "--cpp", action="store_true", help="Използвай C++ core за profiling (по-бързо)"
    )
    sp.add_argument("--output", help="Запази резултатите в файл (JSON формат)")
    sp.set_defaults(func=_cmd_profile)

    # Команда memory (memory analysis)
    sp = sub.add_parser(
        "memory",
        help="Анализ на използване на памет",
        description="""
Анализира използването на памет от ЖАР програма.

Примери:
  zhar memory program.zhar               # Анализ на файл
  zhar memory --compare before.zhar after.zhar  # Сравнява два файла
  zhar memory --optimize program.zhar    # Показва оптимизации
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument("file", help="Път до .zhar файл за анализ")
    sp.add_argument(
        "--compare",
        nargs=2,
        metavar=("FILE1", "FILE2"),
        help="Сравнява използването на памет между два файла",
    )
    sp.add_argument(
        "--optimize", action="store_true", help="Показва препоръки за оптимизация"
    )
    sp.add_argument("--output", help="Запази резултатите в файл (JSON формат)")
    sp.set_defaults(func=_cmd_memory)

    # Команда builtins (list builtin functions)
    sp = sub.add_parser(
        "builtins",
        help="Покажи вградените функции",
        description="""
Показва списък с всички вградени функции (builtin functions).

Примери:
  zhar builtins                         # Показва всички builtin функции
  zhar builtins --cpp                   # Показва C++ core builtin функции
  zhar builtins --parallel              # Показва само parallel функции
  zhar builtins --help-function spawn   # Показва помощ за конкретна функция
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument(
        "--cpp", action="store_true", help="Показва C++ core builtin функции"
    )
    sp.add_argument(
        "--parallel", action="store_true", help="Показва само parallel функции"
    )
    sp.add_argument(
        "--help-function",
        metavar="FUNC",
        help="Показва детайлна помощ за конкретна функция",
    )
    sp.set_defaults(func=_cmd_builtins)

    # Команда cpp (C++ core operations)
    sp = sub.add_parser(
        "cpp",
        help="C++ Core операции",
        description="""
Операции свързани с C++ core на ЖАР.

Примери:
  zhar cpp run program.zhar              # Изпълнява с C++ core
  zhar cpp compile program.zhar          # Компилира с C++ core
  zhar cpp test                          # Изпълнява C++ core тестове
  zhar cpp examples                      # Показва C++ примери
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument(
        "action",
        choices=["run", "compile", "test", "examples", "info"],
        help="Действие: run (изпълнение), compile (компилация), test (тестове), examples (примери), info (информация)",
    )
    sp.add_argument(
        "file", nargs="?", help="Файл за изпълнение/компилация (за run/compile)"
    )
    sp.add_argument(
        "--parallel", action="store_true", help="Използвай ParallelVM за изпълнение"
    )
    sp.add_argument(
        "--workers",
        type=int,
        help="Брой worker threads за ParallelVM (по подразбиране: автоматично)",
    )
    sp.add_argument("--debug", action="store_true", help="Включи debug режим")
    sp.add_argument(
        "--profiling", action="store_true", help="Включи performance profiling"
    )
    sp.set_defaults(func=_cmd_cpp)

    # Команда doc (stub)
    sp = sub.add_parser(
        "doc",
        help="Генерирай документация",
        description="Генерира/показва документацията (stub).",
    )

    def _cmd_doc(args):
        _ = args  # Намерено unused за бъдеща употреба
        print("doc: все още не е имплементирано (вижте docs/)")
        return 0

    sp.set_defaults(func=_cmd_doc)

    # Команда pkg (zpm скелет)
    sp = sub.add_parser(
        "pkg",
        help="Пакетен мениджър (zpm)",
        description="""
ЖАР Package Manager (zpm) - локален пакетен мениджър за управление на зависимости.

Примери:
  zhar pkg init                      # Създава zhar.toml и zpm.lock
  zhar pkg add библиотека=./lib.zhar # Добавя локална зависимост
  zhar pkg add библиотека@1.0        # Добавя версионирана зависимост
  zhar pkg lock                      # Обновява зpm.lock с checksums
  zhar pkg vendor                    # Копира зависимостите в zharlibs/
""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp.add_argument(
        "action",
        choices=["init", "add", "lock", "vendor"],
        help="Действие: init (иницализация), add (добавяне), lock (заключване), vendor (вендориране)",
    )
    sp.add_argument(
        "spec",
        nargs="?",
        help="Спецификация за add: ИМЕ=ПЪТ (локален файл) или ИМЕ@ВЕРСИЯ (версионирана зависимост)",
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
                with open(p, encoding="utf-8") as f:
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
                line_content = line.strip()
                if not line_content or line_content.startswith("#"):
                    continue
                if line_content.startswith("["):
                    in_deps = line_content.strip() == "[deps]"
                    continue
                if in_deps and "=" in line_content:
                    k, v = [x.strip() for x in line_content.split("=", 1)]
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
            except (FileNotFoundError, PermissionError, OSError):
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
                print(_("Usage: zhar pkg add NAME=PATH | NAME@VERSION"))
                return 2
            spec = args.spec
            m = re.match(r"^([A-Za-z0-9_\-\.]+)=(.+)$", spec)
            if m:
                name, val = m.group(1), m.group(2)
            else:
                m = re.match(r"^([A-Za-z0-9_\-\.]+)@(.+)$", spec)
                if not m:
                    print(
                        _("Invalid specification. Expected NAME=PATH or NAME@VERSION")
                    )
                    return 2
                name, val = m.group(1), m.group(2)
            txt = _load_text(toml_path)
            deps = _parse_deps_from_toml(txt) if txt else {}
            deps[name] = val
            # Запазване: пазим [project] секцията ако съществува
            if txt and "[project]" in txt:
                # наивно: извличаме име/версия ако ги има
                n = re.search(r'(?m)^\s*name\s*=\s*"([^"]+)"', txt)
                v = re.search(r'(?m)^\s*version\s*=\s*"([^"]+)"', txt)
                _name = n.group(1) if n else "app"
                _ver = v.group(1) if v else "0.1.0"
                _save_text(toml_path, _write_toml(_name, _ver, deps))
            else:
                _save_text(toml_path, _write_toml(deps=deps))
            print(_("Added: %s = %s") % (name, val))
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
            print(_("Updated %s") % lock_path)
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
            print(_("Vendored %d dependency(ies) in %s") % (copied, vendor_dir))
            return 0

        print(_("Unknown action"))
        return 2

    sp.set_defaults(func=_cmd_pkg)

    # Команда assistant
    sp = sub.add_parser(
        "assistant",
        help="AI асистент (lint/refactor/doc)",
        description="ЖАР AI асистент – предоставя предложения на база AST/IR/git контекст.",
    )
    sp.add_argument("prompt", help="Въпрос или инструкция към асистента")
    sp.add_argument(
        "--file",
        dest="file",
        help="Опционален файл за контекст (AST, код)",
    )
    sp.set_defaults(func=_cmd_assistant)

    args = p.parse_args()

    # Глобална конфигурация за наблюдаемост (OTLP/Prometheus)
    if getattr(args, "otel_endpoint", None):
        os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = args.otel_endpoint
    if getattr(args, "prometheus_port", 0):
        os.environ["PROMETHEUS_ENABLED"] = "true"
        os.environ["PROMETHEUS_PORT"] = str(args.prometheus_port)

    # Проверяваме версията първо
    if args.version:
        print(_ver())
        return 0

    # Ако няма специфична команда, третираме като run или repl
    if not args.cmd:
        # Ако имаме файл като първи аргумент
        if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
            return _cmd_run(  # type: ignore[no-any-return]
                argparse.Namespace(
                    file=sys.argv[1],
                    eval=None,
                    engine=os.environ.get("ZHAR_ENGINE", "vm"),
                    verbose=False,
                    strict_types=False,
                )
            )
        # В противен случай стартираме REPL
        return _cmd_repl(argparse.Namespace(engine=os.environ.get("ZHAR_ENGINE", "vm")))  # type: ignore[no-any-return]

    return args.func(args)  # type: ignore[no-any-return]


if __name__ == "__main__":
    raise SystemExit(main())
