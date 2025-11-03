#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

FILE="core/compiler.py"
[[ -f "$FILE" ]] || { echo "Грешка: липсва $FILE"; exit 1; }

echo "[1/4] Архив на $FILE..."
cp -f "$FILE" "core/compiler.py.bak.$(date +%Y%m%d_%H%M%S)"

echo "[2/4] Добавяне на legacy шими (compile_source/compile_file/Compiler)..."

# Ако липсва compile_source(), добави shim (с ясно съобщение).
if ! grep -qE 'def[[:space:]]+compile_source\(' "$FILE"; then
  cat >> "$FILE" <<'PY'

# ---- Legacy shims for old core.runtime imports (0.1.9+) ----
def compile_source(src: str, *, engine: str = "vm"):
    """
    Legacy shim: оставено само за съвместимост на импорти.
    Новият CLI/VM не го използва. Ако бъде извикано → NotImplementedError.
    """
    raise NotImplementedError(
        "compile_source() е премахнато в 0.1.9; ползвайте CLI (zhar -E vm) "
        "или core.compiler.compile_to_vm върху tuple-AST."
    )

def compile_file(path: str, *, engine: str = "vm"):
    with open(path, "r", encoding="utf-8") as f:
        return compile_source(f.read(), engine=engine)
PY
  echo "  добавен shim: compile_source()/compile_file()"
else
  echo "  вече има compile_source() — пропускам."
fi

# Ако липсва клас Compiler, добави минимален shim.
if ! grep -qE 'class[[:space:]]+Compiler\b' "$FILE"; then
  cat >> "$FILE" <<'PY'

class Compiler:
    """
    Legacy shim клас за старите импорти (core.__init__/runtime).
    Не се използва от новия VM път.
    """
    def __init__(self, *args, **kwargs):
        pass

    def compile(self, *args, **kwargs):
        raise NotImplementedError(
            "Compiler.compile() е премахнат в 0.1.9; ползвайте compile_to_vm(...) "
            "или CLI с --engine=vm."
        )

    def compile_source(self, src: str, *args, **kwargs):
        raise NotImplementedError(
            "Compiler.compile_source() е премахнат в 0.1.9; ползвайте CLI (zhar -E vm)."
        )

    def compile_file(self, path: str, *args, **kwargs):
        with open(path, "r", encoding="utf-8") as f:
            return self.compile_source(f.read(), *args, **kwargs)
PY
  echo "  добавен shim: class Compiler"
else
  echo "  вече има class Compiler — пропускам."
fi

echo "[3/4] Инсталация (editable)..."
python3 -m pip install -e .

echo "[4/4] Smoke тестове..."
set +e
echo -n "Версия: "; zhar -v
zhar -E vm -e 'дай 2+3*4'            # очаквано: 14
zhar -E vm -e 'ако (2<3) тогава дай "ok" край'
set -e
echo "Готово."
