"""Рефакториран VM с модулна структура.

Този файл съдържа рефакторирания VM клас, който използва модулни подсистеми.
Това е временен файл за тестване - след успешно тестване ще замени оригиналния vm.py.

Експортира:
- VM: Главният VM клас
- Function: Function обект за VM
- BreakException, ContinueException: Exception класове
- create_zhar_exception, create_type_error, create_name_error: Helper функции
"""

import logging
import os
from typing import Any, Optional, List

from .bytecode import Code
from .exceptions import (
    ZharException,
    ZharIndexError,
    ZharKeyError,
    ZharRuntimeError,
    ZharTypeError,
)
from .optimizer import bytecode_optimizer, instruction_cache

# Import модулни подсистеми
from .vm.frame import Frame
from .vm.builtins import BuiltinsRegistry
from .vm.profiler import VMProfiler
from .vm.imports import VMImports
from .vm.rust_backend import RustBackend

vm_logger = logging.getLogger("zhar.vm")
vm_logger.setLevel(getattr(logging, os.environ.get("ZHAR_VM_LOG", "WARNING").upper()))
if not vm_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
    vm_logger.addHandler(handler)


# Exception classes for BREAK and CONTINUE
class BreakException(Exception):
    """Exception raised by BREAK statement to exit the innermost loop."""

    pass


class ContinueException(Exception):
    """Exception raised by CONTINUE statement to jump to the start of the innermost loop."""

    pass


class Function:
    """Function обект за VM."""

    __slots__ = ("code", "globals")

    def __init__(self, code: Code, fn_globals: dict[str, Any]):
        self.code = code
        self.globals = fn_globals

    def __repr__(self) -> str:
        return f"<Function {self.code.name}({','.join(self.code.argnames or [])})>"


def create_zhar_exception(
    exc_type: str, message: str = "", **kwargs: Any
) -> dict[str, Any]:
    """Създава exception като речник за лесен достъп в Zhar."""
    exc = {
        "type": exc_type,
        "message": str(message),
        "stack_trace": [],
        "__str__": lambda: f"{exc_type}: {message}",
        "__repr__": lambda: f"{exc_type}('{message}')",
    }
    exc.update(kwargs)
    return exc


def create_type_error(expected: str, got: str, obj: Any = None) -> ZharTypeError:
    """Създава TypeError с подробна информация."""
    message = f"Очакван тип '{expected}', получен '{got}'"
    if obj is not None:
        message += f" за стойност: {obj}"
    return ZharTypeError(message, expected_type=expected, got_type=got)


def create_name_error(
    name: str, available_names: list[str] | None = None
) -> ZharRuntimeError:
    """Създава NameError с предложения за корекция."""
    message = f"Неопределена променлива: '{name}'"
    error = ZharRuntimeError(message)

    if available_names:
        close_matches = []
        for available in available_names:
            if abs(len(available) - len(name)) <= 2:
                if (
                    available.lower().startswith(name[0].lower())
                    or name.lower() in available.lower()
                ):
                    close_matches.append(available)

        if close_matches:
            error.add_hint(f"Имахте предвид: {', '.join(close_matches[:3])}?")

    return error


class VM:
    """Рефакториран VM с модулна структура.

    Използва подсистеми:
    - Frame: Управление на execution frames
    - BuiltinsRegistry: Builtin функции
    - VMProfiler: Профилиране и трасиране
    - VMImports: Импорт система
    - RustBackend: Rust backend интеграция
    """

    def __init__(
        self,
        sandbox_mode: Optional[str] = None,
        explicit_capabilities: Optional[List[str]] = None,
    ):
        """
        Инициализира VM с sandbox gate.

        Args:
            sandbox_mode: Режим на sandbox ("sandbox", "safe", "trusted")
            explicit_capabilities: Експлицитни capabilities като списък от низове
        """
        # Sandbox gate - строга проверка преди инициализация
        from .sandbox import (
            ExecutionMode,
            Permission,
            инициализирай_sandbox,
            парсирай_режим,
        )

        # Парсирай режим
        if sandbox_mode:
            try:
                mode = ExecutionMode(sandbox_mode.lower())
            except ValueError:
                mode = ExecutionMode.SANDBOX
        else:
            # По подразбиране sandbox режим
            mode = ExecutionMode.SANDBOX

        # Парсирай capabilities
        caps = None
        if explicit_capabilities:
            caps = []
            for cap_str in explicit_capabilities:
                try:
                    caps.append(Permission(cap_str.lower()))
                except ValueError:
                    pass

        # Инициализирай sandbox (строг gate)
        инициализирай_sandbox(mode, caps)
        self.sandbox_mode = mode

        # Execution state
        self.frames: list[Frame] = []
        self.iterators: list = []
        self.loop_stack: list[tuple[int, int]] = []

        # Configuration
        self.debug_mode = False
        self.optimization_enabled = True

        # Memory optimizer
        self._memory_optimizer = None
        self._frame_pool = None
        try:
            from .memory_optimizer import get_memory_optimizer

            self._memory_optimizer = get_memory_optimizer()
            vm_logger.debug("✅ Memory optimizer интегриран")
        except ImportError:
            vm_logger.debug("ℹ️ Memory optimizer не е наличен")

        # Tracing
        self.trace_instructions = 0

        # Initialize подсистеми
        self.rust_backend = RustBackend()
        self.profiler = VMProfiler()
        self.builtins_registry = BuiltinsRegistry(
            vm=self, rust_backend=self.rust_backend
        )
        self.imports = VMImports(vm=self)

        # Observability
        try:
            from .observability import get_observability

            self.observability = get_observability()
        except ImportError:
            self.observability = None  # type: ignore[assignment]

        # Register builtin функции за оптимизации и профилиране
        self._register_vm_builtins()

    def _register_vm_builtins(self) -> None:
        """Регистрира VM-специфични builtin функции."""
        self.builtins_registry.update(
            {
                "ВключиОптимизации": self.enable_optimization,
                "ИзключиОптимизации": self.disable_optimization,
                "ВключиПрофилиране": self.enable_profiling,
                "ИзключиПрофилиране": self.disable_profiling,
                "ПрофилиращДоклад": self.profiler.get_report,
                "СтатистикиКеш": self.get_cache_stats,
                "ИзчистиКешове": self.clear_caches,
                "Настрой": self._configure_bridge,
            }
        )

        # Bridge configuration
        self._bridge_config: dict[str, Any] = {}
        self._bridge_timeout: dict[str, float] = {}

    @property
    def builtins(self) -> dict[str, Any]:
        """Връща builtin функции."""
        return self.builtins_registry.get()

    @builtins.setter
    def builtins(self, value: dict[str, Any]) -> None:
        """Задава builtin функции (за съвместимост с vm_import)."""
        self.builtins_registry.builtins = value

    def get_error_history(self, count: int = 5) -> list[ZharException]:
        """Връща последните грешки (за съвместимост)."""
        _ = count  # Suppress unused argument warning
        return []

    @property
    def profiling_enabled(self) -> bool:
        """Проверява дали профилирането е включено."""
        return self.profiler.profiling_enabled

    @property
    def trace_enabled(self) -> bool:
        """Проверява дали трасирането е включено."""
        return self.profiler.trace_enabled

    def _add_stack_trace(self, error: ZharException) -> None:
        """Добавя stack trace към грешката."""
        for frame in self.frames:
            error.add_frame(frame.create_stack_frame())

    def _create_runtime_error(
        self, message: str, error_type: str = "runtime"
    ) -> ZharTypeError | ZharIndexError | ZharKeyError | ZharRuntimeError:
        """Създава runtime грешка с пълен context."""
        if error_type == "type":
            error: ZharTypeError | ZharIndexError | ZharKeyError | ZharRuntimeError = (
                ZharTypeError(message)
            )
        elif error_type == "index":
            error = ZharIndexError(message)
        elif error_type == "key":
            error = ZharKeyError(message)
        else:
            error = ZharRuntimeError(message)

        if self.frames:
            error.location = self.frames[-1].get_location()
        self._add_stack_trace(error)
        return error

    @staticmethod
    def truth(x: Any) -> bool:
        """Проверява truthiness на стойност."""
        return not (x is None or x in {0, ""} or x is False)

    def run(self, code: Code) -> Any:
        """Изпълнява код."""
        # Трасинг започва
        if self.profiler.trace_enabled:
            self.profiler.trace(
                f"Започвам изпълнение на код с {len(code.instrs)} инструкции"
            )

        # Rust acceleration ако е налично
        if self.rust_backend.is_available():
            vm_logger.debug("🦀 Rust VM готов за ускорение")

        # Оптимизирай кода ако е разрешено
        if self.optimization_enabled:
            code = bytecode_optimizer.optimize(code)

        # Започни профилиране
        self.profiler.start_profiling()

        exec_globals: dict[str, Any] = dict(self.builtins)
        frame = Frame(code, exec_globals)
        self.frames.append(frame)
        try:
            result = self._exec_frame(frame)
            self.profiler.stop_profiling()
            return result
        except ZharException as e:
            if self.debug_mode:
                vm_logger.debug("Debug mode error: %s", e)
            raise
        except Exception as e:
            error = ZharRuntimeError(f"Неочаквана грешка: {e}", cause=e)
            if self.frames:
                error.location = self.frames[-1].get_location()
            self._add_stack_trace(error)
            if self.debug_mode:
                vm_logger.debug("Debug mode error: %s", error)
            raise error from e
        finally:
            self.frames.pop()

    def run_module(self, code: Code) -> dict[str, Any]:
        """Run module with observability."""
        import time

        if hasattr(self, 'observability') and self.observability:
            start = time.perf_counter()
            with self.observability.run_span("module", len(str(code))):
                result = self._run_module_impl(code)
                latency = time.perf_counter() - start
                self.observability.record_run("module", len(str(code)), latency)
            return result
        else:
            return self._run_module_impl(code)

    def _run_module_impl(self, code: Code) -> dict[str, Any]:
        """Internal implementation of run_module."""
        module_globals: dict[str, Any] = dict(self.builtins)
        module_globals["модул"] = module_globals
        frame = Frame(code, module_globals, module_globals)
        self.frames.append(frame)
        try:
            _ = self._exec_frame(frame)
            return frame.locals.copy()
        except ZharException as e:
            if self.debug_mode:
                vm_logger.debug("Debug mode error: %s", e)
            raise
        except Exception as e:
            error = ZharRuntimeError(f"Неочаквана грешка: {e}", cause=e)
            if self.frames:
                error.location = self.frames[-1].get_location()
            self._add_stack_trace(error)
            if self.debug_mode:
                vm_logger.debug("Debug mode error: %s", error)
            raise error from e
        finally:
            self.frames.pop()

    def _exec_frame(self, fr: Frame) -> Any:
        """Изпълнява frame - основната execution логика."""
        instrs = fr.code.instrs
        consts = fr.code.consts
        names = fr.code.names

        while fr.ip < len(instrs):
            ins = instrs[fr.ip]
            fr.ip += 1
            op, arg = ins.op, ins.arg

            # Трасинг
            if self.profiler.trace_enabled:
                self.profiler.trace(
                    f"{op} {arg if arg is not None else ''} | stack:{len(fr.stack)}"
                )

            # Профилиране
            self.profiler.record_instruction(op)

            if op == "LOAD_CONST":
                if arg is None:
                    raise RuntimeError("LOAD_CONST: arg не може да бъде None")
                fr.stack.append(consts[arg])
                continue
            if op == "LOAD_NAME":
                if arg is None:
                    raise RuntimeError("LOAD_NAME: arg не може да бъде None")
                name = names[arg]
                if name in fr.locals:
                    fr.stack.append(fr.locals[name])
                    continue
                if name in fr.globals:
                    fr.stack.append(fr.globals[name])
                    continue
                # Създай професионална грешка с context
                available_names = list(fr.locals.keys()) + list(fr.globals.keys())
                error = create_name_error(name, available_names)
                error.location = fr.get_location()
                self._add_stack_trace(error)
                raise error

            if op == "STORE_NAME":
                if arg is None:
                    raise RuntimeError("STORE_NAME: arg не може да бъде None")
                name = names[arg]
                val = fr.stack.pop()
                fr.locals[name] = val
                continue

            if op == "BINARY_ADD":
                b = fr.stack.pop()
                a = fr.stack.pop()
                fr.stack.append(a + b)
                continue
            if op == "BINARY_SUB":
                b = fr.stack.pop()
                a = fr.stack.pop()
                # Специална обработка за списъци - не поддържаме изваждане на списъци
                # Проверяваме дали операндите са числови типове
                if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                    fr.stack.append(a - b)
                elif isinstance(a, (int, float)) or isinstance(b, (int, float)):
                    # Смесени типове - конвертираме към float
                    try:
                        a_val = float(a) if not isinstance(a, (int, float)) else a
                        b_val = float(b) if not isinstance(b, (int, float)) else b
                        fr.stack.append(a_val - b_val)
                    except (TypeError, ValueError):
                        # Ако не може да се конвертира, хвърляме грешка
                        error = ZharTypeError(  # type: ignore[assignment]
                            f"Неподдържана операция '-' между {type(a).__name__} и {type(b).__name__}"
                        )
                        error.location = fr.get_location()
                        self._add_stack_trace(error)
                        raise error
                else:
                    # И двата операнда не са числови - хвърляме грешка
                    error = ZharTypeError(  # type: ignore[assignment]
                        f"Неподдържана операция '-' между {type(a).__name__} и {type(b).__name__}. "
                        f"Операндите трябва да са числа."
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error
                continue
            if op == "BINARY_MUL":
                b = fr.stack.pop()
                a = fr.stack.pop()
                fr.stack.append(a * b)
                continue
            if op == "BINARY_DIV":
                b = fr.stack.pop()
                a = fr.stack.pop()
                fr.stack.append(a / b)
                continue
            if op == "BINARY_MOD":
                b = fr.stack.pop()
                a = fr.stack.pop()
                fr.stack.append(a % b)
                continue
            if op == "BINARY_POW":
                b = fr.stack.pop()
                a = fr.stack.pop()
                fr.stack.append(a**b)
                continue

            if op == "COMPARE_OP":
                b = fr.stack.pop()
                a = fr.stack.pop()
                if arg == "==":
                    fr.stack.append(a == b)
                elif arg == "!=":
                    fr.stack.append(a != b)
                elif arg == "<":
                    fr.stack.append(a < b)
                elif arg == "<=":
                    fr.stack.append(a <= b)
                elif arg == ">":
                    fr.stack.append(a > b)
                elif arg == ">=":
                    fr.stack.append(a >= b)
                else:
                    raise RuntimeError(f"неподдържан CMP {arg}")
                continue

            if op == "UNARY_NOT":
                a = fr.stack.pop()
                fr.stack.append(not self.truth(a))
                continue

            if op == "JUMP":
                if arg is None:
                    raise RuntimeError("JUMP: arg не може да бъде None")
                fr.ip = int(arg)
                continue
            if op == "JUMP_IF_FALSE":
                a = fr.stack.pop()
                if not self.truth(a):
                    if arg is None:
                        raise RuntimeError("JUMP_IF_FALSE: arg не може да бъде None")
                    fr.ip = int(arg)
                continue
            if op == "JUMP_IF_TRUE":
                a = fr.stack.pop()
                if self.truth(a):
                    if arg is None:
                        raise RuntimeError("JUMP_IF_TRUE: arg не може да бъде None")
                    fr.ip = int(arg)
                continue

            if op == "MAKE_FUNCTION":
                if arg is None:
                    raise RuntimeError("MAKE_FUNCTION: arg не може да бъде None")
                fcode: Code = consts[arg]
                fr.stack.append(Function(fcode, fr.globals))
                continue

            if op == "CALL":
                if arg is None:
                    raise RuntimeError("CALL: arg не може да бъде None")
                nargs = int(arg)
                args = [fr.stack.pop() for _ in range(nargs)][::-1]
                fn = fr.stack.pop()
                if isinstance(fn, Function):
                    lcls = {}
                    for i, name in enumerate(fn.code.argnames or []):
                        if i < len(args):
                            lcls[name] = args[i]
                    nfr = Frame(fn.code, fn.globals, lcls)
                    self.frames.append(nfr)
                    try:
                        retval = self._exec_frame(nfr)
                    finally:
                        self.frames.pop()
                    fr.stack.append(retval)
                elif callable(fn):
                    try:
                        result = fn(*args)
                        # Защита срещу None резултати от функции
                        if result is None:
                            fn_name = getattr(fn, '__name__', 'unknown')
                            if 'numpy' in str(type(fn)) or 'np.' in str(fn):
                                raise RuntimeError(
                                    f"NumPy функцията '{fn_name}' върна None. "
                                    f"Възможно е NumPy да не е правилно инсталиран или "
                                    f"функцията да не е налична. Инсталирайте с: pip install numpy"
                                )
                            raise RuntimeError(
                                f"Функцията '{fn_name}' върна None вместо очаквана стойност. "
                                f"Възможно е функцията да не е налична или да има проблем с зависимостите."
                            )
                        fr.stack.append(result)
                    except AttributeError as e:
                        if 'ndarray' in str(e):
                            fn_name = getattr(fn, '__name__', 'unknown')
                            raise RuntimeError(
                                f"Грешка при извикване на '{fn_name}': 'NoneType' object has no attribute 'ndarray'. "
                                f"Възможно е NumPy да не е наличен или функцията да върне None. "
                                f"Инсталирайте NumPy с: pip install numpy"
                            )
                        raise
                else:
                    call_error: ZharTypeError = create_type_error(
                        "function", type(fn).__name__, fn
                    )
                    call_error.message = f"Обектът не е функция: {fn}"
                    call_error.location = fr.get_location()
                    self._add_stack_trace(call_error)
                    call_error.add_hint(
                        "Проверете дали обектът е функция преди да го извикате"
                    )
                    raise call_error
                continue

            if op == "PRINT":
                v = fr.stack.pop()
                print(v)
                continue

            if op == "TERNARY":
                # Тернарен оператор: условие ? истина : лъжа
                false_val = fr.stack.pop()
                true_val = fr.stack.pop()
                condition = fr.stack.pop()
                if condition:
                    fr.stack.append(true_val)
                else:
                    fr.stack.append(false_val)
                continue

            if op == "LOAD_ATTR":
                # Attribute access: obj.attr
                if arg is None:
                    raise RuntimeError("LOAD_ATTR: arg не може да бъде None")
                attr_name = names[int(arg)]
                obj = fr.stack.pop()
                try:
                    if isinstance(obj, dict):
                        if attr_name in obj:
                            fr.stack.append(obj[attr_name])
                            continue
                    if hasattr(obj, attr_name):
                        fr.stack.append(getattr(obj, attr_name))
                    elif isinstance(obj, dict):
                        key_error: ZharKeyError = ZharKeyError(
                            f"Атрибутът '{attr_name}' не е намерен в обекта",
                            key=attr_name,
                        )
                        key_error.location = fr.get_location()
                        if obj:
                            key_error.context["available_keys"] = list(obj.keys())[:10]
                            key_error.add_hint(
                                f"Налични атрибути: {list(obj.keys())[:5]}"
                            )
                        self._add_stack_trace(key_error)
                        raise key_error
                    else:
                        attr_error: ZharTypeError = create_type_error(
                            "object with attributes", type(obj).__name__, obj
                        )
                        attr_error.message = f"Обектът от тип {type(obj).__name__} няма атрибут '{attr_name}'"
                        attr_error.location = fr.get_location()
                        self._add_stack_trace(attr_error)
                        attr_error.add_hint(
                            f"Проверете дали обектът има атрибут '{attr_name}'"
                        )
                        raise attr_error
                except (AttributeError, KeyError) as e:
                    runtime_error = self._create_runtime_error(
                        f"Грешка при достъп до атрибут '{attr_name}': {e}"
                    )
                    runtime_error.location = fr.get_location()
                    self._add_stack_trace(runtime_error)
                    raise runtime_error from e
                continue

            if op == "STORE_SUBSCR":
                # Indexed assignment: obj[index] = value
                value = fr.stack.pop()
                index = fr.stack.pop()
                obj = fr.stack.pop()
                try:
                    if isinstance(obj, list):
                        idx = int(index)
                        if 0 <= idx < len(obj):
                            obj[idx] = value
                        elif idx < 0:
                            idx = len(obj) + idx
                            if 0 <= idx < len(obj):
                                obj[idx] = value
                            else:
                                raise IndexError(
                                    f"Index {idx} out of range for list of length {len(obj)}"
                                )
                        else:
                            while len(obj) <= idx:
                                obj.append(None)
                            obj[idx] = value
                    elif isinstance(obj, dict):
                        obj[index] = value
                    else:
                        raise RuntimeError(
                            f"Object of type {type(obj).__name__} does not support indexed assignment"
                        )
                except (ValueError, TypeError) as e:
                    raise RuntimeError(f"Invalid index for assignment: {e}")
                continue

            if op == "STORE_ATTR":
                # Attribute assignment: obj.attr = value
                if arg is None:
                    raise RuntimeError("STORE_ATTR: arg не може да бъде None")
                attr_name = names[int(arg)]
                value = fr.stack.pop()
                obj = fr.stack.pop()
                try:
                    if isinstance(obj, dict):
                        obj[attr_name] = value
                    else:
                        setattr(obj, attr_name, value)
                except (AttributeError, TypeError) as e:
                    runtime_error = self._create_runtime_error(
                        f"Грешка при присвояване на атрибут '{attr_name}': {e}"
                    )
                    runtime_error.location = fr.get_location()
                    self._add_stack_trace(runtime_error)
                    raise runtime_error from e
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
                            index_error: ZharIndexError = ZharIndexError(
                                f"Индексът {index} извън границите на {type(obj).__name__} с дължина {len(obj)}",
                                index=index,
                                bounds=len(obj),
                            )
                            index_error.location = fr.get_location()
                            self._add_stack_trace(index_error)
                            index_error.add_hint(
                                "Проверете дали индексът е в границите на обекта"
                            )
                            index_error.add_hint(f"Валидни индекси: 0 до {len(obj)-1}")
                            raise index_error
                        fr.stack.append(obj[idx])
                    elif isinstance(obj, dict):
                        if index not in obj:
                            key_error = ZharKeyError(
                                f"Ключът '{index}' не е намерен в речника", key=index
                            )
                            key_error.location = fr.get_location()
                            key_error.context["available_keys"] = list(obj.keys())[:10]
                            self._add_stack_trace(key_error)
                            key_error.add_hint("Проверете правописа на ключа")
                            if obj:
                                key_error.add_hint(
                                    f"Налични ключове: {list(obj.keys())[:5]}"
                                )
                            raise key_error
                        fr.stack.append(obj[index])
                    else:
                        subscr_error: ZharTypeError = create_type_error(
                            "list/dict/str", type(obj).__name__, obj
                        )
                        subscr_error.message = f"Обектът от тип {type(obj).__name__} не поддържа индексация"
                        subscr_error.location = fr.get_location()
                        self._add_stack_trace(subscr_error)
                        subscr_error.add_hint(
                            "Използвайте списък, речник или низ за индексация"
                        )
                        raise subscr_error
                except (ValueError, TypeError) as e:
                    runtime_error = self._create_runtime_error(
                        f"Грешка при индексация: {e}"
                    )
                    raise runtime_error from e
                continue

            if op == "SLICE_SUBSCR":
                # Стекът: obj start end step
                step = fr.stack.pop()
                end = fr.stack.pop()
                start = fr.stack.pop()
                obj = fr.stack.pop()

                try:
                    if isinstance(obj, (list, tuple, str)):
                        s_idx = int(start) if start is not None else None
                        e_idx = int(end) if end is not None else None
                        st = int(step) if step is not None else 1

                        if st == 0:
                            raise ValueError("Стъпката за срез не може да бъде нула")

                        slice_obj = slice(s_idx, e_idx, st)
                        result = obj[slice_obj]
                        fr.stack.append(result)
                    else:
                        raise TypeError(
                            f"Обектът от тип {type(obj).__name__} не поддържа срезове"
                        )
                except (ValueError, TypeError) as e:
                    raise RuntimeError(str(e)) from e
                continue

            if op == "BUILD_LIST":
                if arg is None:
                    raise RuntimeError("BUILD_LIST: arg не може да бъде None")
                count = int(arg)
                elements = []
                for _ in range(count):
                    elements.append(fr.stack.pop())
                elements.reverse()
                fr.stack.append(elements)
                continue

            if op == "BUILD_DICT":
                if arg is None:
                    raise RuntimeError("BUILD_DICT: arg не може да бъде None")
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
                        iterator = {"obj": obj, "index": 0, "type": "sequence"}
                    elif isinstance(obj, dict):
                        iterator = {
                            "obj": list(obj.keys()),
                            "index": 0,
                            "type": "sequence",
                        }
                    else:
                        raise TypeError(
                            f"Обектът от тип {type(obj).__name__} не поддържа итерация"
                        )
                    self.iterators.append(iterator)
                except TypeError as e:
                    raise RuntimeError(str(e)) from e
                continue

            if op == "FOR_ITER":
                if not self.iterators:
                    raise RuntimeError("Няма iterator за FOR_ITER")
                iterator = self.iterators[-1]
                try:
                    obj = iterator["obj"]
                    index = iterator["index"]
                    if index < len(obj):
                        next_item = obj[index]
                        iterator["index"] = index + 1
                        fr.stack.append(next_item)
                    else:
                        self.iterators.pop()
                        if arg is None:
                            raise RuntimeError("FOR_ITER: arg не може да бъде None")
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

            if op == "RETURN":
                return fr.stack.pop() if fr.stack else None

            if op == "BREAK":
                error = ZharRuntimeError(
                    "BREAK statement може да се използва само в цикъл"
                )
                error.location = fr.get_location()
                self._add_stack_trace(error)
                raise error

            if op == "CONTINUE":
                error = ZharRuntimeError(
                    "CONTINUE statement може да се използва само в цикъл"
                )
                error.location = fr.get_location()
                self._add_stack_trace(error)
                raise error

            raise RuntimeError(f"Неизвестна инструкция: {op}")

        return None

    # Public API методи
    def enable_debug(self) -> None:
        """Включва debug режим."""
        self.debug_mode = True

    def disable_debug(self) -> None:
        """Изключва debug режим."""
        self.debug_mode = False

    def enable_optimization(self) -> None:
        """Включва байткод оптимизации."""
        self.optimization_enabled = True

    def disable_optimization(self) -> None:
        """Изключва байткод оптимизации."""
        self.optimization_enabled = False

    def enable_profiling(self) -> None:
        """Включва профилиране на изпълнението."""
        self.profiler.enable_profiling()

    def disable_profiling(self) -> None:
        """Изключва профилирането."""
        self.profiler.disable_profiling()

    def set_trace(self, enabled: bool) -> None:
        """Включва/изключва VM трасинг."""
        self.profiler.set_trace(enabled)

    def trace(self, message: str) -> None:
        """Принтира трасинг съобщение ако е включен."""
        self.profiler.trace(message)

    def get_profile_report(self) -> str | None:
        """Връща профилиращ доклад."""
        return self.profiler.get_report()

    def get_cache_stats(self) -> dict[str, Any]:
        """Връща статистики на кеша."""
        return instruction_cache.get_stats()

    def clear_caches(self) -> None:
        """Изчиства всички кешове."""
        instruction_cache.clear()

    def _configure_bridge(self, bridge_type: str, setting: str, value: Any) -> None:
        """Конфигурира bridge параметри."""
        bridge_type = str(bridge_type).lower()
        setting = str(setting).lower()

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
            if bridge_type not in self._bridge_config:
                self._bridge_config[bridge_type] = {}
            self._bridge_config[bridge_type][setting] = value

    def cleanup_memory(self) -> dict[str, Any]:
        """Почиства паметта и връща статистики."""
        stats: dict[str, Any] = {}

        # Почистваме iterators
        before_iterators = len(self.iterators)
        self.iterators = []
        stats['iterators_cleaned'] = before_iterators

        # Почистваме loop_stack
        before_loops = len(self.loop_stack)
        self.loop_stack = []
        stats['loops_cleaned'] = before_loops

        # Използваме memory optimizer ако е наличен
        if self._memory_optimizer is not None:
            try:
                optimizer_stats = self._memory_optimizer.optimize_memory()
                stats['optimizer'] = optimizer_stats
            except Exception:
                pass

        # Force garbage collection
        import gc

        collected = gc.collect()
        stats['gc_collected'] = collected

        return stats
