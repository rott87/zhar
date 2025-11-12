# ЖАР v3 - Типова система - Финализирана спецификация

**Версия:** v3.0.0-final  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - Референция за имплементация

## Преглед

Този документ финализира типовата система v3 на ЖАР с:
- Унификация на типове
- Type inference
- Generics (базови)
- Union/Option типове (спецификация)
- API и диагностики
- Strict/Soft режим

## 1. Унификация - Финализирана

**Статус:** ✅ Имплементирано  
**Файл:** `core/type_unification.py`

### API

```python
from core.type_unification import TypeUnifier, TypeVar, GenericType

# Създаване на унификатор
unifier = TypeUnifier()

# Създаване на type variable
var = unifier.new_var("T")

# Унификация на типове
unified = unifier.unify("цяло", "реално")  # → "реално"
unified = unifier.unify("списък<цяло>", "списък<реално>")  # → "списък<реално>"

# Прилагане на substitutions
result = unifier.apply_substitutions(var)
```

### Правила за унификация

1. **Еднакви типове** - Връщат се без промяна
2. **Type variables** - Заместват се с другия тип
3. **Generic типове** - Унифицират се параметрите
4. **Числени типове** - `цяло` и `реално` се унифицират към `реално`
5. **Несъвместими типове** - Връщат `None`

### Примери

```zhar
// Унификация на числени типове
нека x: цяло = 10
нека y: реално = 3.14
нека z = x + y  // Унификация: реално (цяло + реално → реално)

// Унификация на generic типове
нека списък1: Списък<цяло> = [1, 2, 3]
нека списък2: Списък<цяло> = [4, 5, 6]
нека обединен = списък1 + списък2  // Унификация: Списък<цяло>
```

## 2. Type Inference - Финализирана

**Статус:** ✅ Имплементирано  
**Файл:** `core/typecheck_v3.py`

### API

```python
from core.typecheck_v3 import _infer_type, typecheck_v3

# Инференция на тип от израз
inferred_type = _infer_type(expr, strict_mode=False, use_bulgarian=True, unifier=unifier)

# Типова проверка на програма
errors = typecheck_v3(prog, strict_mode=False, file_path="file.zhar", use_bulgarian=True)
```

### Правила за инференция

1. **Literals** - `10` → `реално`, `"hello"` → `низ`
2. **List literals** - `[1, 2, 3]` → `Списък<цяло>`
3. **Binary operations** - Унифицира типовете на операндите
4. **Type annotations** - Използва анотацията ако е налична
5. **Empty lists** - `[]` → `Списък<неизвестен>` (в strict режим)

### Примери

```zhar
// Автоматична инференция
нека x = 10        // x: реално
нека y = "hello"   // y: низ
нека z = [1, 2, 3] // z: Списък<реално>

// Инференция с унификация
нека a = 10        // a: реално
нека b = 3.14      // b: реално
нека c = a + b     // c: реално (унификация)
```

## 3. Generics - Финализирана

**Статус:** ✅ Имплементирано (базови)  
**Файл:** `core/type_unification.py`

### API

```python
from core.type_unification import GenericType, parse_generic_type, format_type

# Създаване на generic тип
list_type = GenericType("списък", ["цяло"])
dict_type = GenericType("речник", ["низ", "цяло"])

# Парсване на generic тип
parsed = parse_generic_type("списък<цяло>")  # → GenericType(base='списък', params=['цяло'])

# Форматиране на тип
formatted = format_type(list_type, use_bulgarian=True)  # → "списък<цяло>"
```

### Поддържани generic типове

- ✅ `Списък<T>` - Списък с елементи от тип T
- ✅ `Речник<K, V>` - Речник с ключове от тип K и стойности от тип V

### Синтаксис

```zhar
// Generic типове
нека числа: Списък<цяло> = [1, 2, 3]
нека думи: Списък<низ> = ["здравей", "свят"]
нека речник: Речник<низ, цяло> = {"x": 10, "y": 20}

// Автоматична инференция на generics
нека числа = [1, 2, 3]  // Инференцира: Списък<реално>
нека думи = ["a", "b"]  // Инференцира: Списък<низ>
```

## 4. Union/Option типове - Спецификация

**Статус:** 📋 Специфицирано (не имплементирано)  
**Планирано за:** Phase 2

### Union типове

**Синтаксис:**
```zhar
нека x: може(число | низ) = 10
нека y: може(число | низ) = "hello"
```

**API (планирано):**
```python
from core.type_unification import UnionType

# Създаване на union тип
union_type = UnionType(["цяло", "низ"])

# Унификация на union типове
unified = unifier.unify(union_type, "цяло")  # → "цяло"
```

### Option типове

**Синтаксис:**
```zhar
нека опция: може(низ) = "hello"
нека празна: може(низ) = нищо
```

**API (планирано):**
```python
from core.type_unification import OptionType

# Създаване на option тип
option_type = OptionType("низ")

# Унификация на option типове
unified = unifier.unify(option_type, "низ")  # → OptionType("низ")
unified = unifier.unify(option_type, "нищо")  # → OptionType("низ")
```

## 5. API - Финализиран

### Type Checking API

```python
from core.typecheck_v3 import typecheck_v3, TypecheckError, format_typecheck_errors

# Типова проверка
errors = typecheck_v3(
    prog,                    # AST програма
    strict_mode=False,       # Строг режим (None = auto за core модули)
    file_path="file.zhar",   # Път до файла
    use_bulgarian=True       # Български имена
)

# Форматиране на грешки
formatted = format_typecheck_errors(errors)
print(formatted)
```

### Type Inference API

```python
from core.typecheck_v3 import _infer_type
from core.type_unification import TypeUnifier

unifier = TypeUnifier()
inferred = _infer_type(
    expr,                    # AST израз
    strict_mode=False,       # Строг режим
    use_bulgarian=True,      # Български имена
    unifier=unifier          # Унификатор
)
```

### Type Unification API

```python
from core.type_unification import (
    TypeUnifier,
    TypeVar,
    GenericType,
    parse_generic_type,
    format_type
)

# Създаване на унификатор
unifier = TypeUnifier()

# Унификация
unified = unifier.unify("цяло", "реално")

# Парсване и форматиране
parsed = parse_generic_type("списък<цяло>")
formatted = format_type(parsed, use_bulgarian=True)
```

## 6. Диагностики - Финализирани

### TypecheckError

**Структура:**
```python
@dataclass
class TypecheckError:
    message: str              # Съобщение за грешката
    file_path: str | None     # Път до файла
    line: int | None          # Ред (1-based)
    column: int | None        # Колона (1-based)
    error_type: str           # Тип на грешката
    suggestion: str | None    # Препоръка за поправка
```

### Типове грешки

- `TYPE_ERROR` - Обща типова грешка
- `TYPE_MISMATCH` - Несъвместими типове
- `TYPE_WARNING` - Предупреждение (в soft режим)
- `UNDEFINED_FUNCTION` - Неразпозната функция

### Форматиране

```python
error = TypecheckError(
    message="Несъвместими типове за оператор '+': реално vs низ",
    file_path="test.zhar",
    line=5,
    column=10,
    error_type="TYPE_MISMATCH",
    suggestion="Преобразувайте числото към текст: КъмНиз(x)"
)

formatted = error.format()
# test.zhar:5:10: TYPE_MISMATCH: Несъвместими типове за оператор '+': реално vs низ
#   💡 Препоръка: Преобразувайте числото към текст: КъмНиз(x)
```

### Примери за грешки

#### Type Mismatch

```zhar
нека x = 10
нека y = "hello"
нека z = x + y  // Грешка: Несъвместими типове
```

**Грешка:**
```
test.zhar:3:10: TYPE_MISMATCH: Несъвместими типове за оператор '+': реално vs низ
  💡 Препоръка: Преобразувайте числото към текст: КъмНиз(x)
```

#### Type Annotation Mismatch

```zhar
нека x: цяло = 3.14  // Грешка: Очаквах цяло, получих реално
```

**Грешка (strict режим):**
```
test.zhar:1:10: TYPE_MISMATCH: Типова несъвместимост: очаквах цяло, получих реално
  💡 Препоръка: Преобразувайте към цяло: цяло(3.14)
```

## 7. Strict/Soft режим - Финализиран

**Статус:** ✅ Имплементирано  
**Файл:** `core/typecheck_v3.py`

### API

```python
# Soft режим (по подразбиране)
errors = typecheck_v3(prog, strict_mode=False)

# Strict режим
errors = typecheck_v3(prog, strict_mode=True)

# Автоматичен режим (None = auto за core модули)
errors = typecheck_v3(prog, strict_mode=None, file_path="core/module.zhar")
```

### Правила

#### Soft режим (Permissive)

- ✅ **Numeric coercion** - `цяло` и `реално` са съвместими
- ✅ **Warnings вместо errors** - Несъвместими типове генерират warnings
- ✅ **По-гъвкава инференция** - Позволява по-широки типове

#### Strict режим

- ❌ **Няма numeric coercion** - `цяло` и `реално` са несъвместими
- ❌ **Errors вместо warnings** - Несъвместими типове генерират errors
- ❌ **По-строга инференция** - Изисква точни типове

### Автоматично разпознаване

Core модули (в `core/` и `std/` директории) автоматично използват strict режим:

```python
# Автоматично strict за core модули
errors = typecheck_v3(prog, strict_mode=False, file_path="core/module.zhar")
# → strict_mode автоматично става True

# Обикновени файлове остават в soft режим
errors = typecheck_v3(prog, strict_mode=False, file_path="my_script.zhar")
# → strict_mode остава False
```

### CLI интеграция

```bash
# Soft режим (по подразбиране)
zhar check file.zhar

# Strict режим
zhar check --strict-types file.zhar

# Core модули - автоматично strict
zhar check core/module.zhar  # → автоматично strict
```

## 8. Типове - Финализирани

### Базови типове

| Български | Вътрешен | Описание |
|-----------|----------|----------|
| `цяло` | `int` | Цели числа |
| `реално` | `float` | Реални числа |
| `низ` | `str` | Низове |
| `булев` | `bool` | Булеви стойности |
| `нищо` | `None` | Null стойност |

### Generic типове

| Български | Вътрешен | Описание |
|-----------|----------|----------|
| `Списък<T>` | `list[T]` | Списък с елементи от тип T |
| `Речник<K, V>` | `dict[K, V]` | Речник с ключове K и стойности V |

### Union/Option типове (планирано)

| Български | Описание |
|-----------|----------|
| `може(T \| U)` | Union тип (T или U) |
| `може(T)` | Option тип (T или None) |

## 9. Имплементационен статус

### Python (Reference)

- ✅ **Унификация:** Пълно покритие
- ✅ **Inference:** Пълно покритие
- ✅ **Generics:** Базови (`Списък<T>`, `Речник<K, V>`)
- ✅ **Strict/Soft режим:** Пълно покритие
- ✅ **Диагностики:** Пълно покритие
- ❌ **Union/Option:** Не имплементирано

### C++ Core

- ⚠️ **Унификация:** Частично
- ⚠️ **Inference:** Частично
- ❌ **Generics:** Не имплементирано
- ❌ **Strict/Soft режим:** Не имплементирано
- ⚠️ **Диагностики:** Частично

### Rust Core

- ⚠️ **Унификация:** Частично (планирано)
- ⚠️ **Inference:** Частично (планирано)
- ⚠️ **Generics:** Частично (планирано)
- ❌ **Strict/Soft режим:** Не имплементирано
- ⚠️ **Диагностики:** Частично

## 10. Версия

- **Type System Version:** v3.0.0-final
- **ЖАР Version:** v3.0.0
- **Git Tag:** `grammar-types-v3-freeze`

## 11. Референции

- **Type System v3:** `docs/TYPE_SYSTEM_V3.md`
- **Types v3 Phase 1:** `docs/TYPES_V3_PHASE1.md`
- **Grammar & Types Freeze:** `docs/GRAMMAR_TYPES_V3_FREEZE.md`
- **Type Unification:** `core/type_unification.py`
- **Type Checking:** `core/typecheck_v3.py`
- **Type Utils:** `core/type_utils.py`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-final

