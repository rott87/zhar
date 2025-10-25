tee stdlib_setup_10a1.sh > /dev/null <<'SH'
#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/6] Пач към VM: бързи примитиви за низове/колекции…"
python3 - <<'PY'
import io, re, sys, os, textwrap
p="core/vm.py"
src=io.open(p,encoding="utf-8").read()

# Вмъкваме self.builtins.update({...}) веднага след дефиницията на self.builtins = { … }
m=re.search(r"(self\.builtins\s*=\s*\{\s*[\s\S]*?\n\s*\})", src)
if not m:
    print("Не намерих self.builtins = {...} в core/vm.py", file=sys.stderr)
    sys.exit(1)

insert_pos = m.end()
update_block = """

        # ---- stdlib fast-path: низове и списъци ----
        self.builtins.update({
            # Низове
            "Съедини": lambda xs, sep="": str(sep).join([str(x) for x in (xs if isinstance(xs,(list,tuple)) else [xs])]),
            "Раздели": lambda s, sep=None: str(s).split(sep),
            "Замени": lambda s, old, new, count=None: (str(s).replace(str(old), str(new), int(count)) if count is not None else str(s).replace(str(old), str(new))),
            "КъмНиз": lambda x: str(x),
            "Подстрижи": lambda s: str(s).strip(),
            "ЗапочваС": lambda s, pref: str(s).startswith(str(pref)),
            "СвършваС": lambda s, suf: str(s).endswith(str(suf)),

            # Списъци
            "Списък": lambda *xs: list(xs),
            "Елемент": lambda xs, i: xs[int(i)],
            "Задай": lambda xs, i, v: (xs.__setitem__(int(i), v) or v),
            "Добави": lambda xs, v: (xs.append(v) or len(xs)),
            "Премахни": lambda xs, i: xs.pop(int(i)),
            "Слей": lambda a, b: list(a)+list(b),
        })

        # помощна константа за градуси→радиани
        self.builtins.setdefault("_DEG", 3.141592653589793/180.0)
        # формат на време
        self.builtins.setdefault("ФорматирайДата", lambda ms: __import__("time").strftime("%Y-%m-%d %H:%M:%S", __import__("time").localtime(float(ms)/1000.0)))
"""
src = src[:insert_pos] + update_block + src[insert_pos:]
io.open(p,"w",encoding="utf-8").write(src)
print("  core/vm.py: добавени бързи примитиви.")
PY

echo "[2/6] Създавам std/ модули…"
mkdir -p std

# ---- Математика ----
tee std/Математика.zhar > /dev/null <<'Z'
# Модул Математика — тънък слой над нативните функции за скорост.
# Константи
променлива ПИ = pi;
променлива Е  = e;

Функция СинусГрадуси(x)
  върни sin(x * _DEG)
КрайФункция

Функция КосинусГрадуси(x)
  върни cos(x * _DEG)
КрайФункция

Функция Сум(списък)
  променлива s = 0;
  променлива i = 0;
  докато (i < Дължина(списък))
    s = s + Елемент(списък, i);
    i = i + 1;
  край
  върни s
КрайФункция

Функция Средно(списък)
  променлива n = Дължина(списък);
  ако (n == 0) тогава върни 0 край
  върни Сум(списък) / n
КрайФункция

Функция Минимум(списък)
  ако (Дължина(списък) == 0) тогава върни 0 край
  променлива m = Елемент(списък,0);
  променлива i = 1;
  докато (i < Дължина(списък))
    ако (Елемент(списък,i) < m) тогава m = Елемент(списък,i) край
    i = i + 1;
  край
  върни m
КрайФункция

Функция Максимум(списък)
  ако (Дължина(списък) == 0) тогава върни 0 край
  променлива m = Елемент(списък,0);
  променлива i = 1;
  докато (i < Дължина(списък))
    ако (Елемент(списък,i) > m) тогава m = Елемент(списък,i) край
    i = i + 1;
  край
  върни m
КрайФункция

Функция Факториел(n)
  ако (n <= 1) тогава върни 1 край
  върни n * Факториел(n - 1)
КрайФункция
Z

# ---- Низове ----
tee std/Низове.zhar > /dev/null <<'Z'
# Модул Низове — тънки обвивки + удобства.
Функция Трим(s)      върни Подстрижи(s) КрайФункция
Функция СъединиС(списък, разделител) върни Съедини(списък, разделител) КрайФункция
Функция РазделиПо(s, разделител)    върни Раздели(s, разделител) КрайФункция
Функция ЗамениВсички(s, старо, ново) върни Замени(s, старо, ново) КрайФункция
Функция ЗапочваСи(s, pref) върни ЗапочваС(s, pref) КрайФункция
Функция СвършваСи(s, suf) върни СвършваС(s, suf) КрайФункция
Функция КъмНиз_(x)       върни КъмНиз(x) КрайФункция
Z

# ---- Колекции (списъци) ----
tee std/Колекции.zhar > /dev/null <<'Z'
# Модул Колекции — операции върху списъци.
Функция СъздайСписък(a) върни Списък(a) КрайФункция  # хак: едноаргументен конструктор

Функция СписъкОт3(a,b,c)
  върни Списък(a,b,c)
КрайФункция

Функция Копирай(списък)
  # върни нов списък
  върни Слей(списък, Списък())
КрайФункция

Функция КареНаВсеки(списък)
  променлива i = 0;
  докато (i < Дължина(списък))
    Задай(списък, i, Елемент(списък,i) * Елемент(списък,i));
    i = i + 1;
  край
  върни списък
КрайФункция
Z

# ---- Време ----
tee std/Време.zhar > /dev/null <<'Z'
# Модул Време
Функция СегаМС() върни Сега() КрайФункция
Функция Форматирай(милис) върни ФорматирайДата(милис) КрайФункция
Z

echo "[3/6] Примери и бързи тестове…"
mkdir -p examples
tee examples/stdlib_demo.zhar > /dev/null <<'Z'
Импортирай "Математика"
Импортирай "Низове"
Импортирай "Колекции"
Импортирай "Време"

дай "== Математика =="
променлива xs = Диапазон(1, 6);   # [1,2,3,4,5]
дай Сум(xs);                       # 15
дай Средно(xs);                    # 3
дай Минимум(xs);                   # 1
дай Максимум(xs);                  # 5
дай СинусГрадуси(30);              # 0.5 (прибл.)

дай "== Низове =="
променлива s = "  Здравей, ЖАР!  ";
дай Трим(s);
променлива части = РазделиПо("a,b,c", ",");
дай СъединиС(части, "-");

дай "== Колекции =="
променлива a = СписъкОт3(1,2,3);
Добави(a, 4);
дай Елемент(a,2);   # 3
дай КареНаВсеки(a); # [1,4,9,16] (като Python списък при принт)

дай "== Време =="
променлива t = СегаМС();
дай Форматирай(t);
Z

echo "[4/6] Инсталация (editable) и smoke…"
python3 -m pip install -e .
set +e
zhar run examples/stdlib_demo.zhar
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "❌ Smoke fail (rc=$rc)"; exit 2
fi
echo "✅ Smoke OK."

echo "[5/6] Git commit + tag…"
git add -A
git commit -m "stdlib: Математика/Низове/Колекции/Време + VM бързи примитиви; примери" || echo "Няма промени за commit."
TAG="v1.0.0a1-stdlib"
if git show-ref --tags --verify --quiet "refs/tags/$TAG"; then
  TS="$(date +%Y%m%d_%H%M%S)"; TAG="${TAG}-${TS}"
fi
git tag -a "$TAG" -m "$TAG"
git push -u origin HEAD || true
git push origin "$TAG" || true

echo "[6/6] Готово."
SH

chmod +x stdlib_setup_10a1.sh
./stdlib_setup_10a1.sh
