#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/3] Пач на core/vm.py (махни локалния 'import cmath, math'; добави глобален 'import cmath')..."
python3 - <<'PY'
import io, re, sys
p="core/vm.py"
s=io.open(p, encoding="utf-8").read()

changed=False

# 1) махни локалния import cmath, math (ако присъства вътре в метод)
s2 = re.sub(r'^\s*import\s+cmath\s*,\s*math\s*\r?\n', '', s, flags=re.M)
if s2 != s:
    s = s2; changed=True; print("  - removed local 'import cmath, math'")

# 2) ако няма глобален import cmath, добави го след реда с 'import math, time, random'
if not re.search(r'^\s*import\s+cmath\b', s, flags=re.M):
    s = re.sub(r'^(import\s+math\s*,\s*time\s*,\s*random\s*)\r?\n',
               r'\1\nimport cmath\n', s, count=1, flags=re.M)
    if not re.search(r'^\s*import\s+cmath\b', s, flags=re.M):
        # ако горното не уцели — просто добави най-отгоре втори ред
        s = re.sub(r'^', 'import cmath\n', s, count=1, flags=re.M)
    changed=True
    print("  - added global 'import cmath'")

if changed:
    io.open(p, "w", encoding="utf-8").write(s)
else:
    print("  (vm.py вече е коректен)")
PY

echo "[2/3] Инсталация (editable) и smoke…"
python3 -m pip install -e .
set +e
zhar run examples/stdlib_demo.zhar
rc1=$?
zhar run examples/linalg_demo.zhar
rc2=$?
zhar run examples/complex_demo.zhar
rc3=$?
set -e
echo "Резултати: stdlib_demo=$rc1, linalg_demo=$rc2, complex_demo=$rc3"
if [[ $rc1 -ne 0 || $rc2 -ne 0 || $rc3 -ne 0 ]]; then
  echo "❌ Smoke fail"; exit 2
fi
echo "✅ Smoke OK."

echo "[3/3] Git commit + tag…"
git add -A
git commit -m "VM: remove local 'import cmath, math'; add global 'import cmath' to avoid UnboundLocalError; math stdlib smoke green" || echo "Няма промени за commit."
TAG="v1.0.0a1-math-unbound-fix"
git tag -a "$TAG" -m "$TAG" 2>/dev/null || true
git push -u origin HEAD || true
git push origin "$TAG" || true
echo "Готово."
