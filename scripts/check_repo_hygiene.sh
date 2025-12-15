#!/bin/bash
# Скрипт за автоматична проверка на repo хигиена
# - build/perf артефакти да не са в git
# - големи файлове (>10MB) да не се добавят

set -euo pipefail

THRESHOLD_MB=${1:-10}

echo "🔍 Checking repository hygiene..."

# 1) Проверка за build/perf артефакти в git index

echo ""
echo "📦 Checking for committed build/perf artifacts..."

PATTERNS=(
  'build/'
  'build-'
  'build_'
  'target/'
  '_deps/'
  '\\.so$'
  '\\.so\\.'
  '\\.dll$'
  '\\.dylib$'
  '\\.a$'
  '\\.o$'
  '\\.exe$'
  '\\.prof$'
  '\\.perf$'
  'perf.data'
)

PROBLEM_FILES=""

GIT_FILES=$(git ls-files)

for pattern in "${PATTERNS[@]}"; do
  MATCHES=$(printf "%s\n" "$GIT_FILES" | grep -E "$pattern" || true)
  if [ -n "$MATCHES" ]; then
    PROBLEM_FILES+="$MATCHES\n"
  fi
done

if [ -n "$PROBLEM_FILES" ]; then
  echo "❌ Found committed build/perf artifacts in git:"
  printf "%s" "$PROBLEM_FILES" | sort -u
  echo ""
  echo "👉 Rule: build/perf артефакти никога не влизат в Git."
  echo "   Use: scripts/clean_repo_size.sh за автоматично почистване."
  exit 1
else
  echo "✅ No committed build/perf artifacts found in git."
fi

# 2) Проверка за големи файлове в working tree

echo ""
echo "📏 Checking for large files (>${THRESHOLD_MB}MB) in working tree..."

LARGE_FILES=$(find . -type f -size +"${THRESHOLD_MB}"M \
  -not -path './.git/*' \
  -not -path './.venv/*' \
  -not -path './venv/*' \
  -not -path './node_modules/*' 2>/dev/null | sort | head -50 || true)

if [ -n "$LARGE_FILES" ]; then
  echo "❌ Found large files (>${THRESHOLD_MB}MB):"
  echo "$LARGE_FILES"
  echo ""
  echo "👉 Rule: големи build/dataset/perf файлове не се комитват."
  echo "   Move them to release assets, object storage или artifacts repo."
  exit 1
else
  echo "✅ No large files above ${THRESHOLD_MB}MB found."
fi

echo ""
echo "✅ Repository hygiene check passed."
