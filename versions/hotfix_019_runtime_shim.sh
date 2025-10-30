#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/3] Добавям legacy shim в core/compiler.py (compile_source/compile_file)…"
python3 - <<'PY'
import io, os, re, sys
p = "core/compiler.py"
src = io.open(p, encoding="utf-8").read() if os.path.exists(p) else ""
if "def compile_source(" not in src:
    shim = r'''

# ---- Legacy shims for core.runtime.runner ----
def compile_source(src: str, *, engine: str = "vm"):
    """
    Legacy shim: налично само за съвместимост с core.runtime.runner.
    Новият CLI/VM не го използва. Ако бъде извикано, вдига ясна грешка.
    """
    raise NotImplementedError("compile_source() е премахнато в 0.1.9; ползвай CLI с --engine=vm или core.compiler.compile_to_vm върху tuple-AST.")

def compile_file(path: str, *, engine: str = "vm"):
    with open(path, "r", encoding="utf-8") as f:
        return compile_source(f.read(), engine=engine)
'''
    # добави shim в края
    io.open(p, "a", encoding="utf-8").write(shim)
    print("  core/compiler.py: добавен shim compile_source/compile_file")
else:
    print("  core/compiler.py: shim вече съществува (пропускам)")
PY

echo "[2/3] Преинсталация (editable)…"
python3 -m pip install -e .

echo "[3/3] Smoke (VM пътят да стартира без import грешка)…"
set +e
echo -n "Версия: "; zhar -v
zhar -E vm -e 'дай 2+3*4'
zhar -E vm -e 'ако (2<3) тогава дай "ok" край'
set -e
echo "Готово."
