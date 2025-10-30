#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn(){ printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

# 1) намери корена (където е cli/zhar.py)
find_root(){ local d="$PWD"; while [[ "$d" != "/" ]]; do [[ -f "$d/cli/zhar.py" ]] && { echo "$d"; return 0; }; d="$(dirname "$d")"; done; return 1; }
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

# 1) Увери се, че има модулен import os (в горните редове)
if not re.search(r'^\s*import\s+os\b', s, flags=re.M):
    # добави os към първия import блок
    s = re.sub(r'^\s*import\s+([^\n]+)',
               lambda m: ('import os, ' + m.group(1)) if 'os' not in m.group(1).split(',') else m.group(0),
               s, count=1, flags=re.M)

# 2) Премахни ВСЯКАКЪВ локален "import os" вътре във функции
s = re.sub(r'\n(\s*)import\s+os\s*\n', lambda m: '\n'+m.group(1), s)

# 3) Подмени функцията run(...) с канонична версия (без локални импорти)
run_fn = r'^def\s+run\(\s*cmd\s*,\s*env=None\s*,\s*timeout[^\)]*\)\s*:\s*[\s\S]*?(?=^\s*def\s|\Z)'
canon = (
    "def run(cmd, env=None, timeout=None):\n"
    "    e = os.environ.copy()\n"
    "    if env:\n"
    "        e.update(env)\n"
    "    if timeout is None:\n"
    "        timeout = int(os.getenv('ZHAR_TEST_TIMEOUT', '20'))\n"
    "    return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)\n"
)
if re.search(run_fn, s, flags=re.M):
    s = re.sub(run_fn, canon, s, flags=re.M)
else:
    # Ако не го намерим, просто вмъкни каноничната версия най-отгоре след импортите
    s = re.sub(r'^(.*?)(\n\s*def\s)', lambda m: m.group(1) + "\n" + canon + "\n" + m.group(2), s, count=1, flags=re.S)

p.write_text(s, encoding="utf-8")
print("Patched:", p)
PY

ok "Smoke тестът е коригиран (модулен import os, канонична run())."

# 4) Инсталирай dev зависимости (ако липсват)
python3 -m pip install -U pytest pytest-cov coverage >/dev/null || true
ok "pytest/coverage налични."

# 5) Пусни тестове с щедри таймаути
export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1
export ZHAR_TEST_TIMEOUT="${ZHAR_TEST_TIMEOUT:-25}"
export ZHAR_BRIDGE_TIMEOUT_SECS="${ZHAR_BRIDGE_TIMEOUT_SECS:-20}"

set +e
pytest -q
RC=$?
set -e

if [[ $RC -ne 0 ]]; then
  err "Тестовете се провалиха (код $RC). Виж логовете по-горе. При нужда: tail -n 200 logs/bridges/ruby.log"
fi
ok "Всички тестове са зелени."

# 6) (по избор) Комит на фикса
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add "$TST"
  if ! git diff --cached --quiet; then
    git commit -m "test(smoke): фиксиран UnboundLocalError (os) и нормализирана run() с ENV таймаут"
    ok "Комитнато."
  else
    warn "Няма промени за комит."
  fi
fi
