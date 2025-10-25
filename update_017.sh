tee update_017_version_fix.sh > /dev/null <<'SH'
#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/5] Поправка на argparse (prog=)..."
if [[ -f cli/zhar.py ]]; then
  cp -f cli/zhar.py "cli/zhar.py.bak.$(date +%Y%m%d_%H%M%S)"
  # Смени всички срещания на 'proг' (кирилично г) с 'prog'
  sed -i 's/proг/prog/g' cli/zhar.py
else
  echo "Грешка: не намирам cli/zhar.py" >&2
  exit 1
fi

echo "[2/5] Вдигане на версията в pyproject.toml → 0.1.7.dev2 ..."
if [[ -f pyproject.toml ]]; then
  python3 - <<'PY'
import re, io, sys
p="pyproject.toml"
s=io.open(p,encoding="utf-8").read()
s2=re.sub(r'(?m)^(\\s*version\\s*=\\s*)["\\\']([^"\\\']*)["\\\']', r'\\1"0.1.7.dev2"', s, count=1)
if s!=s2:
    io.open(p,"w",encoding="utf-8").write(s2)
    print("pyproject.toml: version -> 0.1.7.dev2")
else:
    print("pyproject.toml: version already 0.1.7.dev2 или липсва поле version")
PY
else
  echo "Грешка: няма pyproject.toml" >&2
  exit 1
fi

echo "[3/5] Инсталация (editable) и проверка на версията..."
python3 -m pip install -e .
echo -n "zhar -v -> "; zhar -v || true

echo "[4/5] Smoke тестове..."
set +e
zhar -e $'Функция Фиб(n)\n  ако (n <= 1) тогава върни n край\n  върни Фиб(n-1) + Фиб(n-2)\nКрайФункция\nдай Фиб(6)'  # очаквано: 8
zhar -e 'дай (1+2)*3 - 4/2'                           # очаквано: 7.0
zhar -e 'ако (2>3) тогава дай "да" иначе дай "не" край' # очаквано: не
set -e

echo "[5/5] Commit, tag и push..."
git add cli/zhar.py pyproject.toml
git commit -m "v0.1.7-dev2: argparse(prog) fix + bump version to 0.1.7.dev2" || echo "Няма промени за commit."
git tag -a v0.1.7-dev2 -m "0.1.7-dev2: version bump + argparse fix"
git push -u origin HEAD || true
git push origin v0.1.7-dev2 || true

echo "Готово. Проверка: 'zhar -v' трябва да показва 0.1.7.dev2."
SH

chmod +x update_017_version_fix.sh
./update_017_version_fix.sh
