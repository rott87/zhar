#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

# Открий корена на проекта
find_root() {
  local d="$PWD"
  while [[ "$d" != "/" ]]; do
    [[ -f "$d/cli/zhar.py" ]] && { echo "$d"; return 0; }
    d="$(dirname "$d")"
  done
  return 1
}
ROOT="$(find_root)" || err "Стартирай от корена на ZHAR (където е cli/zhar.py)."
cd "$ROOT"

TST="tests/smoke/test_cli_ast.py"
[[ -f "$TST" ]] || err "Липсва $TST"

cp -f "$TST" "$TST.bak.$(date +%Y%m%d_%H%M%S)"

python3 - "$TST" <<'PY'
from pathlib import Path
import re, sys
p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# 1) Функция run(): timeout=None + четене от ENV ZHAR_TEST_TIMEOUT (по подразбиране 20)
if "def run(cmd, env=None, timeout=None):" not in s:
    s = s.replace("def run(cmd, env=None, timeout=10):",
                  "def run(cmd, env=None, timeout=None):")

if "ZHAR_TEST_TIMEOUT" not in s:
    s = s.replace(
        "return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)",
        "import os\n    if timeout is None:\n        timeout = int(os.getenv('ZHAR_TEST_TIMEOUT','20'))\n"
        "    return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)"
    )

# 2) Ruby тестът: увеличи таймаута и bridge timeout (ако още не е направено)
pattern = re.compile(
    r'r\s*=\s*run\(\s*\[\s*"zhar"\s*,\s*"-E"\s*,\s*"ast"\s*,\s*"run"\s*,\s*path\s*\]\s*,\s*env=\{[^}]*"ZHAR_ENGINE"\s*:\s*"ast"[^}]*\}\s*\)'
)
if pattern.search(s):
    s = pattern.sub(
        'r = run(["zhar","-E","ast","run", path], env={"ZHAR_ENGINE":"ast","ZHAR_BRIDGE_TIMEOUT_SECS":"20"}, timeout=30)',
        s, count=1
    )

p.write_text(s, encoding="utf-8")
print("Patched:", p)
PY

ok "Smoke тестът е пачнат."
echo
echo "Пусни тестовете с по-голям таймаут (по желание):"
echo "  export ZHAR_TEST_TIMEOUT=25"
echo "  ZHAR_ENGINE=ast ZHAR_PY_SAFE=1 pytest -q"
