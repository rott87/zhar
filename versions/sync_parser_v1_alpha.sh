#!/usr/bin/env bash
set -Eeuo pipefail

# ------------------------------------------------------------
# ZHAR: Git синхронизация за релийз 1.0-1α (Parser V1)
# - Създава клон feat/parser-v1-1.0-1alpha
# - Добавя core/syntax/*, cli/zhar.py, examples/parser_v1_demo.zhar, tests/parser
# - Добавя/обновява CHANGELOG секция "1.0-1α — Parser V1"
# - Комит, таг 1.0-1-alpha, push
#
# Употреба:
#   ./sync_parser_v1_alpha.sh [REMOTE_URL]
# Ако няма origin и подадеш REMOTE_URL, ще бъде добавен като origin.
# ------------------------------------------------------------

green(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
yellow(){ printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }
red(){ printf "\033[1;31m[ERR]\033[0m %s\n" "$*" >&2; }

# 0) Намери корен на Git
find_root() {
  local d="$PWD"
  while [[ "$d" != "/" ]]; do
    [[ -d "$d/.git" ]] && { echo "$d"; return 0; }
    d="$(dirname "$d")"
  done
  return 1
}
ROOT="$(find_root)" || { red "Не съм в Git репо (няма .git). Стартирай от /home/Ghost/Z/zhar или подай валидна директория."; exit 1; }
cd "$ROOT"

BRANCH="feat/parser-v1-1.0-1alpha"
TAG="1.0-1-alpha"
TODAY="$(date +%Y-%m-%d)"

# 1) Remote
if ! git remote get-url origin >/dev/null 2>&1; then
  if [[ "${1-}" != "" ]]; then
    git remote add origin "$1"
    green "Добавих origin: $1"
  else
    yellow "Няма 'origin'. Можеш да подадеш REMOTE_URL като аргумент, иначе push ще се пропусне."
  fi
else
  green "Remote origin: $(git remote get-url origin)"
fi

# 2) Клон
if git rev-parse --verify "$BRANCH" >/dev/null 2>&1; then
  git checkout "$BRANCH"
  green "Превключих на съществуващ клон $BRANCH"
else
  git checkout -b "$BRANCH"
  green "Създадох клон $BRANCH"
fi

# 3) Гарантирай, че пътищата съществуват (някои може вече да ги имаш)
mkdir -p core/syntax examples tests/parser

# 4) Обнови CHANGELOG.md (ако липсва секция, добави)
CHANGELOG_BLOCK="## 1.0-1α — Parser V1 (${TODAY})
- Нов Unicode лексер с поддръжка на \`()[]{},:\` и escape-ни низове.
- Pratt парсер: изрази, списъци, речници, повиквания, присвояване.
- Временен AST изпълнител (dev режим).
- CLI override: при \`-E ast\` или \`ZHAR_ENGINE=ast\` се ползва Parser V1.
- Safety wrappers за \`_cmd_run()\` и \`run_source()\` за принудително минаване през Parser V1.
- Демота и тестове (към момента 10/40 acceptance)."

if [[ -f CHANGELOG.md ]]; then
  if grep -q "^## 1\.0-1α — Parser V1" CHANGELOG.md; then
    yellow "CHANGELOG вече има секция 1.0-1α — пропускам добавяне."
  else
    printf "\n%s\n" "$CHANGELOG_BLOCK" >> CHANGELOG.md
    green "Добавих секция в CHANGELOG.md"
  fi
else
  printf "# Changelog\n\n%s\n" "$CHANGELOG_BLOCK" > CHANGELOG.md
  green "Създадох CHANGELOG.md"
fi

# 5) Добави файловете (точно целевите)
git add \
  core/syntax/lexer.py \
  core/syntax/parser.py \
  core/syntax/ast.py \
  cli/zhar.py \
  examples/parser_v1_demo.zhar \
  tests/parser \
  CHANGELOG.md 2>/dev/null || true

# 6) Комит (само ако има нещо за комитване)
if ! git diff --cached --quiet; then
  git commit -m "feat(parser): V1 лексер/Pratt парсер + AST изпълнител; -E ast/ZHAR_ENGINE=ast enforce (1.0-1α)" \
             -m "Wrappers на _cmd_run и run_source; вложени списъци/речници; демо + acceptance тестове."
  green "Създадох комит за Parser V1 (1.0-1α)."
else
  yellow "Няма staged промени за комит (вероятно вече е комитнато)."
fi

# 7) Таг (ако не съществува)
if git tag -l | grep -qx "$TAG"; then
  yellow "Тагът $TAG вече съществува."
else
  git tag -a "$TAG" -m "Parser V1 (non-fallback) + AST executor; CLI/ENV enforce (-E ast, ZHAR_ENGINE=ast)"
  green "Създадох таг $TAG."
fi

# 8) Push (ако има origin)
if git remote get-url origin >/dev/null 2>&1; then
  git push -u origin "$BRANCH"
  git push origin --tags
  green "Публикувах клон $BRANCH и таг $TAG към origin."
else
  yellow "Пропускам push (няма origin). Изпълни: git remote add origin <URL> && git push -u origin $BRANCH && git push origin --tags"
fi

# 9) Резюме
echo
green "Готово. Релийз 1.0-1α е синхронизиран."
git --no-pager log --oneline -n 3
