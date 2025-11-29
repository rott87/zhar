"""
Lazy Loading Builtins за VM
============================

Този модул предоставя lazy loading система за builtins функции,
което намалява началната памет на VM.
"""

from typing import Any, Callable, Dict
import math
import time
import random
import os
import base64
import json
import hashlib
import datetime
from functools import wraps


class LazyBuiltin:
    """Wrapper за lazy loading на builtin функции."""

    __slots__ = ("_factory", "_value", "_name")

    def __init__(self, factory: Callable[[], Any], name: str):
        self._factory = factory
        self._value = None
        self._name = name

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        """Извиква функцията, като я зарежда при нужда."""
        if self._value is None:
            self._value = self._factory()
        return self._value(*args, **kwargs)  # type: ignore[misc]

    def get(self) -> Any:
        """Връща стойността, като я зарежда при нужда."""
        if self._value is None:
            self._value = self._factory()
        return self._value

    def __getattr__(self, name: str):
        """Позволява достъп до атрибути на заредената стойност."""
        if self._value is None:
            self._value = self._factory()
        return getattr(self._value, name)

    def __repr__(self) -> str:
        return f"<LazyBuiltin {self._name}>"


class LazyBuiltinsDict(dict):
    """Речник с lazy loading за builtins."""

    def __init__(self, vm_instance: Any):
        super().__init__()
        self._vm = vm_instance
        self._loaded_keys: set[str] = set()
        self._initialize_lazy()

    def _initialize_lazy(self):
        """Инициализира lazy builtins без да ги зарежда."""
        # Основни математически функции (зареждат се веднага - малки)
        self._add_immediate("sin", math.sin)
        self._add_immediate("cos", math.cos)
        self._add_immediate("tan", math.tan)
        self._add_immediate("sqrt", math.sqrt)
        self._add_immediate("abs", abs)
        self._add_immediate("log", math.log)
        self._add_immediate("ln", math.log)
        self._add_immediate("log10", math.log10)
        self._add_immediate("exp", math.exp)
        self._add_immediate("pow", pow)
        self._add_immediate("корен", math.sqrt)

        # Константи (зареждат се веднага - малки)
        self._add_immediate("pi", math.pi)
        self._add_immediate("e", math.e)
        self._add_immediate("π", math.pi)
        self._add_immediate("ℯ", math.e)
        self._add_immediate("истина", True)
        self._add_immediate("лъжа", False)

        # Основни функции (зареждат се веднага - малки)
        self._add_immediate("Print", print)
        self._add_immediate("Печат", print)
        self._add_immediate("Печати", print)
        self._add_immediate("печат", print)
        self._add_immediate("покажи", print)
        self._add_immediate("четене", input)
        self._add_immediate("вход", input)
        self._add_immediate("Цяло", int)
        self._add_immediate("Закръгли", round)

        # Lazy функции - зареждат се при първо използване
        self._add_lazy("Случайно", lambda: random.random)
        self._add_lazy(
            "СлучайноЦяло", lambda: lambda a, b: int(random.randint(int(a), int(b)))
        )
        self._add_lazy(
            "Дължина",
            lambda: lambda s: (len(s) if hasattr(s, "__len__") else len(str(s))),
        )
        self._add_lazy(
            "Подниз",
            lambda: lambda s, a, b=None: str(s)[
                int(a) : int(a) + int(b) if b is not None else None
            ],
        )
        self._add_lazy(
            "Индекс",
            lambda: lambda s, x: (
                str(s).find(str(x)) if isinstance(x, str) else str(s)[int(x)]
            ),
        )
        self._add_lazy("Диапазон", lambda: self._vm._range_like)
        self._add_lazy("Сега", lambda: lambda: int(time.time() * 1000))
        self._add_lazy("Спи", lambda: lambda ms: time.sleep(float(ms) / 1000.0))

        # Rust integration (lazy)
        self._add_lazy("_rust_info", self._create_rust_info)
        self._add_lazy("_rust_benchmark", self._create_rust_benchmark)

        # Lazy зареждане на по-големи модули
        self._add_lazy("KERNELS", self._create_kernels)
        self._add_lazy("Съедини", self._create_string_functions)
        self._add_lazy("Раздели", self._create_string_functions)
        self._add_lazy("Замени", self._create_string_functions)
        self._add_lazy("КъмНиз", self._create_string_functions)
        self._add_lazy("Подстрижи", self._create_string_functions)
        self._add_lazy("ЗапочваС", self._create_string_functions)
        self._add_lazy("СвършваС", self._create_string_functions)
        self._add_lazy("ГорниБукви", self._create_string_functions)
        self._add_lazy("ДолниБукви", self._create_string_functions)
        self._add_lazy("Заглавни", self._create_string_functions)
        self._add_lazy("Брой", self._create_string_functions)
        self._add_lazy("Обръщане", self._create_string_functions)

        # Lazy списъци
        self._add_lazy("Списък", self._create_list_functions)
        self._add_lazy("Елемент", self._create_list_functions)
        self._add_lazy("Задай", self._create_list_functions)
        self._add_lazy("Добави", self._create_list_functions)
        self._add_lazy("Премахни", self._create_list_functions)
        self._add_lazy("Слей", self._create_list_functions)
        self._add_lazy("Клонирай", self._create_list_functions)
        self._add_lazy("Сортирай", self._create_list_functions)
        self._add_lazy("Уникални", self._create_list_functions)
        self._add_lazy("Реверсирай", self._create_list_functions)
        self._add_lazy("Сума", self._create_list_functions)
        self._add_lazy("Средно", self._create_list_functions)

        # Lazy файлова система
        self._add_lazy("ПрочетиТекст", self._create_fs_functions)
        self._add_lazy("ЗапишиТекст", self._create_fs_functions)
        self._add_lazy("СъществуваФайл", self._create_fs_functions)
        self._add_lazy("СписъкДиректория", self._create_fs_functions)
        self._add_lazy("СъздайДиректория", self._create_fs_functions)
        self._add_lazy("ИзтрийФайл", self._create_fs_functions)
        self._add_lazy("ИнформацияФайл", self._create_fs_functions)
        self._add_lazy("ПрочетиФайл", self._create_fs_functions)
        self._add_lazy("ЗапишиФайл", self._create_fs_functions)

        # Lazy time функции
        self._add_lazy("СегаТочно", self._create_time_functions)
        self._add_lazy("УниксВреме", self._create_time_functions)
        self._add_lazy("ФорматирайВреме", self._create_time_functions)
        self._add_lazy("ПарсирайВреме", self._create_time_functions)
        self._add_lazy("СпиМилисекунди", self._create_time_functions)
        self._add_lazy("СпиСекунди", self._create_time_functions)
        self._add_lazy("МилисекундиВСекунди", self._create_time_functions)
        self._add_lazy("СекундиВМилисекунди", self._create_time_functions)
        self._add_lazy("НовХронометър", self._create_time_functions)
        self._add_lazy("ИзмериХронометър", self._create_time_functions)
        self._add_lazy("РестартирайХронометър", self._create_time_functions)

        # Lazy crypto функции
        self._add_lazy("SHA256", self._create_crypto_functions)
        self._add_lazy("Base64Кодирай", self._create_crypto_functions)
        self._add_lazy("Base64Декодирай", self._create_crypto_functions)

        # Lazy JSON функции
        self._add_lazy("JSONПарсирай", self._create_json_functions)
        self._add_lazy("JSONСериализирай", self._create_json_functions)

        # Lazy error функции
        self._add_lazy("Грешка", self._create_error_functions)
        self._add_lazy("ГрешкаТип", self._create_error_functions)
        self._add_lazy("ГрешкаСтойност", self._create_error_functions)
        self._add_lazy("ГрешкаИндекс", self._create_error_functions)
        self._add_lazy("ГрешкаКлюч", self._create_error_functions)
        self._add_lazy("ГрешкаФайл", self._create_error_functions)

        # Lazy модули
        self._add_lazy("импортирай", self._create_module_functions)
        self._add_lazy("презареди", self._create_module_functions)
        self._add_lazy("модули", self._create_module_functions)
        self._add_lazy("инфо_модул", self._create_module_functions)

        # Lazy ML/MLX модули
        self._add_lazy("ML", self._create_ml_modules)
        self._add_lazy("MLX", self._create_mlx_modules)

        # VM функции (зареждат се веднага - малки)
        self._add_immediate("ВключиОптимизации", self._vm.enable_optimization)
        self._add_immediate("ИзключиОптимизации", self._vm.disable_optimization)
        self._add_immediate("ВключиПрофилиране", self._vm.enable_profiling)
        self._add_immediate("ИзключиПрофилиране", self._vm.disable_profiling)
        self._add_immediate("ПрофилиращДоклад", self._vm.get_profile_report)
        self._add_immediate("СтатистикиКеш", self._vm.get_cache_stats)
        self._add_immediate("ИзчистиКешове", self._vm.clear_caches)
        self._add_immediate("ВключиПрофилиранеПамет", self._vm.enable_memory_profiling)
        self._add_immediate(
            "ИзключиПрофилиранеПамет", self._vm.disable_memory_profiling
        )
        self._add_immediate("СнимкаПамет", self._vm.take_memory_snapshot)
        self._add_immediate("ДокладПамет", self._vm.get_memory_report)

    def _add_immediate(self, key: str, value: Any):
        """Добавя стойност веднага (не lazy)."""
        super().__setitem__(key, value)
        self._loaded_keys.add(key)

    def _add_lazy(self, key: str, factory: Callable[[], Any]):
        """Добавя lazy стойност."""
        super().__setitem__(key, LazyBuiltin(factory, key))

    def __getitem__(self, key: str) -> Any:
        """Връща стойност, като зарежда lazy стойности при нужда."""
        value = super().__getitem__(key)
        if isinstance(value, LazyBuiltin):
            loaded_value = value.get()
            super().__setitem__(key, loaded_value)
            self._loaded_keys.add(key)
            return loaded_value
        return value

    def get(self, key: str, default: Any = None) -> Any:
        """Връща стойност с default, като зарежда lazy стойности при нужда."""
        if key not in self:
            return default
        return self[key]

    # Factory функции за lazy зареждане
    def _create_rust_info(self):
        from .rust_integration import get_optimization_status

        return lambda: (
            get_optimization_status()
            if self._vm.rust_enabled
            else {"error": "Rust не е наличен"}
        )

    def _create_rust_benchmark(self):
        from .rust_integration import benchmark_rust_performance

        return lambda iters=10000: (
            benchmark_rust_performance(int(iters))
            if self._vm.rust_enabled
            else {"error": "Rust не е наличен"}
        )

    def _create_kernels(self):
        try:
            from core.rt.kernels import KERNELS_INSTANCE

            return KERNELS_INSTANCE
        except ImportError:

            class FallbackKernels:
                backend = "python"

                def matmul(self, A, B):
                    import numpy as np

                    return np.asarray(A, dtype=np.float32) @ np.asarray(
                        B, dtype=np.float32
                    )

                def relu(self, X):
                    import numpy as np

                    X = np.asarray(X, dtype=np.float32)
                    X[X < 0] = 0
                    return X

                def info(self):
                    return {"backend": "python", "native_available": False}

            return FallbackKernels()

    def _create_string_functions(self):
        # Връща речник с всички string функции
        return {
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
        }

    def _create_list_functions(self):
        return {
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
                list(reversed(list(xs))) if not isinstance(xs, str) else str(xs)[::-1]
            ),
            "Сума": lambda xs: (
                sum(xs) if not any(isinstance(x, (str, bytes)) for x in xs) else 0
            ),
            "Средно": lambda xs: (
                (sum(xs) / len(xs))
                if (len(xs) > 0 and not any(isinstance(x, (str, bytes)) for x in xs))
                else 0
            ),
        }

    def _create_fs_functions(self):
        def _fs_root():
            return os.path.abspath(os.getenv("ZHAR_FS_ROOT", os.getcwd()))

        def _assert_in_root(path: str):
            root = _fs_root()
            p = os.path.abspath(path)
            if os.path.commonpath([p, root]) != root:
                raise RuntimeError(
                    f"FS sandbox: излизане извън разрешения корен {root}"
                )
            return p

        def _read_text(path: str, max_kb: int = 256):
            p = _assert_in_root(path)
            max_bytes = int(max_kb) * 1024
            size = os.path.getsize(p) if os.path.exists(p) else 0
            if size > max_bytes:
                raise RuntimeError("FS sandbox: файлът е твърде голям")
            with open(p, encoding="utf-8") as f:
                return f.read()

        def _write_text(path: str, text: Any, max_kb: int = 256):
            p = _assert_in_root(path)
            data = str(text)
            if len(data.encode("utf-8")) > int(max_kb) * 1024:
                raise RuntimeError("FS sandbox: твърде голям запис")
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(data)
            return len(data)

        def _file_exists(path: str):
            p = _assert_in_root(path)
            return os.path.exists(p)

        def _list_directory(path: str = "."):
            p = _assert_in_root(path)
            if not os.path.isdir(p):
                raise RuntimeError(f"Пътят '{path}' не е директория")
            return sorted(os.listdir(p))

        def _create_directory(path: str):
            p = _assert_in_root(path)
            try:
                os.makedirs(p, exist_ok=True)
                return True
            except OSError as e:
                raise RuntimeError(f"Не може да се създаде директория: {e}") from e

        def _delete_file(path: str):
            p = _assert_in_root(path)
            try:
                if os.path.isfile(p):
                    os.remove(p)
                elif os.path.isdir(p):
                    os.rmdir(p)
                else:
                    return False
                return True
            except OSError as e:
                raise RuntimeError(f"Не може да се изтрие файл/директория: {e}") from e

        def _get_file_info(path: str):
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

        return {
            "ПрочетиТекст": _read_text,
            "ЗапишиТекст": _write_text,
            "СъществуваФайл": _file_exists,
            "СписъкДиректория": _list_directory,
            "СъздайДиректория": _create_directory,
            "ИзтрийФайл": _delete_file,
            "ИнформацияФайл": _get_file_info,
            "ПрочетиФайл": _read_text,
            "ЗапишиФайл": _write_text,
        }

    def _create_time_functions(self):
        return {
            "СегаТочно": lambda: int(time.time() * 1000),
            "УниксВреме": lambda: int(time.time()),
            "ФорматирайВреме": lambda timestamp, fmt="%Y-%m-%d %H:%M:%S": datetime.datetime.fromtimestamp(
                float(timestamp) / 1000 if timestamp > 1e10 else float(timestamp)
            ).strftime(
                str(fmt)
            ),
            "ПарсирайВреме": lambda time_str, fmt="%Y-%m-%d %H:%M:%S": int(
                datetime.datetime.strptime(str(time_str), str(fmt)).timestamp() * 1000
            ),
            "СпиМилисекунди": lambda ms: time.sleep(float(ms) / 1000.0),
            "СпиСекунди": lambda s: time.sleep(float(s)),
            "МилисекундиВСекунди": lambda ms: float(ms) / 1000.0,
            "СекундиВМилисекунди": lambda s: int(float(s) * 1000),
            "НовХронометър": lambda: {"начало": int(time.time() * 1000)},
            "ИзмериХронометър": lambda хр: int(time.time() * 1000) - хр["начало"],
            "РестартирайХронометър": lambda хр: (
                хр.update({"начало": int(time.time() * 1000)}) or хр
            ),
        }

    def _create_crypto_functions(self):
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

        return {
            "SHA256": _sha256,
            "Base64Кодирай": _base64_encode,
            "Base64Декодирай": _base64_decode,
        }

    def _create_json_functions(self):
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

        return {
            "JSONПарсирай": _json_parse,
            "JSONСериализирай": _json_stringify,
        }

    def _create_error_functions(self) -> Dict[str, Any]:
        from .vm import create_zhar_exception  # type: ignore[attr-defined]

        return {
            "Грешка": lambda msg="": create_zhar_exception("Грешка", str(msg)),
            "ГрешкаТип": lambda msg="", expected="", got="": create_zhar_exception(
                "ГрешкаТип", str(msg), expected_type=str(expected), got_type=str(got)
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

    def _create_module_functions(self):
        from .modules import импортирай, инфо_модул, модули, презареди

        return {
            "импортирай": lambda name: импортирай(name, self._vm),
            "презареди": lambda name: презареди(name, self._vm),
            "модули": модули,
            "инфо_модул": инфо_модул,
        }

    def _create_ml_modules(self):
        try:
            from .ml import SGD as MLSGD, Activation as MLActivation, Dense as MLDense
            from .ml import (
                MSELoss as MLMSELoss,
                Sequential as MLSequential,
                Tensor as MLTensor,
            )

            return {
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
        except ImportError:
            return {
                "достъпно": False,
                "причина": "липсват зависимости (numpy)",
            }

    def _create_mlx_modules(self):
        try:
            from .mlx import Axiom as MLXAxiom, ProofSketch as MLXProofSketch
            from .mlx import (
                SemanticLoss as MLXSemanticLoss,
                TrainerWithAxioms as MLXTrainer,
            )
            from .mlx import (
                Аксиома_Линейност,
                Аксиома_Монотонност,
                Аксиома_Ограниченост,
            )
            from .mlx import Аксиома_Паритет, Аксиома_Положителност

            return {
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
        except ImportError:
            return {
                "достъпно": False,
                "причина": "липсва базов ML модул",
            }

    def get_loaded_keys(self) -> set[str]:
        """Връща множество от заредените ключове."""
        return self._loaded_keys.copy()

    def get_stats(self) -> dict[str, Any]:
        """Връща статистики за lazy loading."""
        total_keys = len(self)
        loaded_keys = len(self._loaded_keys)
        lazy_keys = total_keys - loaded_keys
        return {
            "total_keys": total_keys,
            "loaded_keys": loaded_keys,
            "lazy_keys": lazy_keys,
            "load_percentage": (
                (loaded_keys / total_keys * 100) if total_keys > 0 else 0
            ),
        }
