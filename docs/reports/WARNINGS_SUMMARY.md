# Обобщение на предупрежденията

## Статистика

- **Общо предупреждения**: ~106 (linter) + ~50 (MyPy) = ~156
- **Ruff грешки**: ~3590 (включително стилови)
- **MyPy грешки**: ~50 (type errors)

## Категории предупреждения

### 1. Linter Warnings (106)

#### A. Unused Imports (30+)
- `zhar_lib/examples.py`: `os`, `json`
- `zhar_lib/errors.py`: `Path`, `ZharSyntaxError`, `ZharTypeError`, `ZharRuntimeError`, `ZharNameError`, `ZharIndexError`, `ZharKeyError`
- `zhar_lib/analysis.py`: `ast`, `List`, `Tuple`, `field`, `json`
- `zhar_lib/automation.py`: `os`, `subprocess`, `Callable`
- `zhar_lib/integration.py`: `sys`, `vm`, `parser`
- `zhar_lib/metrics.py`: `time`, `Callable`, `timedelta`
- `zhar_lib/dod_checker.py`: `List`, `MetricsCollector`
- `zhar_lib/cli_dod.py`: `check_dod`
- `zhar_lib/feature_flags.py`: `time`, `timedelta`
- `zhar_lib/canary.py`: `Optional`, `field`, `FeatureFlagManager`
- `tests/test_feature_flags.py`: `time`
- `tests/test_zhar_lib_integration.py`: `tempfile`, `Path`, `ErrorAnalyzer`, `ErrorReporter`

#### B. Catching Too General Exception (20+)
- `core/bridges/base.py`: 5 места
- `core/parser.py`: 2 места
- `zhar_lib/examples.py`: 2 места
- `zhar_lib/analysis.py`: 2 места
- `zhar_lib/automation.py`: 5 места
- `zhar_lib/integration.py`: 4 места
- `zhar_lib/error_reporter.py`: 2 места
- `zhar_lib/feature_flags.py`: 3 места
- `zhar_lib/canary.py`: 1 място
- `zhar_lib/__init__.py`: 1 място
- `tests/test_zhar_lib_integration.py`: 2 места
- `tests/test_error_reporting_demo.py`: 2 места

#### C. Unused Variables/Arguments (10+)
- `zhar_lib/feature_flags.py:187`: `latency_ms` не се използва
- `zhar_lib/canary.py:86, 114`: `canary_percentage` не се използва
- `zhar_lib/analysis.py:104`: `bytecode` не се използва
- `zhar_lib/cli_dod.py:66`: `report` не се използва
- `zhar_lib/automation.py:275`: `ast_obj` не се използва
- `tests/test_feature_flags.py`: 3 unused variables

#### D. Code Style Issues (20+)
- `core/bridges/base.py`: 
  - Unnecessary ellipsis constants (5)
  - Unnecessary pass statements (4)
  - Use lazy % formatting in logging (10+)
  - Consider explicitly re-raising (3)
- `zhar_lib/integration.py`: Unnecessary pass statements (2)
- `tests/test_error_reporting_demo.py`: Using f-string without interpolation

#### E. Global Statement Usage (4)
- `zhar_lib/integration.py:144`
- `zhar_lib/error_reporter.py:126`
- `zhar_lib/metrics.py:330`
- `zhar_lib/feature_flags.py:256`

#### F. Protected Member Access (1)
- `zhar_lib/automation.py:77`: Access to `_categorize_error`

### 2. MyPy Type Errors (~50)

#### A. Import Errors (2)
- `core/typecheck.py:7`: Cannot find `core.typecheck_strict`
- `core/runtime/builtins.py:9`: Cannot find `core.living_objects`

#### B. Type Annotation Issues (10+)
- `core/objects.py:169`: Returning Any instead of `ZharClass | None`
- `core/optimizer.py:258`: Need type annotation for `new_instrs`
- `core/bridges/python_safe.py:41`: Need type annotation for `data`
- `core/parser.py:200, 333`: Item "None" of "Tok | None" has no attribute "value"
- `core/parser.py:206`: Incompatible return value type (got "Call", expected "Statement")
- `core/optimizer.py:68`: Invalid index type "Any | None"

#### C. Unreachable Statements (3)
- `core/runtime/interp.py:162`
- `core/runtime/executor.py:50`
- `core/bridges/python_safe.py:32`

#### D. Union Attribute Errors (5+)
- `core/runtime/interp.py:166`: Item "None" has no attribute "values"
- `core/runtime/executor.py:47`: Incompatible types in assignment

#### E. Type Assignment Errors (15+)
- `core/convert.py`: Multiple "Cannot assign to a type" errors
- `core/syntax/parser.py`: Multiple incompatible type assignments
- `core/bg_interpreter.py`: Multiple missing/incorrect method definitions

### 3. Ruff Style Warnings (~3590)

#### A. Cyrillic Character Warnings (RUF001, RUF002, RUF003) - Много
- Всички български текстове в `cli/zhar.py` и други файлове
- **Забележка**: Това е очаквано за български проект и може да се игнорира

#### B. Pathlib Suggestions (PTH*) - ~20
- `os.path.abspath()` → `Path.resolve()`
- `os.path.exists()` → `Path.exists()`
- `os.path.isfile()` → `Path.is_file()`
- `open()` → `Path.open()`
- И други `os.path` функции

#### C. Complexity Warnings (PLR*) - ~10
- `cli/zhar.py`: Too many branches/statements/return statements
- **Забележка**: CLI файловете често имат висока сложност

#### D. Security Warnings (S*) - ~5
- `S603`: subprocess call without check
- `S104`: hardcoded bind all interfaces
- `S108`: hardcoded temp file
- `S605`: start process with shell

### 4. TODO Коментари (3)

- `zhar_lib/metrics.py:122`: TODO: имплементирай queue lag
- `zhar_lib/metrics.py:281`: TODO: Изчисляване на unit и critical paths coverage
- `zhar_lib/dod_checker.py:156`: TODO: Имплементирай schema compatibility тестове

## Приоритети

### Висок приоритет (трябва да се поправят)
1. **MyPy type errors** - Може да причинят runtime грешки
2. **Unused imports** - Замърсяват кода
3. **Catching too general exception** - Може да скрие грешки

### Среден приоритет (препоръчително)
1. **Unused variables/arguments** - Замърсяват кода
2. **Code style issues** - Подобряват четимостта
3. **Pathlib suggestions** - Модернизират кода

### Нисък приоритет (може да се оставят)
1. **Cyrillic character warnings** - Очаквано за български проект
2. **Complexity warnings** - CLI файловете често са сложни
3. **TODO коментари** - За бъдеща работа

## Препоръки

### За незабавно действие
1. Премахни unused imports
2. Поправи MyPy type errors
3. Замени `except Exception:` с по-специфични exceptions

### За по-късно
1. Мигрирай към `pathlib` вместо `os.path`
2. Рефакторирай сложни функции
3. Имплементирай TODO коментарите

### За игнориране
1. Cyrillic character warnings (RUF001, RUF002, RUF003)
2. Complexity warnings в CLI файлове (ако са оправдани)
3. Някои style warnings които не влияят на функционалността

## Статус

- ✅ **Критични грешки**: Поправени
- ⚠️ **Type errors**: Частично поправени
- ⚠️ **Linter warnings**: Множество (не критични)
- ⚠️ **Style warnings**: Множество (не критични)
