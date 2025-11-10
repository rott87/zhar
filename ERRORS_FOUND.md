# Намерени грешки в кода

## Критични грешки

### 1. `core/vm.py:1265` - NameError: Използване на `e` вместо `_`
**Проблем:** В except блока се използва `e`, но exception-ът е именуван като `_`
```python
except (KeyError, IndexError) as _:
    raise RuntimeError(f"Грешка в итератора: {e}") from e  # ❌ 'e' не е дефиниран
```
**Поправка:** Променено на `except (KeyError, IndexError) as e:`

### 2. `core/parser.py` - Потенциални None access
**Проблем:** Много места където `_peek()` може да върне `None`, но се достъпва `.value` без проверка
- Ред 98: `function_def()` - `_peek().value` без проверка
- Ред 115, 118, 121, 123: `assignment_or_call()` - `_peek().value` без проверка
- Ред 151, 159, 167, 175, 182: Различни методи - `_peek().value` без проверка
- Ред 196, 198, 202, 208, 210: `primary()` - `_peek().value` без проверка

**Поправка:** Използване на `_peek_safe()` метод който вече съществува

### 3. `core/optimizer.py` - Потенциални None access
**Проблем:** `instr.arg` може да е `None`, но се използва като индекс без проверка
- Ред 65-66: `_constant_folding()` - `code.consts[instr.arg]` без проверка
- Ред 128, 141: `_peephole_optimizations()` - `code.consts[instr.arg]` без проверка

**Поправка:** Добавени проверки `instr.arg is not None` преди достъп

## MyPy грешки

### Type errors в `core/parser.py`
- Ред 58: `assignment_or_call()` връща `Assignment | Call`, но трябва да връща `Statement`
- Множество места: `Item "None" of "Tok | None" has no attribute "value"`

### Type errors в `core/optimizer.py`
- Ред 65, 66, 128, 141: `Invalid index type "Any | None" for "list[Any]"`

### Type errors в `core/runtime/`
- `core/runtime/interp.py:162`: Unreachable statement
- `core/runtime/interp.py:166`: Item "None" has no attribute "values"
- `core/runtime/executor.py:47`: Incompatible types in assignment

## Linter warnings

### Unused imports
- `zhar_lib/examples.py`: `os`, `json`
- `zhar_lib/errors.py`: `Path`, някои exception типове
- `zhar_lib/analysis.py`: `ast`, `List`, `Tuple`, `field`, `json`
- `zhar_lib/automation.py`: `os`, `subprocess`, `Callable`
- `zhar_lib/integration.py`: `sys`, `vm`, `parser`
- `zhar_lib/metrics.py`: `time`, `Callable`, `timedelta`
- `zhar_lib/dod_checker.py`: `List`, `MetricsCollector`
- `zhar_lib/cli_dod.py`: `check_dod`
- `zhar_lib/feature_flags.py`: `time`, `timedelta`
- `zhar_lib/canary.py`: `Optional`, `field`, `FeatureFlagManager`
- `tests/test_feature_flags.py`: `time`

### Catching too general exception
- Множество места с `except Exception:` които трябва да бъдат по-специфични

### Unused variables/arguments
- `zhar_lib/feature_flags.py:187`: `latency_ms` не се използва
- `zhar_lib/canary.py:86, 114`: `canary_percentage` не се използва
- `zhar_lib/analysis.py:104`: `bytecode` не се използва
- `zhar_lib/cli_dod.py:66`: `report` не се използва
- `tests/test_feature_flags.py`: Няколко unused variables

## TODO коментари

- `zhar_lib/metrics.py:122`: TODO: имплементирай queue lag
- `zhar_lib/metrics.py:281`: TODO: Изчисляване на unit и critical paths coverage
- `zhar_lib/dod_checker.py:156`: TODO: Имплементирай schema compatibility тестове

## Резюме

### Критични (трябва да се поправят)
1. ✅ `core/vm.py:1265` - NameError (поправено)
2. ⚠️ `core/parser.py` - None access (трябва да се използва `_peek_safe()`)
3. ⚠️ `core/optimizer.py` - None access (трябва да се добавят проверки)

### Важни (препоръчително да се поправят)
- MyPy type errors
- Unused imports
- Catching too general exception

### Не-критични (може да се оставят)
- Unused variables/arguments
- TODO коментари

