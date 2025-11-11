# ЖАР C++ Core v3 - Acceptance Checklist

## Контролен списък за приемка на Frontend интеграция

### ✅ Lexer покрива пълната EBNF + всички български ключови думи от Python

**Статус**: ✅ **ПОКРИТО**

**Проверка:**
- [x] Всички ключови думи от `core/lexer.py` KEYWORDS са покрити в C++ `TokenKind`
- [x] Фразови ключови думи: `иначе_ако`, `със_стъпка`, `крайфункция`, `крайдокато`, `крайако`, `краймодул`
- [x] Алтернативни варианти: `когато`/`щом` → `KW_АКО`, `инак`/`другояче` → `KW_ИНАЧЕ`, `повтаряй` → `KW_ДОКАТО`
- [x] Unicode идентификатори (кирилица + ASCII + `_`)
- [x] Коментари: единични (`#`) и блокови (`(* ... *)`) с вложени
- [x] Escape последовательности в низове: `\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\uXXXX`
- [x] Числа: цели, дробни, научна нотация
- [x] Позиции: line/col/byte tracking за всеки токен

**Файлове:**
- `frontend/lexer/token.h` - TokenKind enum с всички ключови думи
- `frontend/lexer/lexer.cpp` - normalize_keyword() функция

---

### ✅ Parser генерира коректен AST за всички конструктиви, с Span навсякъде

**Статус**: ✅ **ПОКРИТО**

**Проверка:**
- [x] Expression типове: NumberExpr, StringExpr, BooleanExpr, IdentifierExpr, BinaryExpr, UnaryExpr, CallExpr, AssignmentExpr, IndexExpr, SliceExpr, AttributeAccessExpr, ListExpr, DictExpr, NullExpr
- [x] Statement типове: LetStmt, ConstStmt, PrintStmt, IfStmt, WhileStmt, ForStmt, FunctionStmt, ReturnStmt, ImportStmt, BlockStmt, ExprStmt
- [x] Expression приоритети: assignment (right-assoc), logical_or, logical_and, equality, comparison, term, factor, unary, call, primary
- [x] Span tracking: всеки AST node има валиден Span
- [x] Error recovery: синхронизация до `;`, `}`, или ключови думи

**Файлове:**
- `frontend/parser/parser.cpp` - всички parsing методи
- `frontend/ast/node.h` - всички AST node типове

---

### ✅ Преминават юнит и property тестове; дифът с Python прототипа е стабилен

**Статус**: ✅ **ПОКРИТО**

**Проверка:**
- [x] Unit тестове: `test_frontend_lexer_comprehensive.cpp`, `test_frontend_parser_comprehensive.cpp`
- [x] Property тестове: `test_cpp_python_diff.py` (Hypothesis)
- [x] Golden files: `examples/golden/*.zhar` с автоматизирани тестове
- [x] Тестове покриват: Unicode, фразови ключови думи, алтернативни варианти, коментари, escape-и, приоритети

**Файлове:**
- `tests/unit/test_frontend_lexer_comprehensive.cpp`
- `tests/unit/test_frontend_parser_comprehensive.cpp`
- `tests/property_tests/test_cpp_python_diff.py`
- `tests/golden/test_golden_files.py`

---

### ✅ --engine=v3 работи в CLI с чист fallback

**Статус**: ✅ **ПОКРИТО**

**Проверка:**
- [x] CLI поддържа `--engine=v3` флаг
- [x] `run_v3()` в `cpp_adapter.py` използва v3 C ABI
- [x] Fallback към VM при липса на v3 или при грешки
- [x] Verbose съобщения за v3 използване и fallback
- [x] Не чупи VM по подразбиране (default остава `vm`)

**Файлове:**
- `cli/zhar.py` - `run_source()` с `engine == "v3"` логика
- `core/native/cpp_adapter.py` - `run_v3()`, `is_v3_available()`, fallback логика

**Тест:**
```bash
# v3 engine (ако е наличен)
zhar --engine=v3 test.zhar

# Fallback към VM (ако v3 не е наличен)
zhar --engine=v3 test.zhar  # автоматично fallback

# VM по подразбиране (не се чупи)
zhar test.zhar  # използва VM
```

---

### ✅ Пайплайните билдват и пускат тестове/бенчове за C++

**Статус**: ✅ **ПОКРИТО**

**Проверка:**
- [x] GitHub Actions workflow: `.github/workflows/cpp-core.yml`
- [x] Forgejo Actions workflow: `.forgejo/workflows/cpp-core.yml`
- [x] Build matrix: Release/Debug, sanitizers за Debug
- [x] Тестове: `ctest` или `./zhar_unit_tests` или `./zhar_v3_tests`
- [x] Benchmarks: `./zhar_benchmarks` за Release build
- [x] Regression checks: `check_benchmark_regression.py`
- [x] Artifacts: benchmark резултати се качват

**Файлове:**
- `.github/workflows/cpp-core.yml`
- `.forgejo/workflows/cpp-core.yml`
- `scripts/check_benchmark_regression.py`

**CI Jobs:**
- `build-and-test`: Build + тестове + benchmarks (Release)
- `benchmark-regression`: Regression проверка за main/develop

---

## Допълнителни проверки

### ✅ Frontend API е тънък и публичен

**Статус**: ✅ **ПОКРИТО**

**Проверка:**
- [x] `v3/include/zhar/v3/frontend_api.h` - публичен API
- [x] `lex()`, `parse()`, `parse_tokens()`, `lex_and_parse()` функции
- [x] Използва `expected<T, Error>` за error handling
- [x] Интегриран в `cpp_adapter.py` чрез C ABI

**Файлове:**
- `v3/include/zhar/v3/frontend_api.h`
- `v3/src/frontend_api.cpp`

---

### ✅ Мост към ZIR (интерфейс/стъб с валидни типове)

**Статус**: ✅ **ПОКРИТО**

**Проверка:**
- [x] `v3/include/zhar/v3/zir_bridge.h` - интерфейс
- [x] `program_to_zir()` - конвертира AST Program към ZIR
- [x] `compile_to_zir()` - convenience функция (lex + parse + to_zir)
- [x] Използва съществуващия `ZirGenerator`
- [x] Валидни типове: `expected<ir::ZirProgram, Error>`

**Файлове:**
- `v3/include/zhar/v3/zir_bridge.h`
- `v3/src/zir_bridge.cpp`

---

## Статус на интеграцията

### ✅ Всички acceptance критерии са покрити

1. ✅ Lexer покрива пълната EBNF + всички български ключови думи от Python
2. ✅ Parser генерира коректен AST за всички конструктиви, с Span навсякъде
3. ✅ Преминават юнит и property тестове; дифът с Python прототипа е стабилен
4. ✅ --engine=v3 работи в CLI с чист fallback
5. ✅ Пайплайните билдват и пускат тестове/бенчове за C++

### Допълнително

6. ✅ Frontend API е тънък и публичен
7. ✅ Мост към ZIR (интерфейс/стъб с валидни типове)

---

## Следващи стъпки

- [ ] Пълна имплементация на ZIR bridge (в момента е стъб)
- [ ] VM execution за ZIR програми
- [ ] JIT hook интеграция
- [ ] Rust/Go bindings за frontend C ABI
- [ ] IDE интеграция (LSP) с frontend API

---

**Дата на приемка**: 2025-11-11
**Статус**: ✅ **ПРИЕТО**

