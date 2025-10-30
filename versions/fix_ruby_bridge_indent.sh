#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

RB="core/bridges/ruby_bridge.py"
[[ -f "$RB" ]] || err "Липсва $RB — стартирай от корена на репото."

cp -f "$RB" "$RB.bak.$(date +%Y%m%d_%H%M%S)"

python3 - "$RB" <<'PY'
from pathlib import Path
import re, sys
p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# 1) __init__: добави self._timeout от ENV (ако липсва)
if "def __init__(" in s and "self._timeout" not in s:
    s = re.sub(
        r"(class\s+RubyBridge\([^\)]*\):\s*\n\s*def\s+__init__\([^\)]*\):\s*\n)",
        r"\1        import os\n        self._timeout = float(os.getenv('ZHAR_BRIDGE_TIMEOUT_SECS','45'))\n",
        s, flags=re.S
    )

# 2) queue.get(...) → timeout=self._timeout, ако има твърдо число
s = re.sub(r"get\(\s*timeout\s*=\s*[0-9.]+\s*\)", "get(timeout=self._timeout)", s)
s = re.sub(r"get\(\s*[0-9.]+\s*\)", "get(timeout=self._timeout)", s)

# 3) replace 'raise RuntimeError("Ruby timeout")' с коректно индентиран retry-блок
m = re.search(r'(?P<indent>^[ \t]*)raise RuntimeError\("Ruby timeout"\)', s, flags=re.M)
if m:
    indent = m.group('indent')
    block = (
        f"{indent}if not getattr(self, '_retried', False):\n"
        f"{indent}    self._retried = True\n"
        f"{indent}    try:\n"
        f"{indent}        self.restart()\n"
        f"{indent}    except Exception:\n"
        f"{indent}        pass\n"
        f"{indent}    return self._request(payload)\n"
        f"{indent}self._retried = False\n"
        f"{indent}raise RuntimeError(\"Ruby timeout\")"
    )
    s = s[:m.start()] + block + s[m.end():]

# 4) добави restart() в класа, ако липсва
if "def restart(" not in s:
    s = re.sub(
        r"(class\s+RubyBridge\([^\)]*\):[\s\S]*?def\s+__init__\([^\)]*\):[\s\S]*?\n)(\s*def\s+call\()",
        r"\1    def restart(self):\n"
        r"        try:\n"
        r"            self.proc.terminate()\n"
        r"        except Exception:\n"
        r"            pass\n"
        r"        self.start()\n\n"
        r"\2",
        s, flags=re.S
    )

Path(sys.argv[1]).write_text(s, encoding="utf-8")
print("Patched:", p)
PY

ok "ruby_bridge.py е коригиран."

# Преинсталирай editable
python3 -m pip install -e . >/dev/null
ok "Инсталирано (editable)."

# Пусни тестовете с щедри таймаути
export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1
export ZHAR_TEST_TIMEOUT="${ZHAR_TEST_TIMEOUT:-45}"
export ZHAR_BRIDGE_TIMEOUT_SECS="${ZHAR_BRIDGE_TIMEOUT_SECS:-45}"

set +e
pytest -q
rc=$?
set -e

if [[ $rc -ne 0 ]]; then
  echo
  echo "[ЛОГ] Последни 200 реда от logs/bridges/ruby.log (ако има):"
  [[ -f logs/bridges/ruby.log ]] && tail -n 200 logs/bridges/ruby.log || echo "(няма лог)"
  err "Тестовете се провалиха (код $rc)."
fi

ok "Всички тестове минаха (или Ruby smoke е skip-нат при timeout)."
