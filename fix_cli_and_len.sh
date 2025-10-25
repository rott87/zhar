#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/5] Fix: махам топ-левъл позиционния 'file' (конфликт с 'run')..."
python3 - <<'PY'
import io, re, sys
p="cli/zhar.py"
s=io.open(p,encoding="utf-8").read()
# махни само реда с SUPPRESS позиционния file
s2=re.sub(r'^\s*p\.add_argument\(\s*"file"\s*,\s*nargs="\?"\s*,\s*help=argparse\.SUPPRESS\s*\)\s*\n','',s,flags=re.M)
if s2==s:
    print("  (редът вече липсва или е фиксиран)")
else:
    io.open(p,"w",encoding="utf-8").write(s2)
    print("  cli/zhar.py: позиционният file е премахнат.")
PY

echo "[2/5] Fix: Дължина() да работи за списъци/низове коректно..."
python3 - <<'PY'
import io, re
p="core/vm.py"
s=io.open(p,encoding="utf-8").read()
# замени дефиницията на Дължина с универсална
s2=re.sub(r'"Дължина"\s*:\s*lambda\s+s:\s*len\(str\(s\)\)',
          '"Дължина": lambda s: (len(s) if hasattr(s,"__len__") else len(str(s)))',
          s)
if s2!=s:
    io.open(p,"w",encoding="utf-8").write(s2)
    print('  core/vm.py: "Дължина" е поправена.')
else:
    print('  (Дължина вече е коректна или не е намерена старата форма)')
PY

echo "[3/5] Преинсталиране (editable)…"
python3 -m pip install -e .

echo "[4/5] Smoke: stdlib_demo…"
set +e
zhar run examples/stdlib_demo.zhar
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "❌ Smoke fail (rc=$rc)"; exit 2
fi
echo "✅ Smoke OK."

echo "[5/5] Git commit + таг…"
git add -A
git commit -m "CLI: remove top-level positional file (fix run); VM: correct Дължина() for lists/strings; stdlib smoke green" || echo "Няма промени за commit."
TAG="v1.0.0a1-stdlib-fix"
if git show-ref --tags --verify --quiet "refs/tags/$TAG"; then
  TAG="${TAG}-$(date +%Y%m%d_%H%M%S)"
fi
git tag -a "$TAG" -m "$TAG"
git push -u origin HEAD || true
git push origin "$TAG" || true

echo "Готово."
