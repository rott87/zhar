#!/usr/bin/env bash
set -euo pipefail
REPO="https://git.vi-lab.eu/orion/zhar.wiki.git"
DIR="tmp_wiki"

rm -rf "$DIR"
git clone "$REPO" "$DIR"
cd "$DIR"

# редактирай при нужда:
: "${EDITOR:=nano}"
$EDITOR Home.md Architecture.md Release-Notes.md Quickstart.md

git add .
git commit -m "wiki: update for v0.1.4 (lexer/parser/AST, executor, examples)"
git push
