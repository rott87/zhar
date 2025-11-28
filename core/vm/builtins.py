"""Builtin функции за VM."""

import base64
import cmath
import json
import logging
import math
import os
import random
import time
from typing import Any, Protocol

vm_logger = logging.getLogger("zhar.vm.builtins")


class BuiltinsRegistry:
    """Регистър за builtin функции.

    Управлява всички builtin функции, организирани по категории:
    - Математика
    - Низове и списъци
    - Файлова система
    - Време
    - Crypto
    - JSON
    - Грешки
    - NumPy интеграция
    - ML/MLX модули
    """

    def __init__(self, vm: Any = None, rust_backend: Any = None):
        """Инициализира builtin регистъра.

        Args:
            vm: Референция към VM (за функции, които се нуждаят от нея)
            rust_backend: Референция към Rust backend
        """
        self.vm = vm
        self.rust_backend = rust_backend
        self.builtins: dict[str, Any] = {}
        self._register_all()

    @staticmethod
    def _range_like(a: Any, b: Any, step: Any = 1) -> list[int]:
        """Range-like функция за Диапазон builtin."""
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

    def _register_all(self) -> None:
        """Регистрира всички builtin функции."""
        self._register_math()
        self._register_basic()
        self._register_strings_lists()
        self._register_filesystem()
        self._register_time()
        self._register_crypto()
        self._register_json()
        self._register_errors()
        self._register_kernels()
        self._register_numpy()
        self._register_advanced_math()
        self._register_ml_modules()
        self._register_rust_integration()
        # _register_io е интегриран в _register_basic

    def _register_math(self) -> None:
        """Регистрира математически функции."""
        self.builtins.update(
            {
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
                "pi": math.pi,
                "e": math.e,
                "π": math.pi,
                "ℯ": math.e,
            }
        )

    def _register_basic(self) -> None:
        """Регистрира основни функции."""

        def _read(prompt: str = "") -> str:
            """Чете вход от потребителя.

            Args:
                prompt: Опционален prompt за показване

            Returns:
                Въведеният низ
            """
            if prompt:
                return input(str(prompt))
            return input()

        self.builtins.update(
            {
                "Print": print,
                "Печат": print,
                "Печати": print,
                "печат": print,
                "покажи": print,
                "четене": _read,  # Вход от потребителя
                "вход": _read,  # Алтернативно име
                "истина": True,
                "лъжа": False,
                "Цяло": int,
                "Закръгли": round,
                "Случайно": random.random,
                "СлучайноЦяло": lambda a, b: int(random.randint(int(a), int(b))),
                "Дължина": lambda s: (len(s) if hasattr(s, "__len__") else len(str(s))),
                "дължина": lambda s: (len(s) if hasattr(s, "__len__") else len(str(s))),
                "низ": str,  # Конверсия към низ
                "Низ": str,  # Алтернативно име
                "Подниз": lambda s, a, b=None: str(s)[
                    int(a) : int(a) + int(b) if b is not None else None
                ],
                "Индекс": lambda s, x: (
                    str(s).find(str(x)) if isinstance(x, str) else str(s)[int(x)]
                ),
                "Диапазон": self._range_like,
                "Сега": lambda: int(time.time() * 1000),
                "Спи": lambda ms: time.sleep(float(ms) / 1000.0),
            }
        )

    def _register_strings_lists(self) -> None:
        """Регистрира функции за низове и списъци."""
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
        # Помощни константи
        self.builtins.setdefault("_DEG", 3.141592653589793 / 180.0)
        self.builtins.setdefault(
            "ФорматирайДата",
            lambda ms: __import__("time").strftime(
                "%Y-%m-%d %H:%M:%S", __import__("time").localtime(float(ms) / 1000.0)
            ),
        )

    def _register_filesystem(self) -> None:
        """Регистрира файлова система функции."""

        def _fs_root() -> str:
            return os.path.abspath(os.getenv("ZHAR_FS_ROOT", os.getcwd()))

        def _assert_in_root(path: str) -> str:
            root = _fs_root()
            p = os.path.abspath(path)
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
                    os.rmdir(p)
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
        )

    def _register_time(self) -> None:
        """Регистрира time функции."""
        import datetime

        self.builtins.update(
            {
                "СегаТочно": lambda: int(time.time() * 1000),
                "УниксВреме": lambda: int(time.time()),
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
                "МилисекундиВСекунди": lambda ms: float(ms) / 1000.0,
                "СекундиВМилисекунди": lambda s: int(float(s) * 1000),
                "НовХронометър": lambda: {"начало": int(time.time() * 1000)},
                "ИзмериХронометър": lambda хр: int(time.time() * 1000) - хр["начало"],
                "РестартирайХронометър": lambda хр: (
                    хр.update({"начало": int(time.time() * 1000)}) or хр
                ),
            }
        )

    def _register_crypto(self) -> None:
        """Регистрира crypto функции."""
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

    def _register_json(self) -> None:
        """Регистрира JSON функции."""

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

    def _register_errors(self) -> None:
        """Регистрира error функции."""

        # Import тук за да избегнем circular import
        # create_zhar_exception ще бъде преместен в отделен модул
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

    def _register_kernels(self) -> None:
        """Регистрира kernels функции."""
        try:
            from core.rt.kernels import KERNELS_INSTANCE

            self.builtins["KERNELS"] = KERNELS_INSTANCE
        except ImportError:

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

    def _register_numpy(self) -> None:
        """Регистрира NumPy функции."""
        _np = None
        try:
            import numpy as _np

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
                    "СлучайноНормално": lambda mu=0.0, sigma=1.0: float(
                        _np.random.normal(float(mu), float(sigma))
                    ),
                }
            )
        except ImportError:
            self.builtins.setdefault("ИмаNumPy", lambda: False)

            # Fallback implementations без NumPy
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

    def _register_advanced_math(self) -> None:
        """Регистрира разширени математически функции."""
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

    def _register_ml_modules(self) -> None:
        """Регистрира ML/MLX модули."""
        try:
            from ..ml import SGD as MLSGD
            from ..ml import Activation as MLActivation
            from ..ml import Dense as MLDense
            from ..ml import MSELoss as MLMSELoss
            from ..ml import Sequential as MLSequential
            from ..ml import Tensor as MLTensor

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

            from ..mlx import Axiom as MLXAxiom
            from ..mlx import ProofSketch as MLXProofSketch
            from ..mlx import SemanticLoss as MLXSemanticLoss
            from ..mlx import TrainerWithAxioms as MLXTrainer
            from ..mlx import (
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
            self.builtins.update(
                {
                    "ML": {"достъпно": False, "причина": "липсват зависимости (numpy)"},
                    "MLX": {"достъпно": False, "причина": "липсва базов ML модул"},
                }
            )

    def _register_rust_integration(self) -> None:
        """Регистрира Rust интеграция функции."""
        if self.rust_backend:
            self.builtins.update(
                {
                    "_rust_info": lambda: self.rust_backend.get_status(),
                    "_rust_benchmark": lambda iters=10000: self.rust_backend.benchmark(
                        int(iters)
                    ),
                }
            )
        else:
            self.builtins.update(
                {
                    "_rust_info": lambda: {"error": "Rust не е наличен"},
                    "_rust_benchmark": lambda iters=10000: {
                        "error": "Rust не е наличен"
                    },
                }
            )

    def get(self) -> dict[str, Any]:
        """Връща речника с builtin функции."""
        return self.builtins

    def update(self, updates: dict[str, Any]) -> None:
        """Обновява builtin функции."""
        self.builtins.update(updates)

    def setdefault(self, key: str, value: Any) -> None:
        """Задава стойност по подразбиране."""
        self.builtins.setdefault(key, value)
