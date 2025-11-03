#!/usr/bin/env bash
set -Eeuo pipefail

# ------------------------------------------------------------
# Enable Python bridge for ZHAR:
# - Creates core/bridges/python_bridge.py
# - Patches core/vm.py: imports + builtins (PythonВикай, PythonЗареди)
# - Adds examples/python_stdlib_demo.zhar
# Usage:
#   ./enable_python_bridge.sh [PATH_TO_ZHAR_ROOT]
# ------------------------------------------------------------

msg() { printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn() { printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err() { printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

ROOT="${1-}"

find_root() {
  local d="$PWD"
  while [[ "$d" != "/" ]]; do
    if [[ -f "$d/cli/zhar.py" ]]; then
      echo "$d"
      return 0
    fi
    d="$(dirname "$d")"
  done
  return 1
}

if [[ -z "${ROOT}" ]]; then
  if ROOT="$(find_root)"; then
    msg "Auto-detected ZHAR root: $ROOT"
  else
    err "Не намерих ZHAR корен. Подай път: ./enable_python_bridge.sh /път/до/zhar"
  fi
else
  [[ -f "$ROOT/cli/zhar.py" ]] || err "В $ROOT няма cli/zhar.py – това не изглежда като ZHAR root."
fi

mkdir -p "$ROOT/core/bridges" "$ROOT/examples"
timestamp() { date +%Y%m%d_%H%M%S; }

# ---- 1) core/bridges/python_bridge.py ----
PBR="$ROOT/core/bridges/python_bridge.py"
[[ -f "$PBR" ]] && cp -f "$PBR" "$PBR.bak.$(timestamp)"
cat > "$PBR" <<'PY'
from __future__ import annotations
import importlib, sys, types, re, builtins
from typing import Any

class PythonBridge:
    """
    Универсален мост към Python:
      - PythonВикай("math.sqrt", [9]) -> 3.0
      - PythonВикай("json.loads", ["{\"a\":1}"]) -> dict
      - PythonВикай("str#upper", ["zhar"]) -> "ZHAR"   (инстансен метод; първият аргумент е приемник)
      - PythonЗареди("os") -> импорт на модул
    Поддържани спецификатори: 'ns.meth', 'ns::meth' (еквивалент), 'recv#meth'
    """
    def __init__(self) -> None:
        # кеш на вече заредени модули (освен sys.modules)
        self._imported: set[str] = set()

    # ---------- публичен API ----------
    def call(self, name: str, args: list[Any] | None) -> Any:
        spec = str(name)
        argv = list(args or [])

        m = re.match(r'^(?:(?P<ns>[\w\.]+)(?P<sep>::|\.|#))?(?P<meth>\w+)$', spec)
        if not m:
            raise RuntimeError(f"Невалидно име за Python повикване: {spec}")

        ns   = m.group('ns')
        sep  = m.group('sep') or ''
        meth = m.group('meth')

        # Инстансен метод: recv#method  (първият аргумент е приемник)
        if sep == '#':
            if not argv:
                raise RuntimeError("Липсва приемник за инстансен метод (recv#метод).")
            recv = argv.pop(0)
            fn = getattr(recv, meth, None)
            if fn is None:
                raise RuntimeError(f"Приемникът няма метод '{meth}': {type(recv).__name__}")
            return fn(*argv)

        # Модул/клас . метод
        if ns:
            obj = self._resolve_ns(ns)
            attr = getattr(obj, meth, None)
            if attr is None:
                raise RuntimeError(f"'{ns}' няма атрибут/метод '{meth}'")
            return attr(*argv) if callable(attr) else (attr if not argv else self._raise_not_callable(ns, meth))
        else:
            # Голо име -> опитай builtins
            attr = getattr(builtins, meth, None)
            if attr is None:
                raise RuntimeError(f"Непознато голо име '{meth}'. Използвай 'модул.функция' или 'recv#метод'.")
            return attr(*argv)

    def import_module(self, mod: str) -> bool:
        """Явен импорт: PythonЗареди("име.на.модул")."""
        mod = str(mod)
        importlib.import_module(mod)
        self._imported.add(mod)
        return True

    # ---------- вътрешно ----------
    def _raise_not_callable(self, ns: str, meth: str):
        raise RuntimeError(f"'{ns}.{meth}' не е функция и не приема аргументи.")

    def _resolve_ns(self, ns: str) -> Any:
        """
        Зарежда нужните модули и връща namespace обект за 'a.b.c':
          - опитва import на пълния низ и на префикса (a), (a.b)
          - след това върви по атрибутната верига
        """
        path = str(ns)
        parts = path.split('.')

        # Опитай да импортнеш прогресивно: a, a.b, a.b.c ...
        for i in range(1, len(parts)+1):
            modname = '.'.join(parts[:i])
            try:
                importlib.import_module(modname)
                self._imported.add(modname)
            except Exception:
                # може да е клас/атрибут, не модул – игнорирай
                pass

        # Вземи първия компонент като модул/обект
        root_name = parts[0]
        root_obj: Any
        if root_name in sys.modules:
            root_obj = sys.modules[root_name]
        else:
            # ако е в builtins (напр. 'str', 'dict', 'int')
            root_obj = getattr(builtins, root_name, None)
            if root_obj is None:
                # последен шанс: import на root
                root_obj = importlib.import_module(root_name)

        # Разгърни останалите компоненти
        obj = root_obj
        for comp in parts[1:]:
            obj = getattr(obj, comp)
        return obj


_bridge_singleton: PythonBridge | None = None

def get_python_bridge() -> PythonBridge:
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = PythonBridge()
    return _bridge_singleton

# Съвместимост с шаблона от vm.py (както при Ruby):
def get_bridge() -> PythonBridge:
    return get_python_bridge()

def available() -> bool:
    return True  # ЖАР вече работи в Python среда

__all__ = ["PythonBridge", "get_python_bridge", "get_bridge", "available"]
PY
msg "python_bridge.py е създаден/обновен."

# ---- 2) Patch core/vm.py (imports + builtins) ----
VM="$ROOT/core/vm.py"
[[ -f "$VM" ]] || err "Липсва $VM – не мога да патча VM."
cp -f "$VM" "$VM.bak.$(timestamp)"

# a) Добави import ред за Python моста (съвместимостен стил като при Ruby)
if ! grep -q 'bridges\.python_bridge import get_bridge as get_python_bridge, available as python_available' "$VM"; then
  if grep -n '^from __future__ import' "$VM" >/dev/null; then
    ln=$(grep -n '^from __future__ import' "$VM" | tail -1 | cut -d: -f1)
    awk -v ln="$ln" 'NR==ln{print; print "from .bridges.python_bridge import get_bridge as get_python_bridge, available as python_available"; next} {print}' "$VM" > "$VM.tmp" && mv "$VM.tmp" "$VM"
  else
    sed -i '1i from .bridges.python_bridge import get_bridge as get_python_bridge, available as python_available' "$VM"
  fi
  msg "Добавих import към get_python_bridge."
else
  msg "Import към get_python_bridge вече присъства."
fi

# b) Добави PythonВикай и PythonЗареди в регистъра на вградените
# Ще инжектираме редовете веднага след първото срещане на RubyВикай (ако съществува).
if grep -q 'RubyВикай' "$VM"; then
  if ! grep -q 'PythonВикай' "$VM"; then
    sed -i '/RubyВикай/s/$/\n        "PythonВикай": lambda name, args=None: get_python_bridge().call(str(name), list(args or [])),\n        "PythonЗареди": lambda модул: get_python_bridge().import_module(str(модул)),/' "$VM"
    msg "Добавих PythonВикай и PythonЗареди."
  else
    msg "PythonВикай вече присъства."
  fi
else
  # резервен вариант: опитай след ключов речник на builtins
  if grep -n '=\s*{' "$VM" | head -n 1 >/dev/null; then
    ln=$(grep -n '=\s*{' "$VM" | head -n 1 | cut -d: -f1)
    awk -v ln="$ln" 'NR==ln{print; print "        \"PythonВикай\": lambda name, args=None: get_python_bridge().call(str(name), list(args or [])),"; print "        \"PythonЗареди\": lambda модул: get_python_bridge().import_module(str(модул)),"; next} {print}' "$VM" > "$VM.tmp" && mv "$VM.tmp" "$VM"
    msg "Добавих PythonВикай/PythonЗареди (fallback позиция)."
  else
    warn "Не намерих подходящо място за вградените функции – провери ръчно core/vm.py."
  fi
fi

# ---- 3) Demo: examples/python_stdlib_demo.zhar ----
DEMO="$ROOT/examples/python_stdlib_demo.zhar"
cat > "$DEMO" <<'ZHAR'
# =========================================
# Python stdlib демо — v1.0
# - Авто-импорт за модули при PythonВикай("модул.функция", [...])
# - Явен импорт: PythonЗареди("име.на.модул")
# ВНИМАНИЕ: без вложени списъци в аргументите, заради quick-лексера.
# =========================================

Печат("== Python stdlib демо v1.0 ==")

# 1) math
корен = PythonВикай("math.sqrt", [9])
Печат("math.sqrt(9) => ")
Печат(корен)

# 2) json
PythonЗареди("json")
обект = PythonВикай("json.loads", ["{\"a\":1,\"b\":2}"])
Печат("json.loads => ")
Печат(обект)

# 3) datetime (вложена атрибутна верига)
време = PythonВикай("datetime.datetime.utcnow", [])
Печат("datetime.utcnow() => ")
Печат(време)

# 4) random
число = PythonВикай("random.randint", [1, 6])
Печат("random.randint(1,6) => ")
Печат(число)

# 5) os.path (изрично зареждане на os)
PythonЗареди("os")
път = PythonВикай("os.path.join", ["a", "b"])
Печат("os.path.join('a','b') => ")
Печат(път)

# 6) Инстансен метод (recv#method) — подобно на Ruby #:
главни = PythonВикай("str#upper", ["zhar"])
Печат("'zhar'.upper() => ")
Печат(главни)

Печат("Готово. Python stdlib работи OK.")
ZHAR
msg "examples/python_stdlib_demo.zhar е създаден."

printf "\n"
msg "Готово. Python bridge е активиран."
echo "Провери с:"
echo "  cd \"$ROOT\""
echo "  zhar run examples/python_stdlib_demo.zhar"
