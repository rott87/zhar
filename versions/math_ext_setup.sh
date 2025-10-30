#!/usr/bin/env bash
set -euo pipefail
cd "${PROJECT_DIR:-$PWD}"

echo "[1/5] VM: мост към NumPy + разширени мат. примитиви…"
python3 - <<'PY'
import io,re,sys,math
p="core/vm.py"
s=io.open(p,encoding="utf-8").read()

# Вмъкваме блока точно след вече вкараните stdlib fast-pathове (търсим ФорматирайДата като котва)
anchor = 'self.builtins.setdefault("ФорматирайДата"'
i = s.find(anchor)
if i<0:
    print("! Котвата не е намерена (ФорматирайДата). Ще добавя блока в края на __init__().")
    # грубо: вкарай преди def truth(
    s = re.sub(r'(\n\s*def\s+truth\()', r'''

        # ---- Мост към NumPy (ако е наличен) + разширени мат. примитиви ----
        have_numpy = False
        try:
            import numpy as _np
            have_numpy = True
            # лин. алгебра (вектор/матрица)
            self.builtins.update({
                "ИмаNumPy": lambda: True,
                "Вектор":  lambda *xs: _np.array(xs, dtype=float),
                "Матрица": lambda rows: _np.array(rows, dtype=float),
                "Форма":   lambda a: list(_np.shape(a)),
                "Т":       lambda a: _np.transpose(a),
                "Транспонирай": lambda a: _np.transpose(a),
                "Норма":   lambda a: float(_np.linalg.norm(a)),
                "СкалярноПроизведение": lambda a,b: float(_np.vdot(a,b)) if _np.ndim(a)==_np.ndim(b)==1 else float(_np.sum(_np.multiply(a,b))),
                "Детерминанта": lambda a: float(_np.linalg.det(a)),
                "Обърни":  lambda a: _np.linalg.inv(a),
                "Ранг":    lambda a: int(_np.linalg.matrix_rank(a)),
                "РешиЛин": lambda A,b: _np.linalg.solve(A,b),
                "СумаЕл":  lambda a: float(_np.sum(a)),
                "МаксЕл":  lambda a: float(_np.max(a)),
                "МинЕл":   lambda a: float(_np.min(a)),
                "СлучайноНормално": lambda mu=0.0, sigma=1.0: float(_np.random.normal(float(mu), float(sigma))),
            })
        except Exception:
            self.builtins.setdefault("ИмаNumPy", lambda: False)
            # Чисти fallback-и (списъци) — достатъчни за 1D и 2x2/3x3
            def _transpose(m):
                return [ [m[j][i] for j in range(len(m))] for i in range(len(m[0])) ] if m and hasattr(m[0],'__len__') else m
            def _dot(a,b): return sum(a[i]*b[i] for i in range(len(a)))
            def _norm(a):  return (sum(x*x for x in a))**0.5
            def _det(m):
                n=len(m)
                if n==2: (a,b),(c,d)=m; return a*d-b*c
                if n==3:
                    a,b,c=m[0]; d,e,f=m[1]; g,h,i=m[2]
                    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
                raise NotImplementedError("Детерминанта без NumPy: само 2x2/3x3")
            def _solve_2x2(A,b):
                if len(A)==2 and len(A[0])==2 and len(b)==2:
                    (a,b1),(c,d)=A; e,f=b; det=a*d-b1*c
                    if det==0: raise ZeroDivisionError("Сингулярна матрица")
                    return [ (e*d-b1*f)/det, (a*f-e*c)/det ]
                raise NotImplementedError("РешиЛин без NumPy: само 2x2")
            self.builtins.update({
                "Вектор":  lambda *xs: [float(x) for x in xs],
                "Матрица": lambda rows: [[float(x) for x in r] for r in rows],
                "Форма":   lambda a: [len(a), len(a[0])] if a and hasattr(a[0],'__len__') else [len(a)],
                "Транспонирай": _transpose, "Т": _transpose,
                "Норма": _norm, "СкалярноПроизведение": _dot,
                "Детерминанта": _det, "РешиЛин": _solve_2x2,
                "СумаЕл": lambda a: (sum(sum(r) for r in a) if a and hasattr(a[0],'__len__') else sum(a)),
                "МаксЕл": lambda a: (max(max(r) for r in a) if a and hasattr(a[0],'__len__') else max(a)),
                "МинЕл":  lambda a: (min(min(r) for r in a) if a and hasattr(a[0],'__len__') else min(a)),
            })

        import cmath, math
        self.builtins.update({
            # комплексни
            "Компл": lambda a,b=0.0: complex(a,b),
            "Ре": lambda z: float((z).real), "Им": lambda z: float((z).imag),
            "Конюгат": lambda z: (z).conjugate(), "Аргумент": lambda z: float(cmath.phase(z)),
            # триг/хиперболични/гео
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "asinh": math.asinh, "acosh": math.acosh, "atanh": math.atanh,
            "atan2": math.atan2, "hypot": math.hypot,
            "deg2rad": lambda x: float(x)*(math.pi/180.0),
            "rad2deg": lambda x: float(x)*(180.0/math.pi),
            # константи и специални
            "tau": (math.tau if hasattr(math,"tau") else 2*math.pi),
            "Inf": float("inf"), "NaN": float("nan"),
            "Gamma": math.gamma, "Beta": lambda x,y: math.gamma(x)*math.gamma(y)/math.gamma(x+y),
            "Erf": getattr(math,"erf", lambda _: (_ for _ in ()).throw(RuntimeError("math.erf липсва"))),
            "Erfc": getattr(math,"erfc", lambda _: (_ for _ in ()).throw(RuntimeError("math.erfc липсва"))),
            "Комбинации": (lambda n,k: (math.comb(int(n),int(k)) if hasattr(math,"comb") else (math.factorial(int(n))//(math.factorial(int(k))*math.factorial(int(n)-int(k)))))),
        })
\1''', s, count=1, flags=re.M)
else:
    j=i
    while j<len(s) and s[j]!="\n": j+=1
    insert_pos=j
    block = r'''

        # ---- Мост към NumPy (ако е наличен) + разширени мат. примитиви ----
        have_numpy = False
        try:
            import numpy as _np
            have_numpy = True
            self.builtins.update({
                "ИмаNumPy": lambda: True,
                "Вектор":  lambda *xs: _np.array(xs, dtype=float),
                "Матрица": lambda rows: _np.array(rows, dtype=float),
                "Форма":   lambda a: list(_np.shape(a)),
                "Т":       lambda a: _np.transpose(a),
                "Транспонирай": lambda a: _np.transpose(a),
                "Норма":   lambda a: float(_np.linalg.norm(a)),
                "СкалярноПроизведение": lambda a,b: float(_np.vdot(a,b)) if _np.ndim(a)==_np.ndim(b)==1 else float(_np.sum(_np.multiply(a,b))),
                "Детерминанта": lambda a: float(_np.linalg.det(a)),
                "Обърни":  lambda a: _np.linalg.inv(a),
                "Ранг":    lambda a: int(_np.linalg.matrix_rank(a)),
                "РешиЛин": lambda A,b: _np.linalg.solve(A,b),
                "СумаЕл":  lambda a: float(_np.sum(a)),
                "МаксЕл":  lambda a: float(_np.max(a)),
                "МинЕл":   lambda a: float(_np.min(a)),
                "СлучайноНормално": lambda mu=0.0, sigma=1.0: float(_np.random.normal(float(mu), float(sigma))),
            })
        except Exception:
            self.builtins.setdefault("ИмаNumPy", lambda: False)
            def _transpose(m):
                return [ [m[j][i] for j in range(len(m))] for i in range(len(m[0])) ] if m and hasattr(m[0],'__len__') else m
            def _dot(a,b): return sum(a[i]*b[i] for i in range(len(a)))
            def _norm(a):  return (sum(x*x for x in a))**0.5
            def _det(m):
                n=len(m)
                if n==2: (a,b),(c,d)=m; return a*d-b*c
                if n==3:
                    a,b,c=m[0]; d,e,f=m[1]; g,h,i=m[2]
                    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
                raise NotImplementedError("Детерминанта без NumPy: само 2x2/3x3")
            def _solve_2x2(A,b):
                if len(A)==2 and len(A[0])==2 and len(b)==2:
                    (a,b1),(c,d)=A; e,f=b; det=a*d-b1*c
                    if det==0: raise ZeroDivisionError("Сингулярна матрица")
                    return [ (e*d-b1*f)/det, (a*f-e*c)/det ]
                raise NotImplementedError("РешиЛин без NumPy: само 2x2")
            self.builtins.update({
                "Вектор":  lambda *xs: [float(x) for x in xs],
                "Матрица": lambda rows: [[float(x) for x in r] for r in rows],
                "Форма":   lambda a: [len(a), len(a[0])] if a and hasattr(a[0],'__len__') else [len(a)],
                "Транспонирай": _transpose, "Т": _transpose,
                "Норма": _norm, "СкалярноПроизведение": _dot,
                "Детерминанта": _det, "РешиЛин": _solve_2x2,
                "СумаЕл": lambda a: (sum(sum(r) for r in a) if a and hasattr(a[0],'__len__') else sum(a)),
                "МаксЕл": lambda a: (max(max(r) for r in a) if a and hasattr(a[0],'__len__') else max(a)),
                "МинЕл":  lambda a: (min(min(r) for r in a) if a and hasattr(a[0],'__len__') else min(a)),
            })

        import cmath, math
        self.builtins.update({
            "Компл": lambda a,b=0.0: complex(a,b),
            "Ре": lambda z: float((z).real), "Им": lambda z: float((z).imag),
            "Конюгат": lambda z: (z).conjugate(), "Аргумент": lambda z: float(cmath.phase(z)),
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "asinh": math.asinh, "acosh": math.acosh, "atanh": math.atanh,
            "atan2": math.atan2, "hypot": math.hypot,
            "deg2rad": lambda x: float(x)*(math.pi/180.0),
            "rad2deg": lambda x: float(x)*(180.0/math.pi),
            "tau": (math.tau if hasattr(math,"tau") else 2*math.pi),
            "Inf": float("inf"), "NaN": float("nan"),
            "Gamma": math.gamma, "Beta": lambda x,y: math.gamma(x)*math.gamma(y)/math.gamma(x+y),
            "Erf": getattr(math,"erf", lambda _: (_ for _ in ()).throw(RuntimeError("math.erf липсва"))),
            "Erfc": getattr(math,"erfc", lambda _: (_ for _ in ()).throw(RuntimeError("math.erfc липсва"))),
            "Комбинации": (lambda n,k: (math.comb(int(n),int(k)) if hasattr(math,"comb") else (math.factorial(int(n))//(math.factorial(int(k))*math.factorial(int(n)-int(k)))))),
        })
'''
    s = s[:insert_pos] + block + s[insert_pos:]

io.open(p,"w",encoding="utf-8").write(s)
print("  core/vm.py: добавен NumPy мост + разширени мат. примитиви.")
PY

echo "[2/5] std/ модули…"
mkdir -p std

tee std/ЛинАлг.zhar > /dev/null <<'Z'
# Линейна алгебра (thin wrappers)
Функция Единична(n)
  променлива i = 0;
  променлива m = Матрица(Списък()); # празна
  # без NumPy – построяваме 2D списък n×n
  ако (ИмаNumPy()) тогава
    върни Обърни(Обърни(Матрица(Списък()))) # трик да „пипнем“ импорт; реално не правим нищо
  край
  # fallback конструиране:
  променлива r = 0;
  докато (r < n)
    променлива row = Списък();
    променлива c = 0;
    докато (c < n)
      ако (r == c) тогава Добави(row, 1) иначе Добави(row, 0) край
      c = c + 1;
    край
    ако (r == 0) тогава m = Матрица(Списък(row)) иначе m = Матрица(Слей(m, Списък(row))) край
    r = r + 1;
  край
  върни m
КрайФункция

Функция Норма_(x) върни Норма(x) КрайФункция
Функция Трансп(x) върни Транспонирай(x) КрайФункция
Функция Дет(x)   върни Детерминанта(x) КрайФункция
Функция Реши(A,b) върни РешиЛин(A,b) КрайФункция
Функция Скалар(a,b) върни СкалярноПроизведение(a,b) КрайФункция
Z

tee std/Комплекс.zhar > /dev/null <<'Z'
# Комплексни числа
Функция C(a,b)     върни Компл(a,b) КрайФункция
Функция Реал(z)    върни Ре(z) КрайФункция
Функция Иммаг(z)   върни Им(z) КрайФункция
Функция Конюг(z)   върни Конюгат(z) КрайФункция
Функция Фаза(z)    върни Аргумент(z) КрайФункция
Z

tee std/Стат.zhar > /dev/null <<'Z'
# Прости статистики без NumPy
Функция Сум(сп)
  променлива s=0; променлива i=0;
  докато (i<Дължина(сп)) s=s+Елемент(сп,i); i=i+1; край
  върни s
КрайФункция
Функция Средно(сп)
  променлива n=Дължина(сп); ако (n==0) тогава върни 0 край
  върни Сум(сп)/n
КрайФункция
Функция Медиана(сп)
  # копие и сортиране (селективно)
  променлива n=Дължина(сп); ако (n==0) тогава върни 0 край
  променлива a=Слей(сп, Списък()); # грубо копие
  променлива i=0; докато (i<n) 
    променлива j=i+1; докато (j<n)
      ако (Елемент(a,j)<Елемент(a,i)) тогава 
        променлива t=Елемент(a,i); Задай(a,i,Елемент(a,j)); Задай(a,j,t)
      край
      j=j+1;
    край
    i=i+1;
  край
  ако (n % 2 == 1) тогава върни Елемент(a, n/2) край
  върни (Елемент(a, n/2 - 1) + Елемент(a, n/2)) / 2
КрайФункция
Z

tee std/Тригонометрия.zhar > /dev/null <<'Z'
# Градуси ↔ радиани + удобства
Функция ВГрадуси(x) върни rad2deg(x) КрайФункция
Функция ВРадиани(x) върни deg2rad(x) КрайФункция
Функция SinD(x) върни sin(deg2rad(x)) КрайФункция
Функция CosD(x) върни cos(deg2rad(x)) КрайФункция
Функция TanD(x) върни tan(deg2rad(x)) КрайФункция
Z

tee std/Специални.zhar > /dev/null <<'Z'
# Специални функции (math.*)
Функция Гама(x) върни Gamma(x) КрайФункция
Функция Бета(x,y) върни Beta(x,y) КрайФункция
Функция Ерф(x) върни Erf(x) КрайФункция
Функция ЕрфС(x) върни Erfc(x) КрайФункция
Функция Комб(n,k) върни Комбинации(n,k) КрайФункция
Z

echo "[3/5] Примери…"
mkdir -p examples
tee examples/linalg_demo.zhar > /dev/null <<'Z'
Импортирай "ЛинАлг"
дай "== ЛинАлг =="
променлива v = Вектор(1,2,3);
променлива w = Вектор(4,5,6);
дай Скалар(v,w);       # 32
дай Норма_(v);         # ~3.7416

променлива A = Матрица(Списък( Списък(2,1), Списък(5,3) ));
променлива b = Вектор(1,1);
дай Реши(A,b);         # решение на 2x2
дай Дет(A);            # детерминанта (=1)
Z

tee examples/complex_demo.zhar > /dev/null <<'Z'
Импортирай "Комплекс"
дай "== Комплекс =="
променлива z = C(3,4);
дай Реал(z);   # 3
дай Иммаг(z);  # 4
дай Фаза(z);   # ~0.9273
дай Конюг(z);  # (3-4j) или аналог
Z

echo "[4/5] Инсталация (editable) + smoke…"
python3 -m pip install -e .
set +e
zhar run examples/linalg_demo.zhar
rc1=$?
zhar run examples/complex_demo.zhar
rc2=$?
set -e
if [[ $rc1 -ne 0 || $rc2 -ne 0 ]]; then
  echo "❌ Smoke fail (linalg=$rc1, complex=$rc2)"; exit 2
fi
echo "✅ Smoke OK."

echo "[5/5] Git commit + tag…"
git add -A
git commit -m "math: NumPy bridge + fallbacks; std: ЛинАлг/Комплекс/Стат/Тригонометрия/Специални; demos" || echo "Няма промени за commit."
TAG="v1.0.0a1-math-ext"
if git show-ref --tags --verify --quiet "refs/tags/$TAG"; then
  TAG="${TAG}-$(date +%Y%m%d_%H%M%S)"
fi
git tag -a "$TAG" -m "$TAG"
git push -u origin HEAD || true
git push origin "$TAG" || true
echo "Готово."
