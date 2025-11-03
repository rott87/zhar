#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../examples/basic"

fail=0
total=0

for f in ex*.zhar; do
  [ -e "$f" ] || continue
  total=$((total+1))
  out="$(ZHAR_ENGINE=ast ZHAR_PY_SAFE=1 ZHAR_PY_ALLOW=math,statistics zhar run "$f" 2>&1 || true)"
  if [ -f "${f%.zhar}.expect" ]; then
    exp="$(cat "${f%.zhar}.expect")"
    if [ "$out" = "$exp" ]; then
      printf '✔ %s\n' "$f"
    else
      printf '✖ %s\n-- EXPECT --\n%s-- GOT --\n%s\n' "$f" "$exp" "$out"
      fail=$((fail+1))
    fi
  else
    printf '• %s (няма очакван изход, само изпълнение)\n' "$f"
  fi
done

echo "----"
echo "Примери: $total   Грешки: $fail"
exit $fail
