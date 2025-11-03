# fix_numbers_ints.sh
#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="${1:-$PWD}"

AST="$ROOT/core/syntax/ast.py"
PAR="$ROOT/core/syntax/parser.py"

[[ -f "$AST" && -f "$PAR" ]] || { echo "[ERR] Не намерих $AST или $PAR"; exit 1; }

# 1) AST: Number.value да допуска int или float
python3 - "$AST" <<'PY'
import sys, re, pathlib
p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
# смени анотацията "value: float" → "value: object" (нека е максимално съвместимо)
s = re.sub(r"(@dataclass\s+class\s+Number\(Expr\):\s*\n\s*value:\s*)float\b",
           r"\1object", s, flags=re.S)
p.write_text(s, encoding="utf-8")
print("[OK] ast.Number.value → object")
PY

# 2) Parser: NUMBER → int ако няма '.'/e/E, иначе float
python3 - "$PAR" <<'PY'
import sys, re, pathlib
p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# намери мястото, където се прави Number(..., float(t.value))
s = re.sub(
    r"""elif\s+t\.kind=="NUMBER":\s*\n\s*self\.i\+=1\s*\n\s*node\s*=\s*Number\(t\.line,\s*t\.col,\s*float\(t\.value\)\)""",
    r"""elif t.kind=="NUMBER":\n            self.i+=1\n            _num = t.value\n            if ("." in _num) or ("e" in _num) or ("E" in _num):\n                node = Number(t.line, t.col, float(_num))\n            else:\n                node = Number(t.line, t.col, int(_num))""",
    s
)

# ако по-горното не намери точен мач, опитай по-гъвкав вариант
if "Number(t.line, t.col, float(t.value))" in s:
    s = s.replace("Number(t.line, t.col, float(t.value))",
                  "Number(t.line, t.col, (float(t.value) if ('.' in t.value or 'e' in t.value or 'E' in t.value) else int(t.value)))")

p.write_text(s, encoding="utf-8")
print("[OK] parser: NUMBER → int/float")
PY

echo "[OK] Пачът е приложен. Преинсталация (editable)…"
cd "$ROOT"
python3 -m pip install -e . >/dev/null
echo "[OK] Готово."
