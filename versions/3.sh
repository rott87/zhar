#!/usr/bin/env bash
set -Eeuo pipefail

# ====== конфигурация (може и през ENV) ======
BRANCH_DEFAULT="auto/hardening-ci-$(date +%Y%m%d_%H%M)"
TAG_DEFAULT=""                       # напр. "1.0-2-alpha"; празно => без таг
PR_TITLE_DEFAULT="Hardening + CI (auto)"
PR_BASE_DEFAULT="main"

# Forgejo/Gitea (за директен POST, т.е. автоматичен PR)
: "${GIT_BASE_URL:=${GITEA_BASE_URL:-}}"
: "${GIT_TOKEN:=${GITEA_TOKEN:-}}"
: "${GIT_REPO_OWNER:=${REPO_OWNER:-orion}}"
: "${GIT_REPO_NAME:=${REPO_NAME:-zhar}}"
: "${GIT_PR_BASE:=${PR_BASE:-$PR_BASE_DEFAULT}}"
: "${GIT_PR_TITLE:=${PR_TITLE:-$PR_TITLE_DEFAULT}}"

# Допълнителен webhook (по избор) за статус POST
: "${STATUS_WEBHOOK_URL:=}"  # ако е непразен, ще POST-нем JSON статус

# Тестови таймаути
: "${ZHAR_TEST_TIMEOUT:=25}"
: "${ZHAR_BRIDGE_TIMEOUT_SECS:=20}"

# ====== помощни ======
ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn(){ printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; exit 1; }

find_root() {
  local d="$PWD"
  while [[ "$d" != "/" ]]; do
    [[ -f "$d/cli/zhar.py" ]] && { echo "$d"; return 0; }
    d="$(dirname "$d")"
  done
  return 1
}

ROOT="$(find_root)" || err "Пусни от корена на репото (където е cli/zhar.py)."
cd "$ROOT"

post_status() {
  local status="$1" msg="$2"
  [[ -z "$STATUS_WEBHOOK_URL" ]] && return 0
  curl -sS -X POST -H "Content-Type: application/json" \
    -d "{\"project\":\"zhar\",\"status\":\"$status\",\"message\":$(printf '%s' "$msg" | python3 -c 'import json,sys;print(json.dumps(sys.stdin.read()))')}" \
    "$STATUS_WEBHOOK_URL" >/dev/null || true
}

# ====== опции ======
BRANCH="$BRANCH_DEFAULT"
TAG="$TAG_DEFAULT"
MAKE_PR=1    # 1=създай PR, 0=без
PUSH=1       # 1=push, 0=без

usage(){
  cat <<USAGE
Usage: $0 [-b BRANCH] [-t TAG] [--no-pr] [--no-push]
ENV: GIT_BASE_URL, GIT_TOKEN, GIT_REPO_OWNER, GIT_REPO_NAME, GIT_PR_BASE, GIT_PR_TITLE
     STATUS_WEBHOOK_URL
     ZHAR_TEST_TIMEOUT (default $ZHAR_TEST_TIMEOUT), ZHAR_BRIDGE_TIMEOUT_SECS (default $ZHAR_BRIDGE_TIMEOUT_SECS)
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -b|--branch) BRANCH="$2"; shift 2;;
    -t|--tag) TAG="$2"; shift 2;;
    --no-pr) MAKE_PR=0; shift;;
    --no-push) PUSH=0; shift;;
    -h|--help) usage; exit 0;;
    *) warn "Непознат аргумент: $1"; usage; exit 2;;
  esac
done

# ====== стъпка 1: dev зависимости ======
python3 -m pip install -U pip >/dev/null
python3 -m pip install -U pytest pytest-cov coverage >/dev/null
ok "Инсталирани pytest/coverage."

# ====== стъпка 2: пачове (идемпотентни) ======

# 2.1 – числа: int за цели, float за дробни
python3 - <<'PY'
from pathlib import Path; import re
ast_p = Path("core/syntax/ast.py")
par_p = Path("core/syntax/parser.py")
if ast_p.exists():
    s = ast_p.read_text(encoding="utf-8")
    s2 = re.sub(r"(@dataclass\s+class\s+Number\(Expr\):\s*\n\s*value:\s*)float\b", r"\1object", s, flags=re.S)
    if s2 != s:
        ast_p.write_text(s2, encoding="utf-8")
if par_p.exists():
    s = par_p.read_text(encoding="utf-8")
    s2 = s
    s2 = re.sub(
        r"""elif\s+t\.kind=="NUMBER":\s*\n\s*self\.i\+=1\s*\n\s*node\s*=\s*Number\(t\.line,\s*t\.col,\s*float\(t\.value\)\)""",
        r"""elif t.kind=="NUMBER":\n            self.i+=1\n            _num = t.value\n            if ("." in _num) or ("e" in _num) or ("E" in _num):\n                node = Number(t.line, t.col, float(_num))\n            else:\n                node = Number(t.line, t.col, int(_num))""",
        s2
    )
    s2 = s2.replace(
        "Number(t.line, t.col, float(t.value))",
        "Number(t.line, t.col, (float(t.value) if ('.' in t.value or 'e' in t.value or 'E' in t.value) else int(t.value)))"
    )
    if s2 != s:
        par_p.write_text(s2, encoding="utf-8")
print("[patch] numbers OK")
PY

# 2.2 – smoke тестове: таймаути и без локален import os
python3 - <<'PY'
from pathlib import Path; import re
p = Path("tests/smoke/test_cli_ast.py")
if not p.exists():
    print("[patch] no smoke file, skip")
else:
    s = p.read_text(encoding="utf-8")
    if "def run(cmd, env=None, timeout=None):" not in s:
        s = s.replace("def run(cmd, env=None, timeout=10):", "def run(cmd, env=None, timeout=None):")
    if "ZHAR_TEST_TIMEOUT" not in s:
        s = s.replace(
          "return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)",
          "if timeout is None:\n        import os\n        timeout = int(os.getenv('ZHAR_TEST_TIMEOUT','20'))\n    return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)"
        )
    # Ruby тест – по-голям таймаут + bridge timeout
    s = re.sub(
      r'r\s*=\s*run\(\s*\[\s*"zhar"\s*,\s*"-E"\s*,\s*"ast"\s*,\s*"run"\s*,\s*path\s*\]\s*,\s*env=\{[^}]*"ZHAR_ENGINE"\s*:\s*"ast"[^}]*\}\s*\)',
      'r = run(["zhar","-E","ast","run", path], env={"ZHAR_ENGINE":"ast","ZHAR_BRIDGE_TIMEOUT_SECS":"20"}, timeout=30)',
      s, count=1
    )
    # Увери се, че модулният import os съществува
    if not re.search(r'^\s*import\s+os\b', s, flags=re.M):
        s = re.sub(r'^\s*import\s+subprocess', 'import os, subprocess', s, count=1, flags=re.M)
    # Премахни локален "import os" преди if timeout is None
    s = s.replace("import os\n    timeout = int(os.getenv('ZHAR_TEST_TIMEOUT','20'))", "timeout = int(os.getenv('ZHAR_TEST_TIMEOUT','20'))")
    p.write_text(s, encoding="utf-8")
    print("[patch] smoke OK")
PY

# 2.3 – reinstall editable
python3 -m pip install -e . >/dev/null
ok "Инсталирано в editable."

# ====== стъпка 3: тестове ======
export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1
export ZHAR_TEST_TIMEOUT
export ZHAR_BRIDGE_TIMEOUT_SECS

set +e
pytest -q
RC=$?
set -e

if [[ $RC -ne 0 ]]; then
  post_status "failed" "pytest exit code=$RC"
  err "Тестовете се провалиха (код $RC). Виж горния лог."
fi
ok "Тестовете са зелени."
post_status "passed" "pytest green"

# ====== стъпка 4: git commit/tag/push ======
git add -A
if git diff --cached --quiet; then
  warn "Няма staged промени за commit."
else
  git commit -m "chore(auto): patches (numbers, smoke timeouts) + dev deps"
  ok "Комит създаден."
fi

# Клон
if git rev-parse --verify "$BRANCH" >/dev/null 2>&1; then
  git checkout "$BRANCH"
else
  git checkout -b "$BRANCH"
fi

# Таг (ако е подаден и не съществува)
if [[ -n "$TAG" ]]; then
  if git tag -l | grep -qx "$TAG"; then
    warn "Тагът $TAG вече съществува."
  else
    git tag -a "$TAG" -m "$TAG (auto)"
    ok "Таг $TAG създаден."
  fi
fi

# Push
if [[ $PUSH -eq 1 ]]; then
  if git remote get-url origin >/dev/null 2>&1; then
    git push -u origin "$BRANCH"
    [[ -n "$TAG" ]] && git push origin --tags || true
    ok "Публикуван клонът и таговете."
  else
    warn "Няма origin – пропускам push."
  fi
fi

# ====== стъпка 5: директен POST → PR (Forgejo/Gitea) ======
if [[ $MAKE_PR -eq 1 ]]; then
  if [[ -n "$GIT_BASE_URL" && -n "$GIT_TOKEN" ]]; then
    HEAD="$BRANCH"
    BODY="Автоматичен PR: hardening/CI + зелени тестове.\nТаймаути: ZHAR_TEST_TIMEOUT=$ZHAR_TEST_TIMEOUT, BRIDGE_TIMEOUT=$ZHAR_BRIDGE_TIMEOUT_SECS."
    API_URL="${GIT_BASE_URL%/}/api/v1/repos/${GIT_REPO_OWNER}/${GIT_REPO_NAME}/pulls"
    set +e
    RESP="$(curl -sS -X POST "$API_URL" \
      -H "Content-Type: application/json" \
      -H "Authorization: token ${GIT_TOKEN}" \
      -d "$(python3 - <<PYJ
import json,os,sys
print(json.dumps({
  "title": os.getenv("GIT_PR_TITLE","Auto PR"),
  "head": os.getenv("HEAD"),
  "base": os.getenv("GIT_PR_BASE","main"),
  "body": os.getenv("BODY"),
  "draft": False
}))
PYJ
)"))"
    set -e
    URL="$(python3 - <<'PY'
import json,sys
try:
    j=json.loads(sys.stdin.read())
    print(j.get("html_url") or j.get("url") or "")
except Exception:
    print("")
PY
<<<"$RESP")"
    if [[ -n "$URL" ]]; then
      ok "PR създаден: $URL"
      post_status "pr_created" "$URL"
    else
      warn "Неуспешно създаване на PR (виж отговора по-долу):"
      echo "$RESP"
      post_status "pr_failed" "see response"
    fi
  else
    warn "GIT_BASE_URL/GIT_TOKEN не са зададени – пропускам PR."
  fi
fi

ok "Готово."
