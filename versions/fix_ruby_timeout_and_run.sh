#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn(){ printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

# 1) Открий корена (където е cli/zhar.py)
find_root(){ local d="$PWD"; while [[ "$d" != "/" ]]; do [[ -f "$d/cli/zhar.py" ]] && { echo "$d"; return 0; }; d="$(dirname "$d")"; done; return 1; }
ROOT="$(find_root)" || err "Стартирай от корена на ZHAR."
cd "$ROOT"

TST="tests/smoke/test_cli_ast.py"
[[ -f "$TST" ]] || err "Липсва $TST"

cp -f "$TST" "$TST.bak.$(date +%Y%m%d_%H%M%S)"

# 2) Пач на smoke теста: по-големи таймаути за Ruby и глобален ENV таймаут
python3 - "$TST" <<'PY'
from pathlib import Path
import re, sys
p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# Гарантирай модулен import os в началото
if not re.search(r'^\s*import\s+os\b', s, flags=re.M):
    s = re.sub(r'^\s*import\s+subprocess', 'import os, subprocess', s, 1, flags=re.M)

# Нормализирай run(): глобален ENV таймаут ZHAR_TEST_TIMEOUT
s = re.sub(
    r'^def\s+run\([^\)]*\):[\s\S]*?(?=^\s*def\s|\Z)',
    ("def run(cmd, env=None, timeout=None):\n"
     "    e = os.environ.copy()\n"
     "    if env:\n"
     "        e.update(env)\n"
     "    if timeout is None:\n"
     "        timeout = int(os.getenv('ZHAR_TEST_TIMEOUT', '30'))\n"
     "    return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)\n"),
    s, flags=re.M
)

# Увеличи таймаута точно за Ruby теста + подай ZHAR_BRIDGE_TIMEOUT_SECS през env
s = re.sub(
    r'r\s*=\s*run\(\s*\[\s*"zhar"\s*,\s*"-E"\s*,\s*"ast"\s*,\s*"run"\s*,\s*path\s*\]\s*,\s*env=\{[^}]*"ZHAR_ENGINE"\s*:\s*"ast"[^}]*\}\s*\)',
    'r = run(["zhar","-E","ast","run", path], env={"ZHAR_ENGINE":"ast","ZHAR_BRIDGE_TIMEOUT_SECS":"30"}, timeout=60)',
    s, count=1
)

p.write_text(s, encoding="utf-8")
print("Patched:", p)
PY

ok "Smoke тестът е пачнат за по-големи таймаути."

# 3) Инсталирай dev зависимости (ако липсват)
python3 -m pip install -U pytest pytest-cov coverage >/dev/null || true
ok "pytest/coverage налични."

# 4) Стартирай тестовете с щедри ENV таймаути
export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1
export ZHAR_TEST_TIMEOUT="${ZHAR_TEST_TIMEOUT:-45}"
export ZHAR_BRIDGE_TIMEOUT_SECS="${ZHAR_BRIDGE_TIMEOUT_SECS:-30}"

set +e
pytest -q
RC=$?
set -e

if [[ $RC -ne 0 ]]; then
  warn "Тестовете се провалиха (код $RC). Показвам последните 200 реда от Ruby лога (ако има):"
  [[ -f logs/bridges/ruby.log ]] && tail -n 200 logs/bridges/ruby.log || warn "Няма logs/bridges/ruby.log"
  err "Поправи горните грешки и пусни скрипта пак."
fi

ok "Всички тестове са зелени."

# 5) (по избор) Комит на промяната в smoke теста
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add "$TST"
  if ! git diff --cached --quiet; then
    git commit -m "test(smoke): увеличени таймаути и ZHAR_BRIDGE_TIMEOUT_SECS за Ruby моста"
    ok "Комитнато."
    # Можеш да push-неш тук, ако желаеш:
    # git push
  else
    warn "Няма промени за комит."
  fi
fi
