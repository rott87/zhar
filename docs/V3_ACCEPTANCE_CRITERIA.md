# ЖАР v3 - Acceptance Criteria (Golden Suites)

**Версия:** v3.0.0-acceptance  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - Референция за "зелена линия" на v3

## Преглед

Този документ дефинира acceptance критериите (golden suites) за ЖАР v3, които служат като "зелена линия" - минимални критерии за приемка, които трябва да се преминат преди да се счита v3 за готов за production.

## "Зелена линия" за v3

**"Зелена линия"** означава минималния набор от тестове и критерии, които трябва да преминат успешно, за да се счита v3 за стабилен и готов за production използване.

### Общи принципи

1. **Всички golden suites трябва да преминат** - 100% успех
2. **Всички acceptance критерии трябва да са покрити** - 100% покритие
3. **Всички компоненти трябва да са стабилни** - Няма регресии
4. **Всички документации трябва да са актуални** - Синхронизирани с имплементацията

## 1. Grammar & Lexer - Golden Suite

**Статус:** ✅ Замразена  
**Референция:** `docs/GRAMMAR_TYPES_V3_FREEZE.md`, `docs/grammar/EBNF_FINAL.md`

### Acceptance критерии

#### 1.1 Golden Files Parsing

**Критерий:** Всички golden файлове трябва да се парсват успешно без грешки.

**Тестове:**
- `tests/golden/test_golden_files.py`
- `examples/golden/*.zhar` (7 файла)

**Golden файлове:**
- ✅ `hello_world.zhar` - Базов "Здравей, свят!" пример
- ✅ `arithmetic.zhar` - Аритметични операции
- ✅ `expressions.zhar` - Изрази
- ✅ `functions.zhar` - Функции
- ✅ `if_else.zhar` - Условни конструкции
- ✅ `literals.zhar` - Литерали
- ✅ `loops.zhar` - Цикли

**Критерии за приемка:**
- [ ] Всички 7 golden файлове се парсват без lexer грешки
- [ ] Всички 7 golden файлове се парсват без parser грешки
- [ ] Всички 7 golden файлове генерират валиден AST
- [ ] Всички 7 golden файлове имат поне един statement

#### 1.2 EBNF Coverage

**Критерий:** Lexer трябва да покрива 100% от EBNF граматиката.

**Тестове:**
- `tests/golden/ebnf_coverage.py`
- `docs/grammar/EBNF_FINAL.md`

**Критерии за приемка:**
- [ ] Всички ключови думи са покрити (български)
- [ ] Всички оператори са покрити
- [ ] Всички литерали са покрити (числа, низове, булеви)
- [ ] Unicode идентификатори са покрити (кирилица + ASCII + `_`)
- [ ] Коментари са покрити (единични `#` и блокови `(* ... *)`)
- [ ] Escape последователности са покрити (`\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\uXXXX`)

#### 1.3 Bulgarian Keywords

**Критерий:** Всички български ключови думи трябва да се разпознават правилно.

**Тестове:**
- `tests/syntax/tokens/test_lexer.py`
- `core/lexer.py` - KEYWORDS dict

**Критерии за приемка:**
- [ ] Всички базови ключови думи (`ако`, `иначе`, `докато`, `за`, `в`, `функция`, `връщай`, `край`, `нека`, `константа`, `и`, `или`, `не`, `истина`, `лъжа`, `клас`, `нов`, `импортирай`)
- [ ] Всички фразови ключови думи (`иначе_ако`, `със_стъпка`, `крайфункция`, `крайдокато`, `крайако`, `краймодул`)
- [ ] Всички алтернативни варианти (`когато`/`щом` → `ако`, `инак`/`другояче` → `иначе`, `повтаряй` → `докато`)

## 2. Parser & AST - Golden Suite

**Статус:** ✅ Замразена  
**Референция:** `docs/GRAMMAR_TYPES_V3_FREEZE.md`, `docs/grammar/PRECEDENCE_TABLE.md`

### Acceptance критерии

#### 2.1 AST Generation

**Критерий:** Parser трябва да генерира коректен AST за всички конструктиви.

**Тестове:**
- `tests/golden/test_golden_files.py`
- `tests/syntax/tokens/test_parser.py`

**Критерии за приемка:**
- [ ] Expression типове: NumberExpr, StringExpr, BooleanExpr, IdentifierExpr, BinaryExpr, UnaryExpr, CallExpr, AssignmentExpr, IndexExpr, SliceExpr, AttributeAccessExpr, ListExpr, DictExpr, NullExpr
- [ ] Statement типове: LetStmt, ConstStmt, PrintStmt, IfStmt, WhileStmt, ForStmt, FunctionStmt, ReturnStmt, ImportStmt, BlockStmt, ExprStmt
- [ ] Expression priorities: assignment (right-assoc), logical_or, logical_and, equality, comparison, term, factor, unary, call, primary
- [ ] Span tracking: всеки AST node има валиден Span

#### 2.2 Operator Precedence

**Критерий:** Parser трябва да спазва правилните operator precedence и associativity.

**Тестове:**
- `docs/grammar/PRECEDENCE_TABLE.md`
- `tests/syntax/tokens/test_parser.py`

**Критерии за приемка:**
- [ ] Всички 10 нива на precedence са правилно имплементирани
- [ ] Left-associative оператори (`+`, `-`, `*`, `/`, `%`, `==`, `!=`, `<`, `<=`, `>`, `>=`, `и`, `или`)
- [ ] Right-associative оператори (`=`, `**`)
- [ ] Unary оператори (`не`, `-`) имат правилен precedence
- [ ] Function calls и indexing имат правилен precedence

#### 2.3 Error Recovery

**Критерий:** Parser трябва да има error recovery механизъм.

**Тестове:**
- `tests/syntax/tokens/test_parser.py`
- `tests/test_errors_1_8.py`

**Критерии за приемка:**
- [ ] Синхронизация до `;`, `}`, или ключови думи
- [ ] Ясни съобщения за грешки с позиционни данни
- [ ] Продължаване на parsing след грешка (когато е възможно)

## 3. Type System v3 - Golden Suite

**Статус:** ✅ Финализирана  
**Референция:** `docs/TYPE_SYSTEM_V3_FINAL.md`, `docs/TYPE_SYSTEM_V3_API.md`

### Acceptance критерии

#### 3.1 Type Unification

**Критерий:** Type unification трябва да работи правилно за всички типове.

**Тестове:**
- `core/type_unification.py`
- `tests/test_type_safety.py`

**Критерии за приемка:**
- [ ] Еднакви типове се унифицират успешно
- [ ] Type variables се заместват правилно
- [ ] Generic типове се унифицират с правилни параметри
- [ ] Числени типове (`цяло` и `реално`) се унифицират към `реално`
- [ ] Несъвместими типове връщат `None`

#### 3.2 Type Inference

**Критерий:** Type inference трябва да работи правилно за всички изрази.

**Тестове:**
- `core/typecheck_v3.py`
- `tests/test_type_annotations_bg.py`

**Критерии за приемка:**
- [ ] Literals се инференцират правилно (`10` → `реално`, `"hello"` → `низ`)
- [ ] List literals се инференцират правилно (`[1, 2, 3]` → `Списък<реално>`)
- [ ] Binary operations се инференцират с унификация
- [ ] Type annotations се използват ако са налични
- [ ] Empty lists се инференцират правилно (`[]` → `Списък<неизвестен>` в strict режим)

#### 3.3 Generics

**Критерий:** Generics трябва да работят правилно за базови типове.

**Тестове:**
- `core/type_unification.py`
- `tests/test_type_annotations_bg.py`

**Критерии за приемка:**
- [ ] `Списък<T>` се парсва и форматира правилно
- [ ] `Речник<K, V>` се парсва и форматира правилно
- [ ] Generic типове се унифицират правилно
- [ ] Generic типове се инференцират от list literals

#### 3.4 Strict/Soft Mode

**Критерий:** Strict и Soft режим трябва да работят правилно.

**Тестове:**
- `core/typecheck_v3.py`
- `tests/test_type_safety.py`

**Критерии за приемка:**
- [ ] Soft режим позволява numeric coercion (`цяло` ↔ `реално`)
- [ ] Soft режим генерира warnings вместо errors
- [ ] Strict режим не позволява numeric coercion
- [ ] Strict режим генерира errors вместо warnings
- [ ] Core модули (`core/`, `std/`) автоматично използват strict режим

#### 3.5 Type Diagnostics

**Критерий:** Type diagnostics трябва да предоставят ясни съобщения за грешки.

**Тестове:**
- `core/typecheck_v3.py`
- `tests/test_type_safety.py`

**Критерии за приемка:**
- [ ] `TypecheckError` структура е правилна (message, file_path, line, column, error_type, suggestion)
- [ ] Error types са правилни (`TYPE_ERROR`, `TYPE_MISMATCH`, `TYPE_WARNING`, `UNDEFINED_FUNCTION`)
- [ ] Error formatting включва позиционни данни и suggestions
- [ ] Bulgarian имена на типове се използват правилно

## 4. Frontend (Lexer/Parser) - Golden Suite

**Статус:** ✅ Замразена  
**Референция:** `docs/V3_CORE_FREEZE.md`, `core/native/cpp/ACCEPTANCE_CHECKLIST.md`

### Acceptance критерии

#### 4.1 Python Frontend

**Критерий:** Python frontend трябва да работи правилно за всички golden файлове.

**Тестове:**
- `tests/golden/test_golden_files.py`
- `tests/syntax/tokens/test_lexer.py`
- `tests/syntax/tokens/test_parser.py`

**Критерии за приемка:**
- [ ] Всички golden файлове се парсват успешно
- [ ] Всички golden файлове генерират валиден AST
- [ ] Няма lexer грешки
- [ ] Няма parser грешки

#### 4.2 C++ Frontend (v3)

**Критерий:** C++ frontend трябва да работи правилно за всички golden файлове.

**Тестове:**
- `tests/golden/test_golden_files.py` (C++ тестове)
- `core/native/cpp/ACCEPTANCE_CHECKLIST.md`

**Критерии за приемка:**
- [ ] C++ frontend е наличен (`is_v3_available()`)
- [ ] Всички golden файлове се парсват с C++ frontend
- [ ] C++ AST съвпада с Python AST (за същите входове)
- [ ] Fallback към Python frontend работи правилно

#### 4.3 Rust Frontend (планирано)

**Критерий:** Rust frontend трябва да работи правилно за всички golden файлове.

**Тестове:**
- `rust_core/src/grammar/` (планирано)

**Критерии за приемка:**
- [ ] Rust frontend е наличен
- [ ] Всички golden файлове се парсват с Rust frontend
- [ ] Rust AST съвпада с Python AST (за същите входове)

## 5. Runtime & VM - Golden Suite

**Статус:** ⚠️ Частично  
**Референция:** `docs/V3_CORE_FREEZE.md`

### Acceptance критерии

#### 5.1 Basic Execution

**Критерий:** VM трябва да изпълнява правилно базови програми.

**Тестове:**
- `tests/test_vm.py`
- `examples/basic/*.zhar` (15 файла с `.expect` файлове)

**Критерии за приемка:**
- [ ] Всички 15 basic примери се изпълняват успешно
- [ ] Output съвпада с `.expect` файлове
- [ ] Няма runtime грешки
- [ ] Performance е приемлива (< 1s за типичен лаптоп)

#### 5.2 Error Handling

**Критерий:** VM трябва да обработва правилно runtime грешки.

**Тестове:**
- `tests/test_errors_1_8.py`
- `tests/test_error_reporting_demo.py`

**Критерии за приемка:**
- [ ] Division by zero се хваща правилно
- [ ] Index out of bounds се хваща правилно
- [ ] Type errors се хващат правилно
- [ ] Ясни съобщения за грешки с позиционни данни

## 6. Stdlib v1 - Golden Suite

**Статус:** ✅ Замразена  
**Референция:** `docs/V3_CORE_FREEZE.md`, `std/STDLIB_V1_MATRIX.md`

### Acceptance критерии

#### 6.1 Conformance Tests

**Критерий:** Всички conformance тестове трябва да преминат успешно.

**Тестове:**
- `std/tests/conformance/*.zhar`
- `.github/workflows/zhar-ci.yml` (CI стъпка)

**Критерии за приемка:**
- [ ] Всички conformance тестове се изпълняват успешно
- [ ] CI стъпка "Run Stdlib v1 Conformance Tests" преминава
- [ ] Няма регресии в conformance тестове

#### 6.2 Official Packages

**Критерий:** Всички официални пакети трябва да работят правилно.

**Тестове:**
- `std/math/` - Математически функции
- `std/json/` - JSON парсване и сериализация
- `std/io/` - Файлови операции

**Критерии за приемка:**
- [ ] `math` пакет работи правилно
- [ ] `json` пакет работи правилно
- [ ] `io` пакет работи правилно
- [ ] Всички пакети имат тестове

## 7. CLI & Tools - Golden Suite

**Статус:** ⚠️ Частично  
**Референция:** `docs/V3_CORE_FREEZE.md`

### Acceptance критерии

#### 7.1 CLI Commands

**Критерий:** Всички CLI команди трябва да работят правилно.

**Тестове:**
- `tests/smoke/test_cli_ast.py`
- `tests/test_quickstart.py`

**Критерии за приемка:**
- [ ] `zhar run <file>` работи правилно
- [ ] `zhar check <file>` работи правилно
- [ ] `zhar build <file>` работи правилно (ако е наличен)
- [ ] `zhar test` работи правилно
- [ ] `zhar fmt <file>` работи правилно (ако е наличен)
- [ ] `zhar doc <file>` работи правилно (ако е наличен)
- [ ] `zhar pkg` работи правилно (ако е наличен)
- [ ] `--help` показва перфектна документация

#### 7.2 Engine Selection

**Критерий:** Engine selection трябва да работи правилно.

**Тестове:**
- `tests/smoke/test_cli_ast.py`

**Критерии за приемка:**
- [ ] `--engine=vm` работи правилно (по подразбиране)
- [ ] `--engine=v3` работи правилно (ако е наличен)
- [ ] Fallback към VM работи правилно (ако v3 не е наличен)
- [ ] Verbose съобщения за engine използване

## 8. Integration Tests - Golden Suite

**Статус:** ⚠️ Частично  
**Референция:** `docs/V3_CORE_FREEZE.md`

### Acceptance критерии

#### 8.1 End-to-End Tests

**Критерий:** End-to-end тестове трябва да преминат успешно.

**Тестове:**
- `tests/test_quickstart.py`
- `tests/test_demo_programs.py`
- `tests/test_bulgarian_integration.py`

**Критерии за приемка:**
- [ ] Всички quickstart примери работят
- [ ] Всички demo програми работят
- [ ] Bulgarian integration работи правилно

#### 8.2 Property Tests

**Критерий:** Property тестове трябва да преминат успешно.

**Тестове:**
- `tests/property_tests/test_grammar_properties.py`
- `tests/property_tests/test_parser_compiler_properties.py`
- `tests/property_tests/test_vm_properties.py`

**Критерии за приемка:**
- [ ] Grammar property тестове преминават
- [ ] Parser/Compiler property тестове преминават
- [ ] VM property тестове преминават

## 9. Documentation - Golden Suite

**Статус:** ✅ Финализирана  
**Референция:** `docs/`

### Acceptance критерии

#### 9.1 Core Documentation

**Критерий:** Всички core документи трябва да са актуални и точни.

**Документи:**
- `docs/GRAMMAR_TYPES_V3_FREEZE.md`
- `docs/V3_CORE_FREEZE.md`
- `docs/TYPE_SYSTEM_V3_FINAL.md`
- `docs/TYPE_SYSTEM_V3_API.md`
- `docs/grammar/EBNF_FINAL.md`
- `docs/grammar/PRECEDENCE_TABLE.md`

**Критерии за приемка:**
- [ ] Всички документи са актуални
- [ ] Всички документи са точни
- [ ] Всички документи са синхронизирани с имплементацията

#### 9.2 API Documentation

**Критерий:** Всички API документи трябва да са актуални и точни.

**Документи:**
- `docs/TYPE_SYSTEM_V3_API.md`
- `core/type_unification.py` (docstrings)
- `core/typecheck_v3.py` (docstrings)

**Критерии за приемка:**
- [ ] Всички API документи са актуални
- [ ] Всички API документи са точни
- [ ] Всички docstrings са актуални

## 10. CI/CD - Golden Suite

**Статус:** ✅ Имплементирана  
**Референция:** `.github/workflows/zhar-ci.yml`

### Acceptance критерии

#### 10.1 CI Pipeline

**Критерий:** CI pipeline трябва да преминава успешно за всички тестове.

**Тестове:**
- `.github/workflows/zhar-ci.yml`

**Критерии за приемка:**
- [ ] Всички unit тестове преминават
- [ ] Всички integration тестове преминават
- [ ] Всички conformance тестове преминават
- [ ] Всички property тестове преминават
- [ ] Всички golden тестове преминават

#### 10.2 Regression Tests

**Критерий:** Regression тестове трябва да преминават успешно.

**Тестове:**
- `tests/golden/test_golden_files.py`
- `examples/basic/*.zhar` с `.expect` файлове

**Критерии за приемка:**
- [ ] Всички golden файлове се парсват успешно
- [ ] Всички basic примери се изпълняват успешно
- [ ] Output съвпада с `.expect` файлове

## 11. "Зелена линия" - Минимални критерии

### Общи критерии

1. **Всички golden suites трябва да преминат** - 100% успех
2. **Всички acceptance критерии трябва да са покрити** - 100% покритие
3. **Всички компоненти трябва да са стабилни** - Няма регресии
4. **Всички документации трябва да са актуални** - Синхронизирани с имплементацията

### Минимални критерии за приемка

#### Задължителни (Must Have)

- [ ] **Grammar & Lexer:** Всички 7 golden файлове се парсват успешно
- [ ] **Parser & AST:** Всички AST типове се генерират правилно
- [ ] **Type System:** Unification, inference, generics работят правилно
- [ ] **Frontend:** Python frontend работи за всички golden файлове
- [ ] **Runtime:** Всички 15 basic примери се изпълняват успешно
- [ ] **Stdlib:** Всички conformance тестове преминават
- [ ] **CLI:** Основни команди (`run`, `check`) работят правилно
- [ ] **CI:** CI pipeline преминава успешно

#### Желателни (Should Have)

- [ ] **C++ Frontend:** C++ frontend работи за всички golden файлове
- [ ] **Property Tests:** Всички property тестове преминават
- [ ] **Integration Tests:** Всички integration тестове преминават
- [ ] **Documentation:** Всички документи са актуални

#### Опционални (Nice to Have)

- [ ] **Rust Frontend:** Rust frontend работи за всички golden файлове
- [ ] **Performance:** Performance е приемлива (< 1s за типичен лаптоп)
- [ ] **Advanced CLI:** Advanced команди (`build`, `fmt`, `doc`, `pkg`) работят

## 12. Тестване на "Зелена линия"

### Автоматизирано тестване

```bash
# Run всички golden тестове
pytest tests/golden/ -v -m golden

# Run всички acceptance критерии
pytest tests/ -v -k "golden or acceptance"

# Run всички conformance тестове
python -m cli.zhar run std/tests/conformance/*.zhar

# Run всички basic примери
for file in examples/basic/*.zhar; do
    python -m cli.zhar run "$file" > "${file%.zhar}.actual"
    diff "${file%.zhar}.expect" "${file%.zhar}.actual"
done
```

### Ръчно тестване

1. **Grammar & Lexer:** Проверка на всички golden файлове
2. **Parser & AST:** Проверка на AST структурата
3. **Type System:** Проверка на type checking
4. **Frontend:** Проверка на frontend интеграция
5. **Runtime:** Проверка на VM изпълнение
6. **Stdlib:** Проверка на stdlib функции
7. **CLI:** Проверка на CLI команди
8. **CI:** Проверка на CI pipeline

## 13. Версия

- **Acceptance Criteria Version:** v3.0.0-acceptance
- **ЖАР Version:** v3.0.0
- **Git Tag:** `v3-acceptance-criteria`

## 14. Референции

- **Grammar & Types Freeze:** `docs/GRAMMAR_TYPES_V3_FREEZE.md`
- **V3 Core Freeze:** `docs/V3_CORE_FREEZE.md`
- **Type System v3 Final:** `docs/TYPE_SYSTEM_V3_FINAL.md`
- **Type System v3 API:** `docs/TYPE_SYSTEM_V3_API.md`
- **EBNF Final:** `docs/grammar/EBNF_FINAL.md`
- **Precedence Table:** `docs/grammar/PRECEDENCE_TABLE.md`
- **Stdlib v1 Matrix:** `std/STDLIB_V1_MATRIX.md`
- **C++ Acceptance Checklist:** `core/native/cpp/ACCEPTANCE_CHECKLIST.md`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-acceptance

