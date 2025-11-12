# ЖАР v3 - Type System API Reference

**Версия:** v3.0.0-final  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - API референция

## Преглед

Този документ предоставя пълна API референция за типовата система v3.

## 1. Type Checking API

### `typecheck_v3`

```python
def typecheck_v3(
    prog: Program,
    strict_mode: bool = False,
    file_path: str | None = None,
    use_bulgarian: bool = True
) -> list[TypecheckError]:
    """Типова проверка v3 с подобрени съобщения и позиционни данни.
    
    Args:
        prog: AST програма за проверка
        strict_mode: Строг режим за проверка (None = auto за core модули)
        file_path: Път до файла (за грешки)
        use_bulgarian: Използвай български имена на типове и съобщения
    
    Returns:
        Списък от TypecheckError обекти
    """
```

**Примери:**

```python
from core.typecheck_v3 import typecheck_v3
from core.parser import Parser
from core.lexer import lex

# Tokenize и parse
tokens = lex("нека x = 10 + 20")
parser = Parser(tokens)
prog = parser.parse()

# Type check
errors = typecheck_v3(prog, strict_mode=False, file_path="test.zhar")

# Проверка за грешки
if errors:
    for error in errors:
        print(error.format())
```

### `_infer_type`

```python
def _infer_type(
    e: Expr,
    strict_mode: bool = False,
    use_bulgarian: bool = True,
    unifier: TypeUnifier | None = None
) -> str | GenericType | None:
    """Инференс на типове с подобрена логика.
    
    Args:
        e: Израз за инференс на тип
        strict_mode: Строг режим за проверка
        use_bulgarian: Използвай български имена на типове
        unifier: Унификатор за типове
    
    Returns:
        Име на типа (български или вътрешен) или None
    """
```

**Примери:**

```python
from core.typecheck_v3 import _infer_type
from core.type_unification import TypeUnifier

unifier = TypeUnifier()

# Инференция на литерал
inferred = _infer_type(Number(10), strict_mode=False, use_bulgarian=True, unifier=unifier)
# → "реално"

# Инференция на низ
inferred = _infer_type(String("hello"), strict_mode=False, use_bulgarian=True, unifier=unifier)
# → "низ"
```

## 2. Type Unification API

### `TypeUnifier`

```python
class TypeUnifier:
    """Унификатор на типове - унифицира типове в изрази."""
    
    def __init__(self):
        """Инициализира унификатор."""
        self.substitutions: dict[TypeVar, Type] = {}
        self.var_counter = 0
    
    def new_var(self, name: str | None = None) -> TypeVar:
        """Създава нова type variable."""
    
    def unify(self, t1: Type, t2: Type) -> Type | None:
        """Унифицира два типа.
        
        Returns:
            Унифициран тип или None ако не могат да се унифицират
        """
    
    def apply_substitutions(self, t: Type) -> Type:
        """Прилага всички substitutions към тип."""
```

**Примери:**

```python
from core.type_unification import TypeUnifier

unifier = TypeUnifier()

# Унификация на числени типове
unified = unifier.unify("цяло", "реално")
# → "реално"

# Унификация на generic типове
from core.type_unification import GenericType
list1 = GenericType("списък", ["цяло"])
list2 = GenericType("списък", ["реално"])
unified = unifier.unify(list1, list2)
# → GenericType(base='списък', params=['реално'])

# Type variables
var = unifier.new_var("T")
unified = unifier.unify(var, "цяло")
# → "цяло"
```

### `parse_generic_type`

```python
def parse_generic_type(type_str: str) -> Type:
    """Парсва generic тип от низ.
    
    Args:
        type_str: Тип като низ (например "списък<цяло>", "речник<низ, число>")
    
    Returns:
        Parsed тип (GenericType или str)
    """
```

**Примери:**

```python
from core.type_unification import parse_generic_type

# Парсване на generic тип
parsed = parse_generic_type("списък<цяло>")
# → GenericType(base='списък', params=['цяло'])

parsed = parse_generic_type("речник<низ, число>")
# → GenericType(base='речник', params=['низ', 'число'])

# Базов тип
parsed = parse_generic_type("цяло")
# → "цяло"
```

### `format_type`

```python
def format_type(t: Type, use_bulgarian: bool = True) -> str:
    """Форматира тип за показване.
    
    Args:
        t: Тип за форматиране
        use_bulgarian: Използвай български имена
    
    Returns:
        Форматиран тип като низ
    """
```

**Примери:**

```python
from core.type_unification import format_type, GenericType

# Форматиране на generic тип
list_type = GenericType("списък", ["цяло"])
formatted = format_type(list_type, use_bulgarian=True)
# → "списък<цяло>"

# Форматиране на базов тип
formatted = format_type("цяло", use_bulgarian=True)
# → "цяло"
```

## 3. Type Utils API

### `bulgarian_to_internal`

```python
def bulgarian_to_internal(bg_type: str) -> str:
    """Конвертира български тип към вътрешен тип.
    
    Args:
        bg_type: Български тип (например "цяло", "низ", "списък<цяло>")
    
    Returns:
        Вътрешен тип (например "int", "str", "list[int]")
    """
```

**Примери:**

```python
from core.type_utils import bulgarian_to_internal

# Базов тип
internal = bulgarian_to_internal("цяло")
# → "int"

# Generic тип
internal = bulgarian_to_internal("списък<цяло>")
# → "list[int]"
```

### `internal_to_bulgarian`

```python
def internal_to_bulgarian(internal_type: str) -> str:
    """Конвертира вътрешен тип към български тип.
    
    Args:
        internal_type: Вътрешен тип (например "int", "str", "list[int]")
    
    Returns:
        Български тип (например "цяло", "низ", "списък<цяло>")
    """
```

**Примери:**

```python
from core.type_utils import internal_to_bulgarian

# Базов тип
bg = internal_to_bulgarian("int")
# → "цяло"

# Generic тип
bg = internal_to_bulgarian("list[int]")
# → "списък<цяло>"
```

### `normalize_type_name`

```python
def normalize_type_name(type_name: str) -> str:
    """Нормализира име на тип (български или вътрешен) към български.
    
    Args:
        type_name: Име на тип (може да е български или вътрешен)
    
    Returns:
        Нормализиран български тип
    """
```

**Примери:**

```python
from core.type_utils import normalize_type_name

# Нормализиране на български тип
normalized = normalize_type_name("цяло")
# → "цяло"

# Нормализиране на вътрешен тип
normalized = normalize_type_name("int")
# → "цяло"
```

## 4. Error Handling API

### `TypecheckError`

```python
@dataclass
class TypecheckError:
    """Структурирана грешка от типовата проверка."""
    message: str
    file_path: str | None = None
    line: int | None = None
    column: int | None = None
    error_type: str = "TYPE_ERROR"
    suggestion: str | None = None
    
    def format(self) -> str:
        """Форматира грешката за изход."""
```

**Примери:**

```python
from core.typecheck_v3 import TypecheckError

# Създаване на грешка
error = TypecheckError(
    message="Несъвместими типове за оператор '+': реално vs низ",
    file_path="test.zhar",
    line=5,
    column=10,
    error_type="TYPE_MISMATCH",
    suggestion="Преобразувайте числото към текст: КъмНиз(x)"
)

# Форматиране
formatted = error.format()
# test.zhar:5:10: TYPE_MISMATCH: Несъвместими типове за оператор '+': реално vs низ
#   💡 Препоръка: Преобразувайте числото към текст: КъмНиз(x)
```

### `format_typecheck_errors`

```python
def format_typecheck_errors(errors: list[TypecheckError]) -> str:
    """Форматира списък от грешки за показване на потребителя.
    
    Args:
        errors: Списък от TypecheckError обекти
    
    Returns:
        Форматиран низ с грешки и предупреждения
    """
```

**Примери:**

```python
from core.typecheck_v3 import format_typecheck_errors

errors = typecheck_v3(prog, strict_mode=False)
formatted = format_typecheck_errors(errors)
print(formatted)

# Изход:
# 🚨 Типови грешки:
#   test.zhar:5:10: TYPE_MISMATCH: Несъвместими типове...
# 
# ⚠️  Предупреждения:
#   test.zhar:10:5: TYPE_WARNING: Несъвместими типове...
```

## 5. Strict/Soft режим API

### Режими

```python
# Soft режим (по подразбиране)
errors = typecheck_v3(prog, strict_mode=False)

# Strict режим
errors = typecheck_v3(prog, strict_mode=True)

# Автоматичен режим (None = auto за core модули)
errors = typecheck_v3(prog, strict_mode=None, file_path="core/module.zhar")
```

### Проверка за core модули

```python
from core.typecheck_v3 import _is_core_module

# Проверка за core модул
is_core = _is_core_module("core/module.zhar")
# → True

is_core = _is_core_module("my_script.zhar")
# → False
```

## 6. Типове данни

### `TypeVar`

```python
@dataclass
class TypeVar:
    """Type variable за унификация."""
    id: int
    name: str | None = None
```

### `GenericType`

```python
@dataclass
class GenericType:
    """Generic тип (Списък<T>, Речник<K, V>)."""
    base: str  # "списък", "речник", и т.н.
    params: list[Type]  # Generic параметри
```

### `Type`

```python
Type = str | TypeVar | GenericType
```

## 7. Версия

- **API Version:** v3.0.0-final
- **ЖАР Version:** v3.0.0
- **Git Tag:** `grammar-types-v3-freeze`

## 8. Референции

- **Type System v3 Final:** `docs/TYPE_SYSTEM_V3_FINAL.md`
- **Type System v3 API:** `docs/TYPE_SYSTEM_V3_API.md` (този документ)
- **Types v3 Phase 1:** `docs/TYPES_V3_PHASE1.md`
- **Type Unification:** `core/type_unification.py`
- **Type Checking:** `core/typecheck_v3.py`
- **Type Utils:** `core/type_utils.py`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-final

