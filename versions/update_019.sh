tee commit_019_hotfix.sh > /dev/null <<'SH'
#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="${PROJECT_DIR:-$PWD}"
cd "$REPO_DIR"

# Конфигурация (можеш да override-неш с: TAG=... ./commit_019_hotfix.sh)
TAG="${TAG:-v0.1.9-dev1}"
MSG="${MSG:-v0.1.9 hotfix: legacy шими (compile_source/compile_file + class Compiler), VM smoke green}"
BRANCH="$(git rev-parse --abbrev-ref HEAD || echo main)"

echo "[0/6] Репо: $REPO_DIR (branch: $BRANCH)"
git status --short || true

echo "[1/6] Smoke проверка преди commit..."
set +e
echo -n "  zhar -v: "; zhar -v
zhar -E vm -e 'дай 2+3*4'            # 14
zhar -E vm -e 'ако (2<3) тогава дай "ok" край'
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "❌ Smoke провал (rc=$rc). Прекратявам за да не комитнем счупено."
  exit 2
fi
echo "✅ Smoke ОК."

echo "[2/6] Добавям промени..."
# Добавяме всичко умишлено (код + скриптове), за да не изпуснем фиксове
git add -A

echo "[3/6] Commit..."
if git diff --cached --quiet; then
  echo "ℹ️  Няма staged промени (пропускам commit)."
else
  git commit -m "$MSG"
fi

echo "[4/6] Подготовка на таг..."
# Ако тагът съществува, добавяме суфикс -hotfix-<timestamp>
if git show-ref --tags --verify --quiet "refs/tags/$TAG"; then
  TS="$(date +%Y%m%d_%H%M%S)"
  echo "ℹ️  Тагът $TAG вече съществува. Ще използвам ${TAG}-hotfix-${TS}"
  TAG="${TAG}-hotfix-${TS}"
fi
git tag -a "$TAG" -m "$MSG"

echo "[5/6] Push branch и таг..."
git push -u origin HEAD
git push origin "$TAG"

echo "[6/6] Готово."
# Ако remote е git.vi-lab.eu — покажи удобен compare линк
REMOTE="$(git remote get-url origin 2>/dev/null || true)"
if [[ "$REMOTE" =~ git\.vi-lab\.eu[:/]+orion/zhar(\.git)?$ ]]; then
  # Опит за derive на default compare (release клон → main)
  echo "PR/Compare: https://git.vi-lab.eu/orion/zhar/compare/main...${BRANCH}"
fi
SH

chmod +x commit_019_hotfix.sh
./commit_019_hotfix.sh
