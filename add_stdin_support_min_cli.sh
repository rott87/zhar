#!/usr/bin/env bash
set -Eeuo pipefail
f="cli/zhar.py"
cp -f "$f" "$f.bak.$(date +%Y%m%d_%H%M%S)"

python3 - "$f" <<'PY'
from pathlib import Path
import re, sys
p=Path(sys.argv[1]); s=p.read_text(encoding="utf-8")

# Подменяме cmd_run така, че да приема "-" и /dev/stdin като stdin
s = re.sub(
    r"def\s+cmd_run\(args\):\s*[\s\S]*?return\s+0",
    """def cmd_run(args):
    import sys
    if args.file in ("-", "/dev/stdin"):
        src = sys.stdin.read()
    else:
        with open(args.file, "r", encoding="utf-8") as f:
            src = f.read()
    prog = parse(src)
    _inline_eval(prog)
    return 0""",
    s, flags=re.M
)

p.write_text(s, encoding="utf-8")
print("[OK] CLI пачнат: stdin поддържан (\"-\" и /dev/stdin).")
PY

python3 -m pip install -e . >/dev/null
echo "[OK] Editable преинсталирано."

# Бърз тест:
printf 'Печат( PythonВикай("math.sqrt", [16]) )\n' | zhar -E ast run -
