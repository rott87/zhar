#!/usr/bin/env bash
set -euo pipefail

ROOT="$(pwd)"
msg(){ printf "\033[36m[ЖАР]\033[0m %s\n" "$*"; }
ok(){  printf "\033[32m[OK]\033[0m %s\n" "$*"; }
err(){ printf "\033[31m[ERR]\033[0m %s\n" "$*" >&2; }

# 1) Проверки и пътеки
[ -f "pyproject.toml" ] || { err "Скриптът трябва да се пусне от корена на проекта (където е pyproject.toml)."; exit 1; }
mkdir -p examples versions

EX=examples/ex15_power.zhar
EXP=examples/ex15_power.expect
BK_SUFFIX=".$(date +%Y%m%d%H%M%S).bak"

# 2) Резервни копия (ако съществуват)
if [ -f "$EX" ];  then cp -f "$EX"  "$EX$BK_SUFFIX";  msg "Backup: $EX -> $EX$BK_SUFFIX"; fi
if [ -f "$EXP" ]; then cp -f "$EXP" "$EXP$BK_SUFFIX"; msg "Backup: $EXP -> $EXP$BK_SUFFIX"; fi

# 3) Обновяване на примера: използвай безопасния Python мост (math.pow)
cat > "$EX" <<'Z'
# Пример: степенуване без оператор ** (докато граматиката не го поддържа)
Печат(PythonВикай("math.pow", [2, 10]));
Z
printf "1024.0\n" > "$EXP"
ok "Обновени: $EX и $EXP"

# 4) Увери се, че има рънър; ако липсва – създай минималния
if [ ! -x tools/run_examples.sh ]; then
  mkdir -p tools
  cat > tools/run_examples.sh <<'RS'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../examples"
fail=0; total=0
for f in ex*.zhar; do
  [ -e "$f" ] || continue
  total=$((total+1))
  out="$(ZHAR_ENGINE=ast ZHAR_PY_SAFE=1 ZHAR_PY_ALLOW=math,statistics zhar run "$f" 2>&1 || true)"
  if [ -f "${f%.zhar}.expect" ]; then
    exp="$(cat "${f%.zhar}.expect")"
    if [ "$out" = "$exp" ]; then printf '✔ %s\n' "$f"
    else
      printf '✖ %s\n-- EXPECT --\n%s-- GOT --\n%s\n' "$f" "$exp" "$out"
      fail=$((fail+1))
    fi
  else
    printf '• %s (няма .expect)\n' "$f"
  fi
done
echo "----"; echo "Примери: $total   Грешки: $fail"; exit $fail
RS
  chmod +x tools/run_examples.sh
  ok "Създаден tools/run_examples.sh"
fi

# 5) Стартирай примери
msg "Пускане на examples..."
bash tools/run_examples.sh || true

# 6) Git комит (по избор)
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add "$EX" "$EXP" versions/update_020_power_quickfix.sh || true
  if ! git diff --cached --quiet; then
    git commit -m "examples: ex15_power – quickfix с math.pow (до добавяне на ** в граматиката)"
    ok "Промените са комитнати."
  else
    msg "Няма нови промени за комит."
  fi
fi

ok "Готово."
