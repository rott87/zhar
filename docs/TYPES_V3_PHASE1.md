# Types v3 – Phase 1: Унификация + Базови Generics

**Версия:** v3.0.0 Phase 1  
**Дата:** 2024-11-12  
**Статус:** ✅ Имплементирано

## Преглед

Phase 1 на Types v3 добавя:
1. **Унификация на типове** - унифициране на типове в изрази
2. **Базови generics** - поддръжка за `Списък<T>` и `Речник<K, V>`
3. **Strict-types по подразбиране за core** - автоматично strict режим за core/std модули

## Унификация на типове

Унификацията позволява на типовата система да унифицира типове в изрази, което подобрява type inference и проверка на съвместимост.

### Пример

```zhar
// Унификация на типове в израз
нека x = 10        // x: цяло
нека y = 3.14      // y: реално
нека z = x + y     // Унификация: реално (цяло + реално → реално)
```

### Имплементация

Унификацията се извършва от `TypeUnifier` класа в `core/type_unification.py`:

```python
from core.type_unification import TypeUnifier

unifier = TypeUnifier()
t1 = "цяло"
t2 = "реално"
unified = unifier.unify(t1, t2)  # → "реално"
```

## Базови Generics

Phase 1 добавя поддръжка за базови generic типове:
- `Списък<T>` - списък с елементи от тип T
- `Речник<K, V>` - речник с ключове от тип K и стойности от тип V

### Синтаксис

```zhar
// Generic типове
нека числа: Списък<цяло> = [1, 2, 3]
нека думи: Списък<низ> = ["здравей", "свят"]
нека речник: Речник<низ, цяло> = {"x": 10, "y": 20}

// Автоматична инференция на generics
нека числа = [1, 2, 3]  // Инференцира: Списък<цяло>
нека думи = ["a", "b"]  // Инференцира: Списък<низ>
```

### Парсване на Generic типове

Generic типове се парсват от `parse_generic_type()`:

```python
from core.type_unification import parse_generic_type

# Парсване на generic тип
t1 = parse_generic_type("списък<цяло>")
# → GenericType(base='списък', params=['цяло'])

t2 = parse_generic_type("речник<низ, число>")
# → GenericType(base='речник', params=['низ', 'число'])
```

### Унификация на Generics

Generics се унифицират автоматично:

```zhar
// Унификация на generic типове
нека списък1: Списък<цяло> = [1, 2, 3]
нека списък2: Списък<цяло> = [4, 5, 6]
нека обединен = списък1 + списък2  // Унификация: Списък<цяло>
```

## Strict-types по подразбиране за Core

Core модули (в `core/` и `std/` директории) автоматично използват strict режим, дори без `--strict-types` флаг.

### Автоматично разпознаване

```python
from core.typecheck_v3 import _is_core_module, typecheck_v3

# Автоматично strict за core модули
errors = typecheck_v3(prog, strict_mode=False, file_path="core/module.zhar")
# → strict_mode автоматично става True

# Обикновени файлове остават в permissive режим
errors = typecheck_v3(prog, strict_mode=False, file_path="my_script.zhar")
# → strict_mode остава False
```

### CLI интеграция

CLI автоматично активира strict режим за core модули:

```bash
# Core модул - автоматично strict
zhar check core/module.zhar

# Обикновен файл - permissive (освен ако не е зададен --strict-types)
zhar check my_script.zhar
zhar check --strict-types my_script.zhar  # Explicit strict
```

## Използване

### Type Annotations с Generics

```zhar
// Функция с generic параметри
функция сума(числа: Списък<цяло>) -> цяло
    нека резултат = 0
    за всяко число в числа
        резултат = резултат + число
    край
    връщай резултат
край

// Използване
нека числа: Списък<цяло> = [1, 2, 3, 4, 5]
нека сбор = сума(числа)  // → цяло
```

### Унификация в изрази

```zhar
// Унификация на типове
нека x: цяло = 10
нека y: реално = 3.14
нека z = x + y  // Унификация: реално (цяло + реално → реално)

// Унификация на generics
нека списък1: Списък<цяло> = [1, 2]
нека списък2: Списък<цяло> = [3, 4]
нека обединен = списък1 + списък2  // Унификация: Списък<цяло>
```

## API

### TypeUnifier

```python
from core.type_unification import TypeUnifier

unifier = TypeUnifier()

# Създаване на type variable
var = unifier.new_var("T")

# Унификация на типове
unified = unifier.unify("цяло", "реално")  # → "реално"

# Прилагане на substitutions
result = unifier.apply_substitutions(var)
```

### parse_generic_type

```python
from core.type_unification import parse_generic_type

# Парсване на generic тип
t = parse_generic_type("списък<цяло>")
# → GenericType(base='списък', params=['цяло'])
```

### format_type

```python
from core.type_unification import format_type, GenericType

# Форматиране на тип
t = GenericType("списък", ["цяло"])
formatted = format_type(t, use_bulgarian=True)
# → "списък<цяло>"
```

## Ограничения (Phase 1)

Phase 1 има следните ограничения:

1. **Само базови generics** - `Списък<T>` и `Речник<K, V>`
2. **Няма bounded generics** - не може `Списък<T where T: Number>`
3. **Няма variance** - не се поддържа covariance/contravariance
4. **Няма union/option типове** - планирано за Phase 2

## Планирани подобрения (Phase 2+)

1. **Union типове** - `може(число | низ)`
2. **Option типове** - `може(T)`
3. **Bounded generics** - `Списък<T where T: Number>`
4. **Variance** - covariance/contravariance за generics
5. **Type aliases** - `тип Числа = Списък<цяло>`

## Тестване

```bash
# Тестване на унификация
python3 -c "from core.type_unification import TypeUnifier; u = TypeUnifier(); print(u.unify('цяло', 'реално'))"

# Тестване на generics
python3 -c "from core.type_unification import parse_generic_type; print(parse_generic_type('списък<цяло>'))"

# Тестване на strict режим за core
python3 -c "from core.typecheck_v3 import _is_core_module; print(_is_core_module('core/test.zhar'))"
```

## Файлове

- `core/type_unification.py` - Унификация и generics
- `core/typecheck_v3.py` - Type checking с унификация
- `core/type_utils.py` - Помощни функции за типове
- `docs/TYPES_V3_PHASE1.md` - Тази документация

---

**Последна актуализация:** 2024-11-12

