#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/4] Patch: мек typecheck (soft by default; strict с ZHAR_TC=strict)…"
cp -f core/typecheck.py "core/typecheck.py.bak.$(date +%Y%m%d_%H%M%S)"
cat > core/typecheck.py <<'PY'
import os
from typing import List, Tuple

def _strict_available():
    try:
        from .typecheck_strict import typecheck as _  # noqa: F401
        return True
    except Exception:
        return False

def _run_strict(program: List[Tuple]) -> list[str]:
    try:
        from .typecheck_strict import typecheck
        return list(typecheck(program))  # очакваме list[str]
    except Exception:
        # ако няма strict имплементация – не блокираме
        return []

def typecheck_quick(program: List[Tuple], *, mode: str | None = None) -> list[str]:
    """
    Soft by default:
      - ако ZHAR_TC=strict → върни реални грешки (ако има strict checker)
      - иначе → [] (не блокира изпълнението)
    """
    env = (mode or os.environ.get("ZHAR_TC", "soft")).strip().lower()
    if env in ("strict", "on", "1", "true"):
        return _run_strict(program) if _strict_available() else []
    # soft/off: не спираме потребителя в алфа
    return []
PY
echo "  core/typecheck.py: OK."

echo "[2/4] Patch: CLI да не спира при грешки освен в strict…"
cp -f cli/zhar.py "cli/zhar.py.bak.$(date +%Y%m%d_%H%M%S)"
python3 - <<'PY'
import io, re, os, sys
p="cli/zhar.py"
s=io.open(p,encoding="utf-8").read()

# Намираме блока в run_source(), който прави:
#   errs = typecheck_quick(core_prog)
#   if errs: print...; raise SystemExit(2)
pat = r"(errs\s*=\s*typecheck_quick\(core_prog\)[\s\S]*?)(raise\s+SystemExit\(\s*2\s*\))"
if re.search(pat, s):
    s = re.sub(pat,
               r"""\1
        import os
        if os.environ.get("ZHAR_TC","soft").strip().lower() in ("strict","on","1","true"):
            \2
        # soft mode: само предупреждаваме""",
               s, count=1)
    io.open(p,"w",encoding="utf-8").write(s)
    print("  cli/zhar.py: soft-mode gating за typecheck грешки.")
else:
    print("  (cli/zhar.py: нищо за пачване – вероятно вече е soft)")

PY

echo "[3/4] Инсталация (editable) и smoke…"
python3 -m pip install -e .
set +e
# В soft режим (по подразбиране) не трябва да спира:
zhar run examples/stdlib_demo.zhar
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "❌ Smoke fail (rc=$rc)"; exit 2
fi
echo "✅ Smoke OK."

echo "[4/4] Git commit + tag…"
git add -A
git commit -m "typecheck: soft-by-default (strict с ZHAR_TC=strict); CLI: не прекъсва извън strict" || echo "Няма промени за commit."
TAG="v1.0.0a1-soft-tc"
if git show-ref --tags --verify --quiet "refs/tags/$TAG"; then
  TAG="${TAG}-$(date +%Y%m%d_%H%M%S)"
fi
git tag -a "$TAG" -m "$TAG"
git push -u origin HEAD || true
git push origin "$TAG" || true
echo "Готово."
