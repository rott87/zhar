# finalize_1_0_2_alpha2.sh
#!/usr/bin/env bash
set -Eeuo pipefail

ok(){ printf "\033[1;32m[OK]\033[0m %s\n" "$*"; }
warn(){ printf "\033[1;33m[WARN]\033[0m %s\n" "$*"; }

# 1) Coverage за подпроцеси
cat > .coveragerc <<'RC'
[run]
branch = True
parallel = True
concurrency = multiprocessing,thread
omit =
    */tests/*
    */site-packages/*
[report]
show_missing = True
skip_covered = False
RC

cat > sitecustomize.py <<'PY'
import os
if os.environ.get("COVERAGE_PROCESS_START"):
    import coverage
    coverage.process_startup()
PY
ok "Subprocess coverage е конфигуриран."

# 2) Тестове (AST + Python мост)
export ZHAR_ENGINE=ast
export ZHAR_PY_SAFE=1
export COVERAGE_PROCESS_START="$PWD/.coveragerc"

pytest -q tests/smoke/test_cli_ast.py::test_parser_v1_runs \
           tests/smoke/test_cli_ast.py::test_python_bridge_safe_allows_math \
           tests/smoke/test_cli_ast.py::test_python_bridge_safe_blocks_os

coverage combine || true
coverage report -m || true

# 3) Git: клон, комит, таг
git add cli/zhar.py .coveragerc sitecustomize.py || true
git checkout -b feat/min-ast-cli-pybridge-1.0-2alpha2 2>/dev/null || git checkout feat/min-ast-cli-pybridge-1.0-2alpha2
git commit -m "feat(cli/ast): минимален AST-CLI + Python мост (safe-mode, subprocess coverage) – 1.0-2α2" || warn "Комитът вероятно вече е направен."
git tag -f 1.0-2-alpha2 || true

echo
ok "Готово. Пусни следното за качване:"
echo "  git push -u origin feat/min-ast-cli-pybridge-1.0-2alpha2"
echo "  git push -f origin 1.0-2-alpha2"
