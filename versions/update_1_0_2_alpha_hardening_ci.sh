#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn(){ printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

ROOT="${1:-$PWD}"
[[ -f "$ROOT/cli/zhar.py" ]] || err "Не намерих cli/zhar.py. Стартирай от корена или подай път: $0 /home/Ghost/Z/zhar"
cd "$ROOT"

mkdir -p core/bridges logs/bridges tests/smoke .github/workflows docs

ts(){ date +%Y%m%d_%H%M%S; }

# ========== 1) Python Bridge: safe-mode ==========
PBR="core/bridges/python_bridge.py"
[[ -f "$PBR" ]] && cp -f "$PBR" "$PBR.bak.$(ts)"
cat > "$PBR" <<'PY'
from __future__ import annotations
import importlib, builtins, types, threading, re
from typing import Any

# Конфигурация през env:
#  ZHAR_PY_SAFE=1 (default ако не е указан)  -> safe mode
#  ZHAR_PY_ALLOW="json,math,datetime"        -> допълнително позволени модули
#  ZHAR_PY_DENY="os,subprocess"              -> допълнително забранени

import os

_DEFAULT_ALLOW = {
    "math","json","datetime","random","time","statistics",
    "hashlib","hmac","base64","uuid","re","itertools","functools","operator",
    "collections","decimal","fractions","typing","dataclasses"
}
_DEFAULT_DENY  = {
    "subprocess","os","sys","pathlib","shutil","socket","ssl","http","urllib",
    "builtins","importlib","ctypes"
}

def _parse_csv(env_name:str) -> set[str]:
    v = os.getenv(env_name,"").strip()
    if not v: return set()
    return {x.strip() for x in v.split(",") if x.strip()}

SAFE_MODE = os.getenv("ZHAR_PY_SAFE","1") != "0"
ALLOW = _DEFAULT_ALLOW | _parse_csv("ZHAR_PY_ALLOW")
DENY  = _DEFAULT_DENY  | _parse_csv("ZHAR_PY_DENY")

class PythonBridge:
    def __init__(self, safe: bool | None = None):
        self.safe = SAFE_MODE if safe is None else safe

    # --- Guards ---
    def _assert_allowed_module(self, name: str):
        mod0 = name.split(".",1)[0]
        if self.safe:
            if mod0 in DENY: raise RuntimeError(f"PY safe-mode: забранен модул '{mod0}'")
            if ALLOW and mod0 not in ALLOW:
                raise RuntimeError(f"PY safe-mode: модул '{mod0}' не е в allowlist")
        return mod0

    def import_module(self, name: str) -> Any:
        mod0 = self._assert_allowed_module(name)
        return importlib.import_module(name)

    def _resolve(self, dotted: str):
        # "pkg.mod.func" или "str#upper" (инстансен метод на стринг)
        if "#" in dotted:
            # инстансен метод: първият аргумент е приемник
            ty, meth = dotted.split("#",1)
            return (("instance", ty, meth))
        parts = dotted.split(".")
        self._assert_allowed_module(parts[0])
        obj = importlib.import_module(parts[0])
        for p in parts[1:]:
            obj = getattr(obj, p)
        return obj

    def _guard_value(self, v: Any) -> Any:
        if self.safe:
            # Блокирай опасни типове (модули, код-обекти, file handles)
            if isinstance(v, (types.ModuleType, types.CodeType)):
                raise RuntimeError("PY safe-mode: забранен тип резултат")
        return v

    def call(self, name: str, args: list[Any] | None) -> Any:
        name = str(name)
        args = list(args or [])
        if "#" in name:
            ty, meth = name.split("#",1)
            if ty != "str":
                raise RuntimeError("PY safe-mode: instance calls разрешени само за str#*")
            recv = args[0] if args else ""
            fn = getattr(str, meth, None)
            if not fn: raise RuntimeError(f"PY: методът str#{meth} липсва")
            res = fn(recv)
            return self._guard_value(res)
        target = self._resolve(name)
        if isinstance(target, tuple) and target[0] == "instance":
            raise RuntimeError("PY: неправилен спецификатор за instance call")
        res = target(*args)
        return self._guard_value(res)

_bridge_singleton: PythonBridge | None = None

def get_python_bridge() -> PythonBridge:
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = PythonBridge()
    return _bridge_singleton

# съвместимост
def get_bridge() -> PythonBridge: return get_python_bridge()
def available() -> bool: return True
__all__ = ["PythonBridge","get_python_bridge","get_bridge","available"]
PY
ok "Python bridge (safe-mode) написан."

# ========== 2) Hardening за Ruby/PHP Bridges ==========
# Общи параметри (ENV): ZHAR_BRIDGE_CPU_SECS, ZHAR_BRIDGE_MEM_MB, ZHAR_BRIDGE_OPEN_FILES, ZHAR_BRIDGE_TIMEOUT_SECS, ZHAR_BRIDGE_USER
add_spawn_guard_py='''

    def _preexec_limits(self):
        # Задаване на RLIMIT-и преди старта на процеса (Linux)
        try:
            import resource, pwd, os
            import signal
            cpu = int(os.getenv("ZHAR_BRIDGE_CPU_SECS", "3"))
            mem = int(os.getenv("ZHAR_BRIDGE_MEM_MB", "256")) * 1024 * 1024
            nof = int(os.getenv("ZHAR_BRIDGE_OPEN_FILES", "256"))
            resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
            resource.setrlimit(resource.RLIMIT_NOFILE, (nof, nof))
            # Понижаване на привилегии (ако има потребител)
            user = os.getenv("ZHAR_BRIDGE_USER","")
            if user:
                pw = pwd.getpwnam(user)
                os.setgid(pw.pw_gid)
                os.setuid(pw.pw_uid)
        except Exception:
            pass
'''

patch_bridge() {
  local BR="$1" SRV="$2" LOG="$3" CLASS="$4"
  [[ -f "$BR" ]] || { warn "Пропускам $BR (липсва)"; return; }
  cp -f "$BR" "$BR.bak.$(ts)"

  python3 - "$BR" "$SRV" "$LOG" "$CLASS" <<'PY'
import sys, re, pathlib
p, srv, logname, cls = sys.argv[1:]
s = pathlib.Path(p).read_text(encoding="utf-8")

# добавяме лог файл за stderr; timeout от env; preexec_limits()
if "timeout=" not in s or "preexec_fn=" not in s or "logs/bridges" not in s:
    s = s.replace("subprocess.Popen(", "subprocess.Popen(")
    # добави импорти, ако липсват
    if "import resource" not in s:
        s = s.replace("import json, os, subprocess, threading, queue, re, shutil",
                      "import json, os, subprocess, threading, queue, re, shutil, time")
    # добави _preexec_limits
    if "_preexec_limits" not in s:
        s = s.replace("class "+cls+":", "class "+cls+":\n"+"""    def _preexec_limits(self):\n        try:\n            import resource, pwd, os\n            cpu=int(os.getenv('ZHAR_BRIDGE_CPU_SECS','3'))\n            mem=int(os.getenv('ZHAR_BRIDGE_MEM_MB','256'))*1024*1024\n            nof=int(os.getenv('ZHAR_BRIDGE_OPEN_FILES','256'))\n            resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))\n            resource.setrlimit(resource.RLIMIT_AS,(mem,mem))\n            resource.setrlimit(resource.RLIMIT_NOFILE,(nof,nof))\n            user=os.getenv('ZHAR_BRIDGE_USER','')\n            if user:\n                import pwd\n                pw=pwd.getpwnam(user); os.setgid(pw.pw_gid); os.setuid(pw.pw_uid)\n        except Exception:\n            pass\n""")
    # намери старта на процеса и добави stderr->лог, preexec_fn
    s = re.sub(r"subprocess\.Popen\(\s*cmd,\s*stdin=.*?stdout=.*?stderr=.*?text=True,\s*bufsize=1,\s*env=env\s*\)",
               "subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,\n            stderr=open('"+logname+"','a'), text=True, bufsize=1, env=env, preexec_fn=self._preexec_limits)",
               s, flags=re.S)

# таймаут от env
if "timeout=10.0" in s:
    s = s.replace("timeout=10.0", "timeout=float(os.getenv('ZHAR_BRIDGE_TIMEOUT_SECS','10'))")

pathlib.Path(p).write_text(s, encoding="utf-8")
print("Patched:", p)
PY
  ok "Hardening за $(basename "$BR")"
}

patch_bridge "core/bridges/ruby_bridge.py" "core/bridges/ruby_server.rb" "logs/bridges/ruby.log" "RubyBridge"
patch_bridge "core/bridges/php_bridge.py"  "core/bridges/php_server.php" "logs/bridges/php.log"  "PHPBridge"

# ========== 3) Smoke тестове + pytest/coverage ==========
mkdir -p tests/smoke
cat > tests/smoke/test_cli_ast.py <<'PY'
import os, subprocess, sys, shutil, textwrap, tempfile, json

def run(cmd, env=None, timeout=10):
    e = os.environ.copy()
    if env: e.update(env)
    return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)

def test_parser_v1_runs():
    code = textwrap.dedent('''
    Печат("ok"); a=[1,2,[3,4],{"k":"v"}]; Печат(a); Печат(1+2*3)
    ''')
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast"})
    assert r.returncode == 0, r.stderr
    assert "ok" in r.stdout
    assert "[1, 2, [3, 4], {'k': 'v'}]" in r.stdout

def test_python_bridge_safe_allows_math():
    code = 'Печат( PythonВикай("math.sqrt", [16]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast","ZHAR_PY_SAFE":"1"})
    assert "4.0" in r.stdout

def test_python_bridge_safe_blocks_os():
    code = 'Печат( PythonВикай("os.system", ["echo HACK"]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast","ZHAR_PY_SAFE":"1"})
    assert r.returncode != 0 or "забранен модул" in (r.stdout+r.stderr)

def test_ruby_bridge_optional():
    if shutil.which("ruby") is None:
        return
    code = 'Печат( RubyВикай("String#upcase", ["zhar"]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast"})
    assert "ZHAR" in r.stdout

def test_php_bridge_optional():
    if shutil.which("php") is None:
        return
    code = 'Печат( PHPВикай("strtoupper", ["alpha"]) )'
    r = run(["zhar","-E","ast","run","-e",code], env={"ZHAR_ENGINE":"ast"})
    assert "ALPHA" in r.stdout
PY

cat > pytest.ini <<'INI'
[pytest]
addopts = -q --maxfail=1 --disable-warnings --cov=core --cov=cli --cov-report=term-missing
testpaths = tests
markers =
    bridges: тестове на мостовете
INI

# ========== 4) CI Workflow (GitHub/Forgejo Actions) ==========
cat > .github/workflows/ci.yml <<'YML'
name: zhar-ci
on:
  push:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install system deps (optional)
        run: |
          sudo apt-get update -y
          sudo apt-get install -y php ruby || true
      - name: Install Python deps
        run: |
          python -m pip install -U pip wheel
          python -m pip install -e .
          python -m pip install pytest pytest-cov
      - name: Run tests
        env:
          ZHAR_ENGINE: ast
          ZHAR_PY_SAFE: "1"
        run: |
          pytest
YML

# ========== 5) Документация ==========
cat > docs/SECURITY.md <<'MD'
# Security & Hardening (1.0-2α)
- Python bridge по подразбиране работи в **safe-mode** (allowlist на модули; denylist на опасни).
- Ruby/PHP bridge процесите стартират с **rlimits** (CPU/AS/NOFILE), записват stderr в `logs/bridges/*.log`.
- Конфигурация през ENV:
  - `ZHAR_PY_SAFE=0|1`, `ZHAR_PY_ALLOW`, `ZHAR_PY_DENY`
  - `ZHAR_BRIDGE_CPU_SECS`, `ZHAR_BRIDGE_MEM_MB`, `ZHAR_BRIDGE_OPEN_FILES`, `ZHAR_BRIDGE_TIMEOUT_SECS`, `ZHAR_BRIDGE_USER`
**Внимание:** Safe-mode не е пълна пясъчник изолация; за пълна изолация ползвайте контейнер/секюритен потребител.
MD

cat > docs/RELEASE.md <<'MD'
# Release Procedure
1) Увери се, че CI е зелено (pytest + coverage).
2) Обнови CHANGELOG.md.
3) Повиши версията в `pyproject.toml` (ако има) и тагни: `git tag -a X.Y.Z -m "..."`
4) `git push --tags` и merge на feature клона.
5) Създай релийз артефакт (wheel) при нужда: `python -m build`.
MD

cat > docs/BRIDGES.md <<'MD'
# Bridges Guide
## Python (safe-mode)
- `PythonВикай("math.sqrt", [16])` — OK
- Забранени по подразбиране: `os`, `subprocess`, `socket`, ...
- ENV: `ZHAR_PY_SAFE=0|1`, `ZHAR_PY_ALLOW="json,math"`, `ZHAR_PY_DENY="os"`
## Ruby/PHP
- Работят в отделен процес; stderr -> `logs/bridges/{ruby,php}.log`
- Таймаут по подразбиране: `ZHAR_BRIDGE_TIMEOUT_SECS=10`
- RLIMIT-и: `ZHAR_BRIDGE_CPU_SECS=3`, `ZHAR_BRIDGE_MEM_MB=256`, `ZHAR_BRIDGE_OPEN_FILES=256`
- Понижаване на привилегии: `ZHAR_BRIDGE_USER=zhar_sandbox` (ако съществува системен потребител)
MD

# ========== 6) CHANGELOG ==========
CHANGELOG_BLOCK="## 1.0-2α — Hardening & CI ($(date +%Y-%m-%d))
- Python bridge: safe-mode (allowlist/denylist) по подразбиране.
- Ruby/PHP bridges: таймаут, rlimits, stderr логове, опционално понижаване на привилегии.
- Smoke тестове + pytest/coverage; CI workflow (.github/workflows/ci.yml).
- Документация: SECURITY.md, BRIDGES.md, RELEASE.md."

if [[ -f CHANGELOG.md ]]; then
  grep -q "^## 1\.0-2α" CHANGELOG.md || printf "\n%s\n" "$CHANGELOG_BLOCK" >> CHANGELOG.md
else
  printf "# Changelog\n\n%s\n" "$CHANGELOG_BLOCK" > CHANGELOG.md
fi

# ========== 7) Git commit / tag ==========
BRANCH="feat/hardening-ci-1.0-2alpha"
TAG="1.0-2-alpha"

git add core/bridges/python_bridge.py core/bridges/ruby_bridge.py core/bridges/php_bridge.py \
        tests/smoke pytest.ini .github/workflows/ci.yml docs/*.md CHANGELOG.md 2>/dev/null || true

if git rev-parse --verify "$BRANCH" >/dev/null 2>&1; then
  git checkout "$BRANCH"
else
  git checkout -b "$BRANCH"
fi

if ! git diff --cached --quiet; then
  git commit -m "feat(hardening): Python safe-mode; Ruby/PHP rlimits+timeouts+logs; smoke+CI; docs (1.0-2α)"
  ok "Комитът е създаден."
else
  warn "Няма staged промени (може би вече е комитнато)."
fi

if git tag -l | grep -qx "$TAG"; then
  warn "Таг $TAG вече съществува."
else
  git tag -a "$TAG" -m "1.0-2α: Hardening + CI"
  ok "Създаден таг $TAG."
fi

ok "Готово. Клон: $BRANCH, Таг: $TAG"
echo "Ако имаш origin, пусни:"
echo "  git push -u origin $BRANCH && git push origin --tags"
