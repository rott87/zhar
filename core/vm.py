import base64
import cmath
import json
import logging
import math
import os
import random
import time
from typing import Any

# Детерминистични операции
try:
    from .vm.deterministic import (
        DeterministicConfig,
        DeterministicRandom,
        DeterministicTime,
    )
except ImportError:
    # Fallback ако модулът не е наличен
    DeterministicConfig = None
    DeterministicRandom = None
    DeterministicTime = None

# Logger за VM операции
vm_logger = logging.getLogger("zhar.vm")
vm_logger.setLevel(getattr(logging, os.environ.get("ZHAR_VM_LOG", "WARNING").upper()))
if not vm_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
    vm_logger.addHandler(handler)

# Rust integration
try:
    from .rust_integration import (
        benchmark_rust_performance,
        create_rust_vm,
        get_optimization_status,
        is_rust_available,
    )

    RUST_ENABLED = is_rust_available()
    if RUST_ENABLED:
        vm_logger.info("🦀 ЖАР Rust Core активиран за повишена производителност")
except ImportError:
    RUST_ENABLED = False
    vm_logger.debug("ℹ️ ЖАР Rust Core не е наличен - използва се Python fallback")

from .bytecode import Code
from .exceptions import (
    ZharException,
    ZharIndexError,
    ZharKeyError,
    ZharRuntimeError,
    ZharSecurityError,
    ZharSourceLocation,
    ZharStackFrame,
    ZharTypeError,
    ZharVmError,
)
from .vm.value import Value, ValueKind
from .optimizer import ProfileData, bytecode_optimizer, instruction_cache

# VM Invariants - импорт с fallback за съвместимост
try:
    from .vm import invariants

    DEBUG_MODE = invariants.DEBUG_MODE
    MAX_STACK_SIZE = invariants.MAX_STACK_SIZE
    assert_stack_non_negative = invariants.assert_stack_non_negative
    assert_stack_size_limit = invariants.assert_stack_size_limit
    assert_stack_can_pop = invariants.assert_stack_can_pop
    assert_stack_can_peek = invariants.assert_stack_can_peek
    assert_call_stack_depth_limit = invariants.assert_call_stack_depth_limit
    assert_type_match = invariants.assert_type_match
    assert_types_match_binary = invariants.assert_types_match_binary
    assert_callable = invariants.assert_callable
    assert_ip_in_bounds = invariants.assert_ip_in_bounds
    get_type_tag = invariants.get_type_tag
    format_context = invariants.format_context
except ImportError:
    # Fallback ако invariants модулът не е наличен
    import os

    DEBUG_MODE = os.environ.get("ZHAR_VM_DEBUG", "0").lower() in ("1", "true", "yes")
    MAX_STACK_SIZE = 10000

    def assert_stack_non_negative(stack, context=""):
        pass

    def assert_stack_size_limit(stack, max_size=MAX_STACK_SIZE, context=""):
        if len(stack) > max_size:
            raise RuntimeError(f"Stack overflow: {max_size} elements. {context}")

    def assert_stack_can_pop(stack, count=1, operation="", context=""):
        if len(stack) < count:
            raise RuntimeError(
                f"Stack underflow: need {count}, have {len(stack)}. {context}"
            )

    def assert_stack_can_peek(stack, offset, operation="", context=""):
        if offset >= len(stack):
            raise IndexError(f"Stack peek out of range: offset {offset}. {context}")

    def assert_call_stack_depth_limit(frames, max_depth, context=""):
        if len(frames) > max_depth:
            raise RuntimeError(f"Call stack overflow: {max_depth} frames. {context}")

    def assert_type_match(value, expected_types, operation="", context=""):
        pass

    def assert_types_match_binary(
        left, right, allowed_combinations, operation="", context=""
    ):
        pass

    def assert_callable(value, operation="", context=""):
        pass

    def assert_ip_in_bounds(ip, code_length, context=""):
        pass

    def get_type_tag(value):
        return type(value).__name__

    def format_context(frame=None, ip=None, operation=""):
        return ""


# Exception classes for BREAK and CONTINUE
class BreakException(Exception):
    """Exception raised by BREAK statement to exit the innermost loop."""

    pass


class ContinueException(Exception):
    """Exception raised by CONTINUE statement to jump to the start of the innermost loop."""

    pass


class Frame:
    __slots__ = (
        "code",
        "current_line",
        "globals",
        "ip",
        "locals",
        "source_file",
        "stack",
        "_max_stack_size",
        "return_ip",
        "function_id",
        "function_name",
        "closure",
        "upvalues",
    )

    # Максимален размер на stack (за предотвратяване на неограничен растеж)
    # Използваме константата от invariants модула (дефинирана горе)
    MAX_STACK_SIZE = 10000  # Default, ще се използва от invariants модула ако е наличен

    def __init__(
        self,
        code: Code,
        vm_globals: dict[str, Any],
        vm_locals: dict[str, Any] | None = None,
        max_stack_size: int | None = None,
        return_ip: int | None = None,
        function_id: str | None = None,
        function_name: str | None = None,
        closure: dict[str, Any] | None = None,
        upvalues: dict[str, Any] | None = None,
    ):
        self.code = code
        self.ip = 0  # За нов frame започваме от 0, но може да се зададе entry_ip
        self.stack: list[Any] = []
        self.globals = vm_globals
        self.locals = vm_locals if vm_locals is not None else {}
        self.source_file = getattr(code, "filename", "<unknown>")
        self.current_line = 1
        self._max_stack_size = (
            max_stack_size if max_stack_size is not None else MAX_STACK_SIZE
        )

        # Call stack информация
        self.return_ip = return_ip  # IP където да се върнем след RETURN
        self.function_id = function_id or getattr(code, "name", "<unknown>")
        self.function_name = function_name or getattr(code, "name", "<module>")

        # Closure и upvalues (за closures и nested функции)
        self.closure = closure if closure is not None else {}
        self.upvalues = upvalues if upvalues is not None else {}

    def push(self, value: Any) -> None:
        """Добавя стойност към stack с проверка за размер."""
        if len(self.stack) >= self._max_stack_size:
            error = ZharVmError(
                f"Stack overflow: достигнат максимален размер от {self._max_stack_size} елемента. "
                f"Текущ размер: {len(self.stack)}"
            )
            error.location = self.get_location()
            raise error

        self.stack.append(value)

        # Memory tracking (ако е наличен)
        if (
            hasattr(self, '_vm')
            and self._vm
            and hasattr(self._vm, '_memory_tracker')
            and self._vm._memory_tracker
        ):
            self._vm._memory_tracker.track_stack_push(1)

    def pop(self) -> Any:
        """Премахва и връща последния елемент от stack."""
        if not self.stack:
            error = ZharVmError("Stack underflow: опит за изваждане от празен stack")
            error.location = self.get_location()
            raise error

        return self.stack.pop()

    def peek(self, offset: int = 0) -> Any:
        """Връща елемент от stack без да го премахва."""
        context = format_context(frame=self, ip=self.ip, operation=f"PEEK({offset})")

        # Debug: проверка за неотрицателна дължина
        if DEBUG_MODE:
            assert_stack_non_negative(self.stack, context)

        # Критична проверка: валиден offset
        assert_stack_can_peek(self.stack, offset, "PEEK", context)

        return self.stack[-(offset + 1)]

    def get_location(self) -> ZharSourceLocation:
        """Връща текущата позиция в кода."""
        function_name = getattr(self.code, "name", "<module>")
        return ZharSourceLocation(
            file=self.source_file,
            line=self.current_line,
            column=0,
            function=function_name,
        )

    def create_stack_frame(self) -> ZharStackFrame:
        """Създава stack frame за error reporting."""
        location = self.get_location()
        # Опит за извличане на код
        code_snippet = ""
        if hasattr(self.code, "source_lines") and self.current_line > 0:
            lines = getattr(self.code, "source_lines", [])
            if 0 <= self.current_line - 1 < len(lines):
                code_snippet = lines[self.current_line - 1].strip()

        return ZharStackFrame(
            location=location, locals=dict(self.locals), code_snippet=code_snippet
        )


class Function:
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
        # Намираме близки имена за предложения
        close_matches = []
        for available in available_names:
            if abs(len(available) - len(name)) <= 2:
                # Проста проверка за близки имена
                if (
                    available.lower().startswith(name[0].lower())
                    or name.lower() in available.lower()
                ):
                    close_matches.append(available)

        if close_matches:
            error.add_hint(f"Имахте предвид: {', '.join(close_matches[:3])}?")

    return error


class VM:
    __slots__ = (
        "frames",
        "observability",
        "iterators",
        "loop_stack",
        "debug_mode",
        "optimization_enabled",
        "profiling_enabled",
        "profile_data",
        "trace_enabled",
        "trace_instructions",
        "use_optimized_vm",
        "_optimized_vm",
        "_profiled_vm",
        "rust_enabled",
        "rust_vm",
        "builtins",
        "_bridge_config",
        "_bridge_timeout",
        "_memory_profiler",
        "_memory_profiling_enabled",
        "sandbox_config",
        "ffi",
        "step_limit",
        "steps",
        "max_memory_bytes",
        "_memory_tracker",
        "max_stack_size",
        "max_call_depth",
        "_max_frames",
        "_memory_optimizer",
        "_frame_pool",
    )

    def __init__(self):
        self.frames: list[Frame] = []
        # Initialize std loader integration
        try:
            from .vm_import import register_import_in_vm

            register_import_in_vm(self)
        except ImportError:
            # Fallback if vm_import not available
            pass

        # Initialize observability
        try:
            from .observability import get_observability

            self.observability = get_observability()
        except ImportError:
            self.observability = None

        self.iterators: list = []  # Stack за итератори
        self.loop_stack: list[tuple[int, int]] = (
            []
        )  # Stack за цикли: (loop_start, loop_end)
        self.debug_mode = False
        self.optimization_enabled = True
        self.profiling_enabled = False
        self.profile_data: ProfileData | None = None
        self.trace_enabled = False  # Ново за 1.9
        self.trace_instructions = 0  # Брояч на изпълнени инструкции

        # VM debug режими
        self.vm_trace = os.environ.get("ZHAR_VM_TRACE", "0").lower() in (
            "1",
            "true",
            "yes",
        )
        vm_checks_env = os.environ.get("ZHAR_VM_CHECKS", "default")
        self.vm_checks = vm_checks_env.lower() if vm_checks_env else "default"

        # Интеграция с оптимизирания VM
        self.use_optimized_vm = True  # Използвай оптимизирания VM ако е наличен
        self._optimized_vm = None
        self._profiled_vm = None
        try:
            from .vm_optimized import OptimizedVM

            self._optimized_vm = OptimizedVM()
            vm_logger.debug("✅ Оптимизиран VM активиран")
        except ImportError:
            self.use_optimized_vm = False
            vm_logger.debug(
                "ℹ️ Оптимизиран VM не е наличен - използва се стандартния VM"
            )

        # Интеграция с профилирания VM (ако е наличен)
        try:
            from .vm_profiled import ProfiledVM

            self._profiled_vm = ProfiledVM()
            self._profiled_vm.enable_profiling()
            vm_logger.debug("✅ Профилиран VM активиран")
        except ImportError:
            vm_logger.debug("ℹ️ Профилиран VM не е наличен")

        # Rust integration
        self.rust_enabled = RUST_ENABLED
        self.rust_vm = None
        if self.rust_enabled:
            try:
                vm_logger.info("🦀 Инициализиране на Rust VM backend...")
                self.rust_vm = create_rust_vm()
                vm_logger.info("✅ Rust VM backend активиран успешно")
            except (ImportError, RuntimeError) as e:
                vm_logger.warning("⚠️ Грешка при инициализиране на Rust VM: %s", e)
                self.rust_enabled = False

        # Проверяваме дали да използваме lazy builtins
        import os

        use_lazy_builtins = os.environ.get("ZHAR_LAZY_BUILTINS", "1").lower() in (
            "1",
            "true",
            "yes",
        )

        if use_lazy_builtins:
            try:
                from .vm_builtins_lazy import LazyBuiltinsDict

                self.builtins = LazyBuiltinsDict(self)
                vm_logger.debug("✅ Lazy builtins активирани")
            except ImportError:
                vm_logger.debug(
                    "ℹ️ Lazy builtins не са налични - използва се стандартния подход"
                )
                use_lazy_builtins = False

        if not use_lazy_builtins:
            # Стандартен подход - зареждаме всички builtins веднага
            self.builtins = {
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "sqrt": math.sqrt,
                "abs": abs,
                "log": math.log,
                "ln": math.log,
                "log10": math.log10,
                "exp": math.exp,
                "pow": pow,
                "корен": math.sqrt,
                "Print": print,
                "Печат": print,
                "Печати": print,
                "печат": print,  # lowercase variant
                "покажи": print,
                "четене": input,  # Вход от потребителя
                "вход": input,  # Алтернативно име
                "истина": True,
                "лъжа": False,
                "Цяло": int,
                "Закръгли": round,
                "Случайно": self._random_func,
                "СлучайноЦяло": lambda a, b: int(self._randint_func(int(a), int(b))),
                "Дължина": lambda s: (len(s) if hasattr(s, "__len__") else len(str(s))),
                "Подниз": lambda s, a, b=None: str(s)[
                    int(a) : int(a) + int(b) if b is not None else None
                ],
                "Индекс": lambda s, x: (
                    str(s).find(str(x)) if isinstance(x, str) else str(s)[int(x)]
                ),
                "Диапазон": self._range_like,
                "Сега": lambda: int(self._time_func_ms()),
                "Спи": lambda ms: time.sleep(float(ms) / 1000.0),
                "pi": math.pi,
                "e": math.e,
                "π": math.pi,
                "ℯ": math.e,
                # Rust integration builtin functions
                "_rust_info": lambda: (
                    get_optimization_status()
                    if self.rust_enabled
                    else {"error": "Rust не е наличен"}
                ),
                "_rust_benchmark": lambda iters=10000: (
                    benchmark_rust_performance(int(iters))
                    if self.rust_enabled
                    else {"error": "Rust не е наличен"}
                ),
            }

        # ---- Native Kernels ускорение ----
        try:
            from core.rt.kernels import KERNELS_INSTANCE

            self.builtins["KERNELS"] = KERNELS_INSTANCE
        except ImportError:
            # Fallback - създаваме прост kernels клас ако native не е наличен
            class FallbackKernels:
                backend = "python"

                def matmul(self, A: Any, B: Any) -> Any:
                    try:
                        import numpy as np

                        return np.asarray(A, dtype=np.float32) @ np.asarray(
                            B, dtype=np.float32
                        )
                    except ImportError as exc:
                        raise RuntimeError(
                            "NumPy не е налично за матрично умножение"
                        ) from exc

                def relu(self, X: Any) -> Any:
                    try:
                        import numpy as np

                        X = np.asarray(X, dtype=np.float32)
                        X[X < 0] = 0
                        return X
                    except ImportError as exc:
                        raise RuntimeError(
                            "NumPy не е налично за ReLU операция"
                        ) from exc

                def info(self) -> dict[str, Any]:
                    return {"backend": "python", "native_available": False}

            self.builtins["KERNELS"] = FallbackKernels()

        # ---- stdlib fast-path: низове и списъци ----
        self.builtins.update(
            {
                # Низове
                "Съедини": lambda xs, sep="": str(sep).join(
                    [str(x) for x in (xs if isinstance(xs, (list, tuple)) else [xs])]
                ),
                "Раздели": lambda s, sep=None: str(s).split(sep),
                "Замени": lambda s, old, new, count=None: (
                    str(s).replace(str(old), str(new), int(count))
                    if count is not None
                    else str(s).replace(str(old), str(new))
                ),
                "КъмНиз": str,
                "Подстрижи": lambda s: str(s).strip(),
                "ЗапочваС": lambda s, pref: str(s).startswith(str(pref)),
                "СвършваС": lambda s, suf: str(s).endswith(str(suf)),
                "ГорниБукви": lambda s: str(s).upper(),
                "ДолниБукви": lambda s: str(s).lower(),
                "Заглавни": lambda s: str(s).title(),
                "Брой": lambda s, sub: str(s).count(str(sub)),
                "Обръщане": lambda s: (
                    str(s)[::-1] if isinstance(s, str) else list(reversed(list(s)))
                ),
                # Списъци
                "Списък": lambda *xs: list(xs),
                "Елемент": lambda xs, i: xs[int(i)],
                "Задай": lambda xs, i, v: (xs.__setitem__(int(i), v) or v),
                "Добави": lambda xs, v: (xs.append(v) or len(xs)),
                "Премахни": lambda xs, i: xs.pop(int(i)),
                "Слей": lambda a, b: list(a) + list(b),
                "Клонирай": list,
                "Сортирай": lambda xs: sorted(xs),
                "Уникални": lambda xs: list(dict.fromkeys(list(xs))),
                "Реверсирай": lambda xs: (
                    list(reversed(list(xs)))
                    if not isinstance(xs, str)
                    else str(xs)[::-1]
                ),
                "Сума": lambda xs: (
                    sum(xs) if not any(isinstance(x, (str, bytes)) for x in xs) else 0
                ),
                "Средно": lambda xs: (
                    (sum(xs) / len(xs))
                    if (
                        len(xs) > 0 and not any(isinstance(x, (str, bytes)) for x in xs)
                    )
                    else 0
                ),
            }
        )

        # помощна константа за градуси→радиани
        if not use_lazy_builtins:
            self.builtins.setdefault("_DEG", 3.141592653589793 / 180.0)
            # формат на време
            self.builtins.setdefault(
                "ФорматирайДата",
                lambda ms: __import__("time").strftime(
                    "%Y-%m-%d %H:%M:%S",
                    __import__("time").localtime(float(ms) / 1000.0),
                ),
            )

        # ---- Файлова система (sandbox) ----
        def _fs_root() -> str:
            return os.path.abspath(os.getenv("ZHAR_FS_ROOT", os.getcwd()))

        def _assert_in_root(path: str) -> str:
            root = _fs_root()
            p = os.path.abspath(path)
            # Защита срещу излизане извън root
            if os.path.commonpath([p, root]) != root:
                raise RuntimeError(
                    f"FS sandbox: излизане извън разрешения корен {root}"
                )
            return p

        def _read_text(path: str, max_kb: int = 256) -> str:
            p = _assert_in_root(path)
            max_bytes = int(max_kb) * 1024
            size = os.path.getsize(p) if os.path.exists(p) else 0
            if size > max_bytes:
                raise RuntimeError("FS sandbox: файлът е твърде голям")
            with open(p, encoding="utf-8") as f:
                return f.read()

        def _write_text(path: str, text: Any, max_kb: int = 256) -> int:
            p = _assert_in_root(path)
            data = str(text)
            if len(data.encode("utf-8")) > int(max_kb) * 1024:
                raise RuntimeError("FS sandbox: твърде голям запис")
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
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
                raise RuntimeError(f"Не може да се създаде директория: {e}") from e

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
                raise RuntimeError(f"Не може да се изтрие файл/директория: {e}") from e

        def _get_file_info(path: str) -> dict:
            p = _assert_in_root(path)
            if not os.path.exists(p):
                raise RuntimeError(f"Файлът '{path}' не съществува")
            stat = os.stat(p)
            return {
                "размер": stat.st_size,
                "модифициран": int(stat.st_mtime * 1000),
                "създаден": int(stat.st_ctime * 1000),
                "тип": ("директория" if os.path.isdir(p) else "файл"),
            }

        self.builtins.update(
            {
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
            }
        )

        # ---- std/time/ модул ----
        import datetime

        self.builtins.update(
            {
                # Основни time функции
                "СегаТочно": lambda: int(self._time_func_ms()),  # милисекунди от epoch
                "УниксВреме": lambda: int(self._time_func_s()),  # секунди от epoch
                "ФорматирайВреме": lambda timestamp, fmt="%Y-%m-%d %H:%M:%S": (
                    datetime.datetime.fromtimestamp(
                        float(timestamp) / 1000
                        if timestamp > 1e10
                        else float(timestamp)
                    ).strftime(str(fmt))
                ),
                "ПарсирайВреме": lambda time_str, fmt="%Y-%m-%d %H:%M:%S": (
                    int(
                        datetime.datetime.strptime(str(time_str), str(fmt)).timestamp()
                        * 1000
                    )
                ),
                "СпиМилисекунди": lambda ms: time.sleep(float(ms) / 1000.0),
                "СпиСекунди": lambda s: time.sleep(float(s)),
                # Помощни функции
                "МилисекундиВСекунди": lambda ms: float(ms) / 1000.0,
                "СекундиВМилисекунди": lambda s: int(float(s) * 1000),
                # Хронометър функции
                "НовХронометър": lambda: {"начало": int(self._time_func_ms())},
                "ИзмериХронометър": lambda хр: int(self._time_func_ms()) - хр["начало"],
                "РестартирайХронометър": lambda хр: (
                    хр.update({"начало": int(self._time_func_ms())}) or хр
                ),
            }
        )

        # ---- std/crypto/ модул ----
        import hashlib

        def _sha256(data):
            if isinstance(data, str):
                data = data.encode("utf-8")
            elif isinstance(data, (list, tuple)):
                data = str(data).encode("utf-8")
            else:
                data = str(data).encode("utf-8")
            return hashlib.sha256(data).hexdigest()

        def _base64_encode(data):
            if isinstance(data, str):
                data = data.encode("utf-8")
            else:
                data = str(data).encode("utf-8")
            return base64.b64encode(data).decode("ascii")

        def _base64_decode(data):
            try:
                return base64.b64decode(str(data)).decode("utf-8")
            except Exception as e:
                raise RuntimeError(f"Грешка при Base64 декодиране: {e}") from e

        self.builtins.update(
            {
                "SHA256": _sha256,
                "Base64Кодирай": _base64_encode,
                "Base64Декодирай": _base64_decode,
            }
        )

        # ---- std/formats/ модул (JSON) ----

        def _json_parse(text):
            try:
                return json.loads(str(text))
            except json.JSONDecodeError as e:
                raise RuntimeError(f"Грешка при парсиране на JSON: {e}") from e

        def _json_stringify(obj):
            try:
                return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
            except TypeError as e:
                raise RuntimeError(f"Грешка при сериализиране на JSON: {e}") from e

        self.builtins.update(
            {
                "JSONПарсирай": _json_parse,
                "JSONСериализирай": _json_stringify,
            }
        )

        # ---- std/errors/ модул - Exception класове ----

        # Exception constructors като builtin функции
        self.builtins.update(
            {
                "Грешка": lambda msg="": create_zhar_exception("Грешка", str(msg)),
                "ГрешкаТип": lambda msg="", expected="", got="": create_zhar_exception(
                    "ГрешкаТип",
                    str(msg),
                    expected_type=str(expected),
                    got_type=str(got),
                ),
                "ГрешкаСтойност": lambda msg="", value=None: create_zhar_exception(
                    "ГрешкаСтойност", str(msg), value=value
                ),
                "ГрешкаИндекс": lambda msg="", index=None, bounds=None: create_zhar_exception(
                    "ГрешкаИндекс", str(msg), index=index, bounds=bounds
                ),
                "ГрешкаКлюч": lambda msg="", key=None: create_zhar_exception(
                    "ГрешкаКлюч", str(msg), key=key
                ),
                "ГрешкаФайл": lambda msg="", path="", op="": create_zhar_exception(
                    "ГрешкаФайл", str(msg), path=str(path), operation=str(op)
                ),
            }
        )

        # ---- PHP bridge builtins ----

        # Note: PHP and Ruby bridges temporarily removed

        # ---- Модулна система (1.8) ----
        from .modules import импортирай, инфо_модул, модули, презареди

        self.builtins.update(
            {
                "импортирай": lambda name: импортирай(name, self),
                "презареди": lambda name: презареди(name, self),
                "модули": модули,
                "инфо_модул": инфо_модул,
            }
        )

        # ---- ML и MLX модули (ДОНО система) ----
        try:
            from .ml import SGD as MLSGD
            from .ml import Activation as MLActivation
            from .ml import Dense as MLDense
            from .ml import MSELoss as MLMSELoss
            from .ml import Sequential as MLSequential
            from .ml import Tensor as MLTensor

            self.builtins.update(
                {
                    "ML": {
                        "Тензор": MLTensor,
                        "Плътен": MLDense,
                        "Активация": MLActivation,
                        "Последователен": MLSequential,
                        "МСЕЗагуба": MLMSELoss,
                        "СГД": MLSGD,
                        "покажи": lambda tensor: __import__(
                            "core.ml", fromlist=["покажи"]
                        ).покажи(tensor),
                        "прогноза": lambda model, inputs: __import__(
                            "core.ml", fromlist=["прогноза"]
                        ).прогноза(model, inputs),
                    }
                }
            )

            # MLX модул само ако ML е достъпен
            from .mlx import Axiom as MLXAxiom
            from .mlx import ProofSketch as MLXProofSketch
            from .mlx import SemanticLoss as MLXSemanticLoss
            from .mlx import TrainerWithAxioms as MLXTrainer
            from .mlx import (
                Аксиома_Линейност,
                Аксиома_Монотонност,
                Аксиома_Ограниченост,
                Аксиома_Паритет,
                Аксиома_Положителност,
            )

            self.builtins.update(
                {
                    "MLX": {
                        "Аксиома": MLXAxiom,
                        "Доказателствен_Скица": MLXProofSketch,
                        "Семантична_Загуба": MLXSemanticLoss,
                        "Треньор_с_Аксиоми": MLXTrainer,
                        "Аксиома_Паритет": Аксиома_Паритет,
                        "Аксиома_Монотонност": Аксиома_Монотонност,
                        "Аксиома_Линейност": Аксиома_Линейност,
                        "Аксиома_Положителност": Аксиома_Положителност,
                        "Аксиома_Ограниченост": Аксиома_Ограниченост,
                    }
                }
            )

        except ImportError:
            # Ако няма NumPy или други зависимости
            self.builtins.update(
                {
                    "ML": {
                        "достъпно": False,
                        "причина": "липсват зависимости (numpy)",
                    },
                    "MLX": {
                        "достъпно": False,
                        "причина": "липсва базов ML модул",
                    },
                }
            )

        # ---- Профилиране и оптимизации (1.8) ----
        # Тези функции се добавят и при lazy builtins
        if use_lazy_builtins:
            # При lazy builtins тези функции вече са добавени в _initialize_lazy
            pass
        else:
            self.builtins.update(
                {
                    "ВключиОптимизации": self.enable_optimization,
                    "ИзключиОптимизации": self.disable_optimization,
                    "ВключиПрофилиране": self.enable_profiling,
                    "ИзключиПрофилиране": self.disable_profiling,
                    "ПрофилиращДоклад": self.get_profile_report,
                    "СтатистикиКеш": self.get_cache_stats,
                    "ИзчистиКешове": self.clear_caches,
                    # Memory profiling функции
                    "ВключиПрофилиранеПамет": self.enable_memory_profiling,
                    "ИзключиПрофилиранеПамет": self.disable_memory_profiling,
                    "СнимкаПамет": self.take_memory_snapshot,
                    "ДокладПамет": self.get_memory_report,
                }
            )

        # ---- Unified Bridge API (Sprint 4) ----
        self.builtins.update(
            {
                "Извикай": None,  # Bridge support temporarily disabled
                "Настрой": self._configure_bridge,
            }
        )

        # ---- Bridge configuration attributes ----
        self._bridge_config = {}
        self._bridge_timeout = {}

        # ---- Memory Profiler интеграция ----
        self._memory_profiling_enabled = False
        try:
            from .vm_memory_profiler import get_memory_profiler

            self._memory_profiler = get_memory_profiler()
            # Проверяваме environment variable за автоматично включване
            import os

            if os.environ.get("ZHAR_MEMORY_PROFILING", "").lower() in (
                "1",
                "true",
                "yes",
            ):
                self.enable_memory_profiling()
        except ImportError:
            self._memory_profiler = None
            vm_logger.debug("ℹ️ Memory profiler не е наличен")

        # ---- Memory Optimizer интеграция ----
        self._memory_optimizer = None
        self._frame_pool = None
        try:
            from .memory_optimizer import get_memory_optimizer

            self._memory_optimizer = get_memory_optimizer()

            # Създаваме pool за frames
            def create_frame():
                from .bytecode import Code

                code = Code([], [], name="pooled")
                return Frame(code, self.builtins, max_stack_size=self.max_stack_size)

            self._frame_pool = self._memory_optimizer.create_pool(
                "frames", create_frame, initial_size=10, max_size=100
            )
            vm_logger.debug("✅ Memory optimizer интегриран")
        except ImportError:
            vm_logger.debug("ℹ️ Memory optimizer не е наличен")

        # Максимален брой frames (за предотвратяване на неограничен растеж)
        # Използваме константата от invariants модула
        try:
            from .vm import invariants

            self.max_call_depth = invariants.MAX_CALL_STACK_DEPTH
        except (ImportError, AttributeError):
            self.max_call_depth = 10000  # Default стойност според спецификацията

        # За съвместимост със стария код
        self._max_frames = self.max_call_depth

        # Конфигурация за максимален размер на stack (по подразбиране 1e6 или по-малко според RAM)
        # Може да се променя чрез environment variable или runtime конфигурация
        import os

        max_stack_size_env = os.environ.get("ZHAR_MAX_STACK_SIZE")
        if max_stack_size_env:
            try:
                self.max_stack_size = int(float(max_stack_size_env))
            except ValueError:
                self.max_stack_size = int(1e6)  # Default: 1,000,000
        else:
            self.max_stack_size = int(1e6)  # Default: 1,000,000

        # Step limit (лимит на изпълнените инструкции) - защита от безкрайни цикли
        step_limit_env = os.environ.get("ZHAR_STEP_LIMIT")
        safe_vm = os.environ.get("ZHAR_SAFE_VM", "0").lower() in ("1", "true", "yes")
        no_step_limit = os.environ.get("ZHAR_NO_STEP_LIMIT", "0").lower() in (
            "1",
            "true",
            "yes",
        )

        if no_step_limit:
            self.step_limit = None  # Без лимит
        elif step_limit_env:
            try:
                self.step_limit = int(float(step_limit_env))
            except ValueError:
                self.step_limit = int(1e7)  # Default: 10,000,000
        elif safe_vm:
            self.step_limit = int(1e6)  # Safe режим: 1,000,000 стъпки
        else:
            self.step_limit = int(1e7)  # Default: 10,000,000 стъпки

        self.steps = 0  # Брояч на изпълнените инструкции

        # Memory limit конфигурация
        max_memory_bytes_env = os.environ.get("ZHAR_MAX_MEMORY_BYTES")
        if max_memory_bytes_env:
            try:
                self.max_memory_bytes = int(float(max_memory_bytes_env))
            except ValueError:
                self.max_memory_bytes = None  # Без лимит по подразбиране
        else:
            self.max_memory_bytes = (
                None  # По подразбиране без лимит (може да се зададе по-късно)
            )

        # Memory tracking
        self._memory_tracker = None
        try:
            from .vm.memory_tracker import MemoryTracker

            self._memory_tracker = MemoryTracker(self.max_memory_bytes)
        except ImportError:
            vm_logger.debug("ℹ️ Memory tracker не е наличен")

        # FFI и Sandbox конфигурация
        import os

        no_fs = os.environ.get("ZHAR_NO_FS", "0").lower() in ("1", "true", "yes")
        no_net = os.environ.get("ZHAR_NO_NET", "0").lower() in ("1", "true", "yes")
        sandbox_mode = os.environ.get("ZHAR_SANDBOX", "0").lower() in (
            "1",
            "true",
            "yes",
        )

        if sandbox_mode:
            # Пълен sandbox режим
            from .vm.ffi import SandboxConfig

            self.sandbox_config = SandboxConfig.sandbox_mode()
        else:
            from .vm.ffi import SandboxConfig

            self.sandbox_config = SandboxConfig(
                no_fs=no_fs,
                no_net=no_net,
                no_subprocess=True,  # Винаги забранен subprocess по подразбиране
                no_system=True,  # Винаги забранен system по подразбиране
            )

        # Инициализиране на FFI
        try:
            from .vm.ffi import FFI

            self.ffi = FFI(self.sandbox_config)
            vm_logger.debug("✅ FFI слой активиран")
        except ImportError:
            vm_logger.debug("ℹ️ FFI модул не е наличен")
            self.ffi = None

        # Safe VM конфигурация (може да се override от CLI)
        try:
            from .vm.safe_config import SafeVMConfig

            safe_config = SafeVMConfig.from_env()
            # Не прилагаме автоматично safe режим, само ако е изрично зададен
            # Конфигурацията може да се приложи по-късно от CLI
            self._safe_config = safe_config
        except ImportError:
            self._safe_config = None

        # Детерминистична конфигурация
        random_seed_env = os.environ.get("ZHAR_RANDOM_SEED")
        fixed_time_env = os.environ.get("ZHAR_FIXED_TIME")
        locale_env = os.environ.get("ZHAR_LOCALE")

        random_seed = None
        if random_seed_env:
            try:
                random_seed = int(random_seed_env)
            except ValueError:
                random_seed = None

        fixed_time = None
        if fixed_time_env:
            try:
                fixed_time = float(fixed_time_env)
            except ValueError:
                fixed_time = None

        if DeterministicConfig:
            self.deterministic_config = DeterministicConfig(
                random_seed=random_seed, fixed_time=fixed_time, locale=locale_env
            )
            # Използваме детерминистичния random вместо системния
            self._deterministic_random = self.deterministic_config.random
            self._deterministic_time = self.deterministic_config.time
        else:
            self.deterministic_config = None
            self._deterministic_random = None
            self._deterministic_time = None

        # ---- Мост към NumPy (ако е наличен) + разширени мат. примитиви ----
        _np = None
        try:
            import numpy as _np

            # have_numpy = True  # Removed unused variable
            self.builtins.update(
                {
                    "ИмаNumPy": lambda: True,
                    "Вектор": lambda *xs: _np.array(xs, dtype=float),
                    "Матрица": lambda rows: _np.array(rows, dtype=float),
                    "Форма": lambda a: list(_np.shape(a)),
                    "Т": _np.transpose,
                    "Транспонирай": _np.transpose,
                    "Норма": lambda a: float(_np.linalg.norm(a)),
                    "СкалярноПроизведение": lambda a, b: (
                        float(_np.vdot(a, b))
                        if _np.ndim(a) == _np.ndim(b) == 1
                        else float(_np.sum(_np.multiply(a, b)))
                    ),
                    "Детерминанта": lambda a: float(_np.linalg.det(a)),
                    "Обърни": _np.linalg.inv,
                    "Ранг": lambda a: int(_np.linalg.matrix_rank(a)),
                    "РешиЛин": _np.linalg.solve,
                    "СумаЕл": lambda a: float(_np.sum(a)),
                    "МаксЕл": lambda a: float(_np.max(a)),
                    "МинЕл": lambda a: float(_np.min(a)),
                    "СлучайноНормално": lambda mu=0.0, sigma=1.0: self._numpy_random_normal(
                        float(mu), float(sigma)
                    ),
                }
            )
        except ImportError:
            self.builtins.setdefault("ИмаNumPy", lambda: False)

            def _transpose(m):
                return (
                    [[m[j][i] for j in range(len(m))] for i in range(len(m[0]))]
                    if m and hasattr(m[0], "__len__")
                    else m
                )

            def _dot(a, b):
                return sum(a[i] * b[i] for i in range(len(a)))

            def _norm(a):
                return (sum(x * x for x in a)) ** 0.5

            def _det(m):
                n = len(m)
                if n == 2:
                    (a, b), (c, d) = m
                    return a * d - b * c
                if n == 3:
                    a, b, c = m[0]
                    d, e, f = m[1]
                    g, h, i = m[2]
                    return (
                        a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
                    )
                raise NotImplementedError("Детерминанта без NumPy: само 2x2/3x3")

            def _solve_2x2(A, b):
                if len(A) == 2 and len(A[0]) == 2 and len(b) == 2:
                    (a, b1), (c, d) = A
                    e, f = b
                    det = a * d - b1 * c
                    if det == 0:
                        raise ZeroDivisionError("Сингулярна матрица")
                    return [(e * d - b1 * f) / det, (a * f - e * c) / det]
                raise NotImplementedError("РешиЛин без NumPy: само 2x2")

            self.builtins.update(
                {
                    "Вектор": lambda *xs: [float(x) for x in xs],
                    "Матрица": lambda rows: [[float(x) for x in r] for r in rows],
                    "Форма": lambda a: (
                        [len(a), len(a[0])]
                        if a and hasattr(a[0], "__len__")
                        else [len(a)]
                    ),
                    "Транспонирай": _transpose,
                    "Т": _transpose,
                    "Норма": _norm,
                    "СкалярноПроизведение": _dot,
                    "Детерминанта": _det,
                    "РешиЛин": _solve_2x2,
                    "СумаЕл": lambda a: (
                        sum(sum(r) for r in a)
                        if a and hasattr(a[0], "__len__")
                        else sum(a)
                    ),
                    "МаксЕл": lambda a: (
                        max(max(r) for r in a)
                        if a and hasattr(a[0], "__len__")
                        else max(a)
                    ),
                    "МинЕл": lambda a: (
                        min(min(r) for r in a)
                        if a and hasattr(a[0], "__len__")
                        else min(a)
                    ),
                }
            )
        self.builtins.update(
            {
                "Компл": lambda a, b=0.0: complex(a, b),
                "Ре": lambda z: float((z).real),
                "Им": lambda z: float((z).imag),
                "Конюгат": lambda z: (z).conjugate(),
                "Аргумент": lambda z: float(cmath.phase(z)),
                "sinh": math.sinh,
                "cosh": math.cosh,
                "tanh": math.tanh,
                "asinh": math.asinh,
                "acosh": math.acosh,
                "atanh": math.atanh,
                "atan2": math.atan2,
                "hypot": math.hypot,
                "deg2rad": lambda x: float(x) * (math.pi / 180.0),
                "rad2deg": lambda x: float(x) * (180.0 / math.pi),
                "tau": (math.tau if hasattr(math, "tau") else 2 * math.pi),
                "Inf": float("inf"),
                "NaN": float("nan"),
                "Gamma": math.gamma,
                "Beta": lambda x, y: math.gamma(x) * math.gamma(y) / math.gamma(x + y),
                "Erf": getattr(
                    math,
                    "erf",
                    lambda _: (_ for _ in ()).throw(RuntimeError("math.erf липсва")),
                ),
                "Erfc": getattr(
                    math,
                    "erfc",
                    lambda _: (_ for _ in ()).throw(RuntimeError("math.erfc липсва")),
                ),
                "Комбинации": (
                    lambda n, k: (
                        math.comb(int(n), int(k))
                        if hasattr(math, "comb")
                        else (
                            math.factorial(int(n))
                            // (
                                math.factorial(int(k)) * math.factorial(int(n) - int(k))
                            )
                        )
                    )
                ),
            }
        )

    def _add_stack_trace(self, error: ZharException):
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

    def _random_func(self) -> float:
        """Детерминистична random функция."""
        if self._deterministic_random:
            return self._deterministic_random.random()
        return random.random()

    def _randint_func(self, a: int, b: int) -> int:
        """Детерминистична randint функция."""
        if self._deterministic_random:
            return self._deterministic_random.randint(a, b)
        return random.randint(a, b)

    def _time_func_ms(self) -> int:
        """Детерминистична time функция в милисекунди."""
        if self._deterministic_time:
            return int(self._deterministic_time.time() * 1000)
        return int(time.time() * 1000)

    def _time_func_s(self) -> int:
        """Детерминистична time функция в секунди."""
        if self._deterministic_time:
            return int(self._deterministic_time.time())
        return int(time.time())

    def _vm_trace_instruction(
        self, fr: Frame, ip: int, op: str, arg: Any, stack_before: list
    ) -> None:
        """Печата VM trace информация за инструкция."""
        if self.vm_trace:
            stack_after = list(fr.stack) if fr.stack else []
            print(f"[VM-TRACE] IP={ip} OPCODE={op} ARG={arg}")
            print(f"[VM-TRACE]   STACK_BEFORE={stack_before}")
            print(f"[VM-TRACE]   STACK_AFTER={stack_after}")

    def _numpy_random_normal(self, mu: float, sigma: float) -> float:
        """Детерминистична NumPy random.normal функция."""
        try:
            import numpy as np

            if self._deterministic_random:
                # Използваме детерминистичен random за seed на NumPy
                np_state = np.random.get_state()
                # Генерираме seed от детерминистичния random
                seed = int(self._deterministic_random.random() * 2**31)
                np.random.seed(seed)
                result = float(np.random.normal(mu, sigma))
                np.random.set_state(np_state)
                return result
            else:
                return float(np.random.normal(mu, sigma))
        except ImportError:
            raise RuntimeError("NumPy не е наличен")

    @staticmethod
    def truth(x: Any) -> bool:
        return not (x is None or x in {0, ""} or x is False)

    @staticmethod
    def _range_like(a: Any, b: Any, step: Any = 1) -> list[int]:
        a = int(a)
        b = int(b)
        step = int(step)
        out = []
        x = a
        if step == 0:
            raise ValueError("Диапазон: стъпка 0")
        if step > 0:
            while x < b:
                out.append(x)
                x += step
        else:
            while x > b:
                out.append(x)
                x += step
        return out

    def set_trace(self, enabled: bool):
        """Включва/изключва VM трасинг (ЖАР 1.9)."""
        self.trace_enabled = enabled
        if enabled:
            self.trace_instructions = 0
            vm_logger.info("VM трасинг включен")
        else:
            vm_logger.info("VM трасинг изключен")

    def trace(self, message: str):
        """Принтира трасинг съобщение ако е включен."""
        if self.trace_enabled:
            self.trace_instructions += 1
            vm_logger.debug("[TRACE #%04d] %s", self.trace_instructions, message)

    def run(self, code: Code) -> Any:
        # Нулиране на step counter при ново изпълнение
        self.steps = 0

        # Reset memory tracker ако е наличен
        if self._memory_tracker:
            self._memory_tracker.reset()

        # Трасинг започва (ЖАР 1.9)
        if self.trace_enabled:
            self.trace(f"Започвам изпълнение на код с {len(code.instrs)} инструкции")
            if self.step_limit:
                self.trace(f"Step limit: {self.step_limit}")
            if self._memory_tracker and self.max_memory_bytes:
                self.trace(f"Memory limit: {self.max_memory_bytes} bytes")

        # Верифицирай bytecode преди изпълнение
        try:
            from .vm.verifier import verify_bytecode, VerificationError

            verification_errors = verify_bytecode(code)
            if verification_errors:
                # Ако има verification грешки, не стартираме VM
                error_messages = []
                for verr in verification_errors:
                    error_msg = f"Verification error при инструкция {verr.instruction_offset} ({verr.instruction.op if verr.instruction else 'unknown'}): {verr.message}"
                    error_messages.append(error_msg)

                error = ZharVmError(
                    f"Compile/verification error: {len(verification_errors)} грешки намерени:\n"
                    + "\n".join(f"  - {msg}" for msg in error_messages)
                )
                if self.frames:
                    error.location = self.frames[-1].get_location()
                else:
                    # Създаваме location от code
                    from .exceptions import ZharSourceLocation

                    error.location = ZharSourceLocation(
                        file=getattr(code, "filename", "<unknown>"),
                        line=0,
                        column=0,
                        function=getattr(code, "name", "<module>"),
                    )
                self._add_stack_trace(error)
                raise error
        except ImportError:
            # Ако verifier модулът не е наличен, пропускаме verification
            vm_logger.debug(
                "ℹ️ Bytecode verifier не е наличен - пропускаме verification"
            )

        # Rust acceleration ако е налично
        if self.rust_enabled and self.rust_vm:
            try:
                # За сега използваме Python fallback, но в бъдеще тук
                # ще има директно изпълнение през Rust VM
                vm_logger.debug("🦀 Rust VM готов за ускорение")
            except (ImportError, RuntimeError) as e:
                vm_logger.warning("⚠️ Rust VM грешка, използвам Python fallback: %s", e)

        # Започни профилиране ако е разрешено
        start_time = None
        if self.profiling_enabled:
            self.profile_data = ProfileData()
            start_time = time.time()

        # Оптимизирай кода ако е разрешено
        if self.optimization_enabled:
            code = bytecode_optimizer.optimize(code)

            # Опит за използване на оптимизирания VM
            if self.use_optimized_vm and self._optimized_vm:
                try:
                    result = self._optimized_vm.execute(code)
                    if self.profiling_enabled and start_time:
                        elapsed = time.time() - start_time
                        vm_logger.debug(
                            "⏱️ Изпълнение завършено за %.4f секунди", elapsed
                        )
                    return result
                except (RuntimeError, NotImplementedError) as e:
                    # Fallback към стандартния VM ако оптимизираният не поддържа операция
                    vm_logger.debug("⚠️ Оптимизиран VM fallback: %s", e)
                    # Продължаваме със стандартния VM

        # Профилирането вече е инициализирано горе

        exec_globals: dict[str, Any] = dict(self.builtins)
        frame = Frame(
            code,
            exec_globals,
            max_stack_size=self.max_stack_size,
            return_ip=None,  # Първият frame няма return_ip
            function_name=getattr(code, "name", "<module>"),
        )
        frame._vm = self  # Референция към VM за memory tracking
        self.frames.append(frame)
        try:
            result = self._exec_frame(frame)

            # Завърши профилирането
            if self.profiling_enabled and self.profile_data and start_time is not None:
                self.profile_data.execution_time = time.time() - start_time

            return result
        except ZharException as e:
            if self.debug_mode:
                vm_logger.debug("Debug mode error: %s", e)
            raise
        except Exception as e:
            # Конвертирай неочаквани грешки в Zhar грешки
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

        # Start observability span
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
        # Добави 'модул' като референция към module_globals dict-а
        # Това позволява на модула да прави 'модул.attr = value' за експортиране
        module_globals["модул"] = module_globals
        frame = Frame(
            code,
            module_globals,
            module_globals,
            max_stack_size=self.max_stack_size,
            return_ip=None,  # Първият frame няма return_ip
            function_name=getattr(code, "name", "<module>"),
        )
        frame._vm = self  # Референция към VM за memory tracking
        self.frames.append(frame)
        try:
            _ = self._exec_frame(frame)
            # Върни locals (които съдържат и module_globals чрез 'модул')
            return frame.locals.copy()
        except ZharException as e:
            if self.debug_mode:
                vm_logger.debug("Debug mode error: %s", e)
            raise
        except Exception as e:
            # Конвертирай неочаквани грешки в Zhar грешки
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
        instrs = fr.code.instrs
        consts = fr.code.consts
        names = fr.code.names

        while fr.ip < len(instrs):
            # Проверка за step limit
            if self.step_limit is not None:
                if self.steps >= self.step_limit:
                    error = ZharVmError(
                        f"Step limit exceeded: достигнат лимит от {self.step_limit} изпълнени инструкции. "
                        f"Текущ брой: {self.steps}"
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error
                self.steps += 1

            # Критична проверка: IP в границите
            context = format_context(frame=fr, ip=fr.ip, operation="EXECUTE")
            assert_ip_in_bounds(fr.ip, len(instrs), context)

            ins = instrs[fr.ip]
            current_ip = fr.ip
            fr.ip += 1
            op, arg = ins.op, ins.arg

            # VM trace режим: печата IP, opcode, стек преди
            if self.vm_trace:
                stack_before = list(fr.stack) if fr.stack else []
                print(
                    f"[VM-TRACE] IP={current_ip} OPCODE={op} ARG={arg} STACK_BEFORE={stack_before}"
                )

            # Трасинг (ЖАР 1.9)
            if self.trace_enabled:
                self.trace(
                    f"{op} {arg if arg is not None else ''} | stack:{len(fr.stack)}"
                )

            # Профилиране
            if self.profiling_enabled and self.profile_data:
                self.profile_data.record_instruction(op)

            if op == "LOAD_CONST":
                if arg is None:
                    raise RuntimeError("LOAD_CONST: arg не може да бъде None")
                fr.push(consts[arg])
                continue
            if op == "LOAD_NAME":
                if arg is None:
                    raise RuntimeError("LOAD_NAME: arg не може да бъде None")
                name = names[arg]
                if name in fr.locals:
                    fr.push(fr.locals[name])
                    continue
                if name in fr.globals:
                    fr.push(fr.globals[name])
                    continue
                # Проверка в builtins (за функции като печат, Print, и др.)
                if name in self.builtins:
                    fr.push(self.builtins[name])
                    continue
                # Създай професионална грешка с context
                available_names = list(fr.locals.keys()) + list(fr.globals.keys()) + list(self.builtins.keys())
                error = create_name_error(name, available_names)
                error.location = fr.get_location()
                self._add_stack_trace(error)
                raise error

            if op == "STORE_NAME":
                if arg is None:
                    raise RuntimeError("STORE_NAME: arg не може да бъде None")
                name = names[arg]
                val = fr.pop()

                # Memory tracking
                if self._memory_tracker:
                    if name in fr.locals:
                        # Променливата вече съществува - не увеличаваме брояча
                        pass
                    else:
                        self._memory_tracker.track_local_set(name, val)

                fr.locals[name] = val
                continue

            if op == "BINARY_ADD":
                context = format_context(frame=fr, ip=fr.ip - 1, operation="BINARY_ADD")
                # Проверка: достатъчно елементи в стека
                assert_stack_can_pop(fr.stack, 2, "BINARY_ADD", context)

                b_val = fr.pop()
                a_val = fr.pop()

                # Конвертиране към Value ако не са вече
                if not isinstance(a_val, Value):
                    a_val = Value.from_python(a_val)
                if not isinstance(b_val, Value):
                    b_val = Value.from_python(b_val)

                # Типова проверка и изпълнение
                if a_val.kind == ValueKind.INT and b_val.kind == ValueKind.INT:
                    result = Value(ValueKind.INT, a_val.data + b_val.data)
                elif a_val.kind == ValueKind.FLOAT and b_val.kind == ValueKind.FLOAT:
                    result = Value(ValueKind.FLOAT, a_val.data + b_val.data)
                elif a_val.is_numeric() and b_val.is_numeric():
                    # Смесени числови типове - конвертираме към float
                    result = Value(
                        ValueKind.FLOAT, float(a_val.data) + float(b_val.data)
                    )
                elif a_val.kind == ValueKind.STRING and b_val.kind == ValueKind.STRING:
                    result = Value(ValueKind.STRING, a_val.data + b_val.data)
                elif a_val.kind == ValueKind.LIST and b_val.kind == ValueKind.LIST:
                    result = Value(ValueKind.LIST, a_val.data + b_val.data)
                else:
                    error = ZharVmError(
                        f"ADD не е поддържана за типове {a_val.kind.value} и {b_val.kind.value}"
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                fr.push(result)
                continue
            if op == "BINARY_SUB":
                b = fr.pop()
                a = fr.pop()
                # Специална обработка за списъци - не поддържаме изваждане на списъци
                # Проверяваме дали операндите са числови типове
                if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                    fr.push(a - b)
                elif isinstance(a, (int, float)) or isinstance(b, (int, float)):
                    # Смесени типове - конвертираме към float
                    try:
                        a_val = float(a) if not isinstance(a, (int, float)) else a
                        b_val = float(b) if not isinstance(b, (int, float)) else b
                        fr.push(a_val - b_val)
                    except (TypeError, ValueError):
                        # Ако не може да се конвертира, хвърляме грешка
                        error = ZharTypeError(
                            f"Неподдържана операция '-' между {type(a).__name__} и {type(b).__name__}"
                        )
                        error.location = fr.get_location()
                        self._add_stack_trace(error)
                        raise error
                else:
                    # И двата операнда не са числови - хвърляме грешка
                    error = ZharTypeError(
                        f"Неподдържана операция '-' между {type(a).__name__} и {type(b).__name__}. "
                        f"Операндите трябва да са числа."
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error
                continue
            if op == "BINARY_MUL":
                b_val = fr.pop()
                a_val = fr.pop()

                # Конвертиране към Value ако не са вече
                if not isinstance(a_val, Value):
                    a_val = Value.from_python(a_val)
                if not isinstance(b_val, Value):
                    b_val = Value.from_python(b_val)

                # Типова проверка и изпълнение
                if a_val.is_numeric() and b_val.is_numeric():
                    if a_val.kind == ValueKind.INT and b_val.kind == ValueKind.INT:
                        result = Value(ValueKind.INT, a_val.data * b_val.data)
                    else:
                        result = Value(
                            ValueKind.FLOAT, float(a_val.data) * float(b_val.data)
                        )
                elif (
                    a_val.kind == ValueKind.STRING and b_val.kind == ValueKind.INT
                ) or (a_val.kind == ValueKind.INT and b_val.kind == ValueKind.STRING):
                    # String repetition: str * int или int * str
                    str_val = (
                        a_val.data if a_val.kind == ValueKind.STRING else b_val.data
                    )
                    int_val = b_val.data if b_val.kind == ValueKind.INT else a_val.data
                    result = Value(ValueKind.STRING, str_val * int_val)
                elif a_val.kind == ValueKind.LIST and b_val.kind == ValueKind.INT:
                    # List repetition
                    result = Value(ValueKind.LIST, a_val.data * b_val.data)
                else:
                    error = ZharVmError(
                        f"MUL не е поддържана за типове {a_val.kind.value} и {b_val.kind.value}"
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                fr.push(result)
                continue
            if op == "BINARY_DIV":
                b_val = fr.pop()
                a_val = fr.pop()

                # Конвертиране към Value ако не са вече
                if not isinstance(a_val, Value):
                    a_val = Value.from_python(a_val)
                if not isinstance(b_val, Value):
                    b_val = Value.from_python(b_val)

                # Типова проверка
                if not (a_val.is_numeric() and b_val.is_numeric()):
                    error = ZharVmError(
                        f"DIV не е поддържана за типове {a_val.kind.value} и {b_val.kind.value}. "
                        f"Операндите трябва да са числа."
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                # Проверка за деление на нула
                if b_val.data == 0:
                    error = ZharVmError("Division by zero")
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                result = Value(ValueKind.FLOAT, float(a_val.data) / float(b_val.data))
                fr.push(result)
                continue
            if op == "BINARY_MOD":
                b_val = fr.pop()
                a_val = fr.pop()

                # Конвертиране към Value ако не са вече
                if not isinstance(a_val, Value):
                    a_val = Value.from_python(a_val)
                if not isinstance(b_val, Value):
                    b_val = Value.from_python(b_val)

                # Типова проверка
                if not (a_val.is_numeric() and b_val.is_numeric()):
                    error = ZharVmError(
                        f"MOD не е поддържана за типове {a_val.kind.value} и {b_val.kind.value}. "
                        f"Операндите трябва да са числа."
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                # Проверка за модуло на нула
                if b_val.data == 0:
                    error = ZharVmError("Modulo by zero")
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                result = Value(
                    (
                        ValueKind.INT
                        if a_val.kind == ValueKind.INT and b_val.kind == ValueKind.INT
                        else ValueKind.FLOAT
                    ),
                    a_val.data % b_val.data,
                )
                fr.push(result)
                continue
            if op == "BINARY_POW":
                b_val = fr.pop()
                a_val = fr.pop()

                # Конвертиране към Value ако не са вече
                if not isinstance(a_val, Value):
                    a_val = Value.from_python(a_val)
                if not isinstance(b_val, Value):
                    b_val = Value.from_python(b_val)

                # Типова проверка
                if not (a_val.is_numeric() and b_val.is_numeric()):
                    error = ZharVmError(
                        f"POW не е поддържана за типове {a_val.kind.value} и {b_val.kind.value}. "
                        f"Операндите трябва да са числа."
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                result = Value(ValueKind.FLOAT, float(a_val.data) ** float(b_val.data))
                fr.push(result)
                continue

            if op == "COMPARE_OP":
                b = fr.pop()
                a = fr.pop()
                if arg == "==":
                    fr.push(a == b)
                elif arg == "!=":
                    fr.push(a != b)
                elif arg == "<":
                    fr.push(a < b)
                elif arg == "<=":
                    fr.push(a <= b)
                elif arg == ">":
                    fr.push(a > b)
                elif arg == ">=":
                    fr.push(a >= b)
                else:
                    raise RuntimeError(f"неподдържан CMP {arg}")
                continue

            if op == "UNARY_NOT":
                a = fr.pop()
                fr.push(not self.truth(a))
                continue

            if op == "JUMP":
                if arg is None:
                    raise RuntimeError("JUMP: arg не може да бъде None")
                fr.ip = int(arg)
                continue
            if op == "JUMP_IF_FALSE":
                a = fr.pop()
                if not self.truth(a):
                    if arg is None:
                        raise RuntimeError("JUMP_IF_FALSE: arg не може да бъде None")
                    fr.ip = int(arg)
                continue
            if op == "JUMP_IF_TRUE":
                a = fr.pop()
                if self.truth(a):
                    if arg is None:
                        raise RuntimeError("JUMP_IF_TRUE: arg не може да бъде None")
                    fr.ip = int(arg)
                continue

            if op == "MAKE_FUNCTION":
                if arg is None:
                    raise RuntimeError("MAKE_FUNCTION: arg не може да бъде None")
                fcode: Code = consts[arg]
                fr.push(Function(fcode, fr.globals))
                continue

            if op == "CALL":
                if arg is None:
                    raise RuntimeError("CALL: arg не може да бъде None")
                nargs = int(arg)
                context = format_context(
                    frame=fr, ip=fr.ip - 1, operation=f"CALL({nargs})"
                )

                # Проверка: достатъчно елементи в стека (nargs + функцията)
                assert_stack_can_pop(fr.stack, nargs + 1, f"CALL({nargs})", context)

                args = [fr.pop() for _ in range(nargs)][::-1]
                fn = fr.pop()

                # Критична проверка: функцията е callable
                assert_callable(fn, "CALL", context)
                if isinstance(fn, Function):
                    # Проверка за max call depth
                    if len(self.frames) >= self.max_call_depth:
                        error = ZharVmError(
                            f"Max call depth exceeded: достигната максимална дълбочина от {self.max_call_depth} кадъра. "
                            f"Текуща дълбочина: {len(self.frames)}"
                        )
                        error.location = fr.get_location()
                        self._add_stack_trace(error)
                        raise error

                    # Подготвяне на locals за новата функция
                    lcls = {}
                    for i, name in enumerate(fn.code.argnames or []):
                        if i < len(args):
                            lcls[name] = args[i]

                    # Запазване на текущия IP като return_ip
                    current_ip = (
                        fr.ip - 1
                    )  # Върни се към CALL инструкцията (или след нея)

                    # Създаване на нов frame с return_ip
                    nfr = Frame(
                        fn.code,
                        fn.globals,
                        lcls,
                        max_stack_size=self.max_stack_size,
                        return_ip=current_ip,
                        function_id=getattr(fn.code, "name", "<unknown>"),
                        function_name=getattr(fn.code, "name", "<function>"),
                        closure=getattr(fn, "closure", None),
                        upvalues=getattr(fn, "upvalues", None),
                    )
                    nfr._vm = self  # Референция към VM за memory tracking

                    # Задаване на entry_ip (обикновено 0, но може да се зададе)
                    entry_ip = getattr(fn.code, "entry_ip", 0)
                    nfr.ip = entry_ip

                    self._push_frame(nfr)
                    try:
                        retval = self._exec_frame(nfr)
                    finally:
                        self._pop_frame()
                    fr.push(retval)
                elif callable(fn):
                    # Проверка дали функцията трябва да мине през FFI
                    fn_name = getattr(fn, '__name__', 'unknown')
                    
                    # Проверка дали е print функция (винаги връща None - това е нормално)
                    if fn_name in ('print', 'Печат', 'Печати', 'печат', 'покажи', 'Print'):
                        # Извикваме функцията и игнорираме None резултата
                        fn(*args)
                        fr.push(None)  # print винаги връща None
                        continue

                    # Опасни функции трябва да минават през FFI
                    dangerous_functions = {'open', 'file', 'exec', 'eval', '__import__'}
                    if fn_name in dangerous_functions or hasattr(fn, '__module__'):
                        # Ако има FFI, използвай го
                        if self.ffi:
                            try:
                                result = self.ffi.call(fn_name, *args)
                                fr.push(result)
                                continue
                            except (ZharSecurityError, ZharVmError):
                                raise
                            except Exception as e:
                                # Fallback към директно извикване ако не е в FFI
                                pass

                    try:
                        result = fn(*args)
                        # Защита срещу None резултати от функции
                        # ИЗКЛЮЧЕНИЕ: print функциите винаги връщат None - това е нормално
                        if result is None:
                            # Проверка дали е print функция (винаги връща None)
                            if fn_name in ('print', 'Печат', 'Печати', 'печат', 'покажи', 'Print'):
                                fr.push(None)  # print винаги връща None
                                continue
                            # Проверка дали очакваме numpy array
                            # Ако да, хвърляме по-ясна грешка
                            # Проверка дали е NumPy функция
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
                        fr.push(result)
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
                v = fr.pop()
                print(v)
                continue

            if op == "TERNARY":
                # Тернарен оператор: условие ? истина : лъжа
                # Стекът: условие, истина, лъжа (от дъното към върха)
                false_val = fr.pop()
                true_val = fr.pop()
                condition = fr.pop()
                # Евалюираме условието като булева стойност
                if condition:
                    fr.push(true_val)
                else:
                    fr.push(false_val)
                continue

            if op == "LOAD_ATTR":
                # Attribute access: obj.attr
                if arg is None:
                    raise RuntimeError("LOAD_ATTR: arg не може да бъде None")
                attr_name = names[int(arg)]
                obj = fr.pop()
                try:
                    # Първо опитваме да получим атрибут от dict (за обекти)
                    if isinstance(obj, dict):
                        if attr_name in obj:
                            fr.push(obj[attr_name])
                            continue
                    # Опитваме стандартен Python getattr
                    if hasattr(obj, attr_name):
                        fr.push(getattr(obj, attr_name))
                    elif isinstance(obj, dict):
                        # Ако е dict и няма ключ, хвърляме KeyError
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
                value = fr.pop()
                index = fr.pop()
                obj = fr.pop()
                try:
                    if isinstance(obj, list):
                        idx = int(index)
                        if 0 <= idx < len(obj):
                            obj[idx] = value
                        elif idx < 0:
                            # Negative index: count from end
                            idx = len(obj) + idx
                            if 0 <= idx < len(obj):
                                obj[idx] = value
                            else:
                                raise IndexError(
                                    f"Index {idx} out of range for list of length {len(obj)}"
                                )
                        else:
                            # Extend list if index is beyond current length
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
                value = fr.pop()
                obj = fr.pop()
                try:
                    # Първо опитваме да присвоим атрибут в dict (за обекти)
                    if isinstance(obj, dict):
                        obj[attr_name] = value
                    else:
                        # Опитваме стандартен Python setattr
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
                index = fr.pop()
                obj = fr.pop()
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
                        fr.push(obj[idx])
                    elif isinstance(obj, dict):
                        if index not in obj:
                            key_error: ZharKeyError = ZharKeyError(
                                f"Ключът '{index}' не е намерен в речника", key=index
                            )
                            key_error.location = fr.get_location()
                            key_error.context["available_keys"] = list(obj.keys())[
                                :10
                            ]  # Показваме първите 10 ключа
                            self._add_stack_trace(key_error)
                            key_error.add_hint("Проверете правописа на ключа")
                            if obj:
                                key_error.add_hint(
                                    f"Налични ключове: {list(obj.keys())[:5]}"
                                )
                            raise key_error
                        fr.push(obj[index])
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
                step = fr.pop()
                end = fr.pop()
                start = fr.pop()
                obj = fr.pop()

                try:
                    if isinstance(obj, (list, tuple, str)):
                        # Конвертираме в int където е необходимо
                        s = int(start) if start is not None else None
                        e = int(end) if end is not None else None
                        st = int(step) if step is not None else 1

                        if st == 0:
                            raise ValueError("Стъпката за срез не може да бъде нула")

                        # Създаваме slice обект правилно
                        slice_obj = slice(s, e, st)
                        result = obj[slice_obj]
                        fr.push(result)
                    else:
                        raise TypeError(
                            f"Обектът от тип {type(obj).__name__} не поддържа срезове"
                        )
                except (ValueError, TypeError) as _:
                    raise RuntimeError(str(e)) from e
                continue

            if op == "BUILD_LIST":
                if arg is None:
                    raise RuntimeError("BUILD_LIST: arg не може да бъде None")
                count = int(arg)
                elements = []
                for _ in range(count):
                    elements.append(fr.pop())
                elements.reverse()  # Поправяме реда
                fr.push(elements)
                continue

            if op == "BUILD_DICT":
                if arg is None:
                    raise RuntimeError("BUILD_DICT: arg не може да бъде None")
                count = int(arg)
                pairs = {}
                for _ in range(count):
                    value = fr.pop()
                    key = fr.pop()
                    pairs[key] = value
                fr.push(pairs)
                continue

            if op == "GET_ITER":
                obj = fr.pop()
                try:
                    if isinstance(obj, (list, tuple, str)):
                        # За списъци/низове използваме прост индексен iterator
                        iterator = {"obj": obj, "index": 0, "type": "sequence"}
                    elif isinstance(obj, dict):
                        # За речници итерираме ключовете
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
                iterator = self.iterators[-1]  # Последният iterator
                try:
                    obj = iterator["obj"]
                    index = iterator["index"]
                    if index < len(obj):
                        # Има още елементи
                        next_item = obj[index]
                        iterator["index"] = index + 1
                        fr.push(next_item)
                    else:
                        # Няма повече елементи - скачаме
                        self.iterators.pop()  # Махаме iterator-а
                        if arg is None:
                            raise RuntimeError("FOR_ITER: arg не може да бъде None")
                        fr.ip = int(arg)
                except (KeyError, IndexError) as e:
                    raise RuntimeError(f"Грешка в итератора: {e}") from e
                continue

            if op == "DUP_TOP":
                if len(fr.stack) > 0:
                    fr.push(fr.peek(0))
                continue

            if op == "POP_TOP":
                if len(fr.stack) > 0:
                    fr.pop()
                continue

            if op == "RETURN":
                # Проверка: трябва да има поне 1 кадър преди да се свали
                # Ако няма - това е фатална VM грешка
                if len(self.frames) <= 1:
                    error = ZharVmError(
                        "Fatal VM error: RETURN без кадър в call stack. "
                        "Това не трябва да се случва - вероятно има проблем с VM логиката."
                    )
                    error.location = fr.get_location()
                    self._add_stack_trace(error)
                    raise error

                # Вземи return стойността
                return_value = fr.pop() if len(fr.stack) > 0 else None

                # Вземи return_ip от текущия frame
                return_ip = fr.return_ip

                # Премахни текущия frame
                self._pop_frame()

                # Ако има return_ip, задай го на следващия frame
                if return_ip is not None and self.frames:
                    self.frames[-1].ip = return_ip

                # Върни стойността (ще се използва от CALL инструкцията)
                return return_value

            if op == "BREAK":
                # BREAK statement: излиза от най-близкия цикъл
                # BREAK трябва да бъде компилиран като JUMP до loop_end
                # Ако все още се срещне BREAK инструкция (не е компилиран като JUMP),
                # значи BREAK е извън цикъл - хвърляме грешка
                error = ZharRuntimeError(
                    "BREAK statement може да се използва само в цикъл"
                )
                error.location = fr.get_location()
                self._add_stack_trace(error)
                raise error

            if op == "CONTINUE":
                # CONTINUE statement: скача до началото на най-близкия цикъл
                # CONTINUE трябва да бъде компилиран като JUMP до loop_start
                # Ако все още се срещне CONTINUE инструкция (не е компилиран като JUMP),
                # значи CONTINUE е извън цикъл - хвърляме грешка
                error = ZharRuntimeError(
                    "CONTINUE statement може да се използва само в цикъл"
                )
                error.location = fr.get_location()
                self._add_stack_trace(error)
                raise error

            raise RuntimeError(f"Неизвестна инструкция: {op}")
        return None

    # ---- Sprint 4: Unified Bridge API ----

    # Bridge specifier parsing - temporarily disabled

    def _configure_bridge(self, bridge_type: str, setting: str, value):
        """Конфигурира bridge параметри.

        КонфигурирайБридж("python", "timeout", 10)
        """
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
            # Общи настройки
            if bridge_type not in self._bridge_config:
                self._bridge_config[bridge_type] = {}
            self._bridge_config[bridge_type][setting] = value
            # Общи настройки
            if bridge_type not in self._bridge_config:
                self._bridge_config[bridge_type] = {}
            self._bridge_config[bridge_type][setting] = value

    def enable_debug(self) -> None:
        """Включва debug режим с подробни грешки."""
        self.debug_mode = True

    def disable_debug(self) -> None:
        """Изключва debug режим."""
        self.debug_mode = False

    def get_error_history(self, count: int = 5) -> list[ZharException]:
        """Връща последните грешки."""
        # Error history functionality would need to be implemented
        # For now, return empty list but acknowledge the count parameter
        _ = count  # Suppress unused argument warning
        return []

    def enable_optimization(self) -> None:
        """Включва байткод оптимизации."""
        self.optimization_enabled = True

    def disable_optimization(self) -> None:
        """Изключва байткод оптимизации."""
        self.optimization_enabled = False

    def enable_profiling(self) -> None:
        """Включва профилиране на изпълнението."""
        self.profiling_enabled = True

    def disable_profiling(self) -> None:
        """Изключва профилирането."""
        self.profiling_enabled = False
        self.profile_data = None

    def get_profile_report(self) -> str | None:
        """Връща профилиращ доклад."""
        if self.profile_data:
            return self.profile_data.get_report()
        return None

    def get_cache_stats(self) -> dict[str, Any]:
        """Връща статистики на кеша."""
        return instruction_cache.get_stats()

    def clear_caches(self):
        """Изчиства всички кешове."""
        instruction_cache.clear()

    def enable_memory_profiling(self) -> None:
        """Включва memory profiling."""
        if self._memory_profiler is not None:
            self._memory_profiler.start_tracking()
            self._memory_profiling_enabled = True
            # Взимаме начален snapshot
            self._memory_profiler.take_snapshot(self)
            vm_logger.info("✅ Memory profiling включен")
        else:
            vm_logger.warning("⚠️ Memory profiler не е наличен")

    def disable_memory_profiling(self) -> None:
        """Изключва memory profiling."""
        if self._memory_profiler is not None and self._memory_profiling_enabled:
            self._memory_profiler.stop_tracking()
            self._memory_profiling_enabled = False
            vm_logger.info("Memory profiling изключен")

    def take_memory_snapshot(self) -> Any:
        """Взима snapshot на текущото състояние на паметта."""
        if self._memory_profiler is not None:
            return self._memory_profiler.take_snapshot(self)
        return None

    def get_memory_report(self) -> str:
        """Връща доклад за паметта."""
        if self._memory_profiler is not None:
            return self._memory_profiler.get_report()
        return "Memory profiler не е наличен"

    def _push_frame(self, frame: Frame) -> None:
        """Добавя frame към stack с проверка за размер."""
        # Критична проверка: call stack depth limit
        if len(self.frames) >= self.max_call_depth:
            error = ZharVmError(
                f"Max call depth exceeded: достигната максимална дълбочина от {self.max_call_depth} кадъра. "
                f"Текуща дълбочина: {len(self.frames)}"
            )
            error.location = frame.get_location()
            self._add_stack_trace(error)
            raise error

        self.frames.append(frame)

    def _pop_frame(self) -> Frame:
        """Премахва и връща последния frame от stack."""
        if not self.frames:
            raise RuntimeError(
                "Frame stack underflow: опит за изваждане от празен stack"
            )
        frame = self.frames.pop()
        # Автоматичен cleanup на iterators и loop_stack при излизане от frame
        self._cleanup_frame_resources(frame)
        return frame

    def _cleanup_frame_resources(self, frame: Frame) -> None:
        """Почиства ресурси свързани с frame."""
        # Почистваме iterators свързани с този frame
        self.iterators = [it for it in self.iterators if hasattr(it, '__iter__')]
        # Почистваме loop_stack (ще се почисти автоматично при излизане от цикли)
        # Но ако има останали записи, ги почистваме
        if len(self.loop_stack) > len(self.frames):
            self.loop_stack = self.loop_stack[: len(self.frames)]

    def cleanup_memory(self) -> dict[str, Any]:
        """Почиства паметта и връща статистики."""
        stats = {}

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
            optimizer_stats = self._memory_optimizer.optimize_memory()
            stats['optimizer'] = optimizer_stats

        # Force garbage collection
        import gc

        collected = gc.collect()
        stats['gc_collected'] = collected

        return stats
