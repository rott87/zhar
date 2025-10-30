#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn(){ printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

# корен (където е cli/zhar.py)
find_root(){ local d="$PWD"; while [[ "$d" != "/" ]]; do [[ -f "$d/cli/zhar.py" ]] && { echo "$d"; return 0; }; d="$(dirname "$d")"; done; return 1; }
ROOT="$(find_root)" || err "Стартирай от корена на ZHAR."
cd "$ROOT"

TST="tests/smoke/test_cli_ast.py"
[[ -f "$TST" ]] || err "Липсва $TST"

# 1) .coveragerc – конфигурация за по-качествени отчети
cat > .coveragerc <<'RC'
[run]
branch = True
parallel = True
dynamic_context = test_function
source =
    cli
    core

[report]
exclude_lines =
    pragma: no cover
    if __name__ == .__main__.:
show_missing = True
skip_covered = True
RC
ok "Написан .coveragerc"

# 2) Пач на smoke теста: използвай sys.executable -m cli.zhar вместо `zhar`
cp -f "$TST" "$TST.bak.$(date +%Y%m%d_%H%M%S)"

python3 - "$TST" <<'PY'
from pathlib import Path
import re, sys
p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# Увери се, че имаме import sys най-горе
if not re.search(r'^\s*import\s+sys\b', s, flags=re.M):
    s = re.sub(r'^\s*import\s+os\b', 'import os, sys', s, count=1, flags=re.M)

# Хелпърът run() да приема командата; ще подаваме sys.executable -m cli.zhar
# Заменяме всички срещания на ["zhar", ...] с [sys.executable, "-m", "cli.zhar", ...]
s = re.sub(
    r'\[\s*"zhar"\s*,',
    '[sys.executable, "-m", "cli.zhar",',
    s
)

Path(sys.argv[1]).write_text(s, encoding="utf-8")
print("Patched:", p)
PY
ok "Smoke тестът е преправен да стартира модулно (coverage-friendly)."

# 3) Увери се, че dev зависимости са налични
python3 -m pip install -U pytest pytest-cov coverage >/dev/null || true
ok "pytest/coverage налични."

# 4) Пусни тестовете с coverage
export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1
export ZHAR_TEST_TIMEOUT="${ZHAR_TEST_TIMEOUT:-35}"
export ZHAR_BRIDGE_TIMEOUT_SECS="${ZHAR_BRIDGE_TIMEOUT_SECS:-35}"
pytest -q

# 5) Пълен отчет за покритие (по желание)
echo
coverage report -m || true

# 6) (по избор) Комит
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add .coveragerc "$TST"
  if ! git diff --cached --quiet; then
    git commit -m "test(smoke): стартиране чрез 'python -m cli.zhar' за валидно coverage; добавен .coveragerc"
    ok "Комитнато."
  else
    warn "Няма промени за комит."
  fi
fi
