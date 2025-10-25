#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/3] Patch core/vm.py → run_module: locals да сочи към globals…"
python3 - <<'PY'
import io, re, sys
p="core/vm.py"
s=io.open(p,encoding="utf-8").read()

# 1) frame = Frame(code, globals)  →  frame = Frame(code, globals, globals)
s2 = re.sub(
    r'(def\s+run_module\([\s\S]*?\n\s*globals:\s*Dict\[str,Any\]\s*=\s*dict\(self\.builtins\)\)\s*\n\s*)frame\s*=\s*Frame\s*\(\s*code\s*,\s*globals\s*\)',
    r'\1frame = Frame(code, globals, globals)',
    s, count=1
)

changed = (s2 != s)
if not changed:
    # по-опростен fallback: търсим първото срещане на "def run_module" и реда с "Frame("
    import textwrap
    pat_block = re.compile(r'(def\s+run_module\([\s\S]*?\):\s*)([\s\S]*?)(\n\s*def|\Z)', re.M)
    m = pat_block.search(s)
    if m:
        block = m.group(0)
        block2 = re.sub(r'frame\s*=\s*Frame\s*\(\s*code\s*,\s*globals\s*\)', 'frame = Frame(code, globals, globals)', block, count=1)
        s2 = s.replace(block, block2)
        changed = (s2 != s)

if not changed:
    print("  ! Не намерих шаблона за run_module; пропускам (може вече да е фиксиран).")
else:
    io.open(p,"w",encoding="utf-8").write(s2)
    print("  ✓ run_module: locals → globals")

print("[2/3] Patch core/vm.py → MAKE_FUNCTION: без copy() (динамични глобали)…")
s = io.open(p,encoding="utf-8").read()
s3 = re.sub(
    r'fr\.stack\.append\(\s*Function\s*\(\s*fcode\s*,\s*fr\.globals\.copy\(\)\s*\)\s*\)',
    r'fr.stack.append(Function(fcode, fr.globals))',
    s, count=1
)
if s3 != s:
    io.open(p,"w",encoding="utf-8").write(s3)
    print("  ✓ MAKE_FUNCTION: fr.globals (без copy())")
else:
    print("  (MAKE_FUNCTION вече е без copy() или не е намерен шаблон)")
PY

echo "[3/3] Инсталация + smoke (stdlib_demo)…"
python3 -m pip install -e .
set +e
zhar run examples/stdlib_demo.zhar
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "❌ Smoke fail (rc=$rc)"; exit 2
fi
echo "✅ Smoke OK."

git add -A
git commit -m "VM: module globals = locals @run_module; MAKE_FUNCTION captures fr.globals by ref; stdlib Средно() вижда Сум()" || echo "Няма промени за commit."
TAG="v1.0.0a1-mod-globals"
git tag -a "$TAG" -m "$TAG" 2>/dev/null || true
git push -u origin HEAD || true
git push origin "$TAG" || true
