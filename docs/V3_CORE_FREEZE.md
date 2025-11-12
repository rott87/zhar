# ЖАР v3 - Минимално стабилно ядро - Замразяване

**Версия:** v3.0.0-core-freeze  
**Дата на замразяване:** 2024-11-12  
**Статус:** 🔒 **ЗАМРАЗЕНО** - Минимално стабилно ядро преди широки интеграции

## Преглед

Този документ замразява минималното стабилно ядро на ЖАР v3 като стабилна спецификация преди широки интеграции. Всички промени в ядрото трябва да бъдат одобрени и документирани.

## Мотивация

За да осигурим стабилност преди широки интеграции (LSP, компилатори, инструменти, екосистема), е необходимо да замразим минималното стабилно ядро v3, което включва:

1. **Граматика** - Синтаксис и структура на езика
2. **Типова система** - Типова система и проверки
3. **Frontend** - Lexer, Parser, AST
4. **IR (ZIR)** - Intermediate Representation
5. **VM** - Virtual Machine за изпълнение
6. **Модули** - Модулна система и импорти
7. **Грешки** - Error handling и диагностика

## 1. Граматика - Замразена

**Статус:** ✅ Замразена  
**Референция:** `docs/GRAMMAR_TYPES_V3_FREEZE.md`, `docs/grammar/grammar.ebnf`

### Замразени компоненти

- ✅ Всички синтаксисни правила
- ✅ Ключови думи (български)
- ✅ Expression priorities
- ✅ Unicode правила
- ✅ Коментари (единични и блокови)

### Версия

- **EBNF Reference:** v1.0
- **Git Tag:** `grammar-types-v3-freeze`

## 2. Типова система - Замразена

**Статус:** ✅ Замразена (Phase 1)  
**Референция:** `docs/GRAMMAR_TYPES_V3_FREEZE.md`, `docs/TYPES_V3_PHASE1.md`

### Замразени компоненти

- ✅ Базови типове (`число`, `низ`, `булев`, `нищо`)
- ✅ Generic синтаксис (`Списък<T>`, `Речник<K, V>`)
- ✅ Unification правила
- ✅ Strict mode поведение
- ✅ Type inference (базова)

### Версия

- **Type System:** v3.0.0 Phase 1
- **Git Tag:** `grammar-types-v3-freeze`

## 3. Frontend - Замразен

**Статус:** ✅ Замразен  
**Референция:** `core/native/cpp/frontend/`, `core/lexer.py`, `core/parser.py`

### Замразени компоненти

#### Lexer/Tokenizer

- ✅ Unicode-first поддръжка
- ✅ Български ключови думи
- ✅ Фразови ключови думи (`иначе_ако`, `със_стъпка`)
- ✅ Алтернативни варианти (`когато`/`щом`, `инак`/`другояче`)
- ✅ Escape последовательности
- ✅ Коментари (единични и блокови)
- ✅ Span tracking (line/col/byte)

#### Parser

- ✅ Recursive Descent Parser
- ✅ Expression priorities
- ✅ Statement типове
- ✅ Error recovery
- ✅ AST generation

#### AST

- ✅ Expression типове (NumberExpr, StringExpr, BinaryExpr, CallExpr, и т.н.)
- ✅ Statement типове (LetStmt, IfStmt, WhileStmt, FunctionStmt, и т.н.)
- ✅ Span tracking навсякъде

### Имплементации

- ✅ **Python:** `core/lexer.py`, `core/parser.py`
- ✅ **C++:** `core/native/cpp/frontend/lexer/`, `core/native/cpp/frontend/parser/`
- ✅ **Rust:** `rust_core/src/grammar/tokenizer.rs`, `rust_core/src/grammar/parser.rs`

## 4. IR (ZIR) - Замразен

**Статус:** ✅ Замразен  
**Референция:** `core/native/cpp/ir/zir/`

### Замразени компоненти

- ✅ ZIR формат (platform-independent)
- ✅ Сериализация (binary/JSON)
- ✅ Инструкции (базови операции)
- ✅ Метаданни (source maps, debug info)

### Версия

- **ZIR Format:** v1.0

## 5. VM - Замразен

**Статус:** ✅ Замразен  
**Референция:** `core/native/cpp/backend/vm/`, `core/vm.py`

### Замразени компоненти

- ✅ Threaded interpreter
- ✅ ZIR execution
- ✅ Environment management (locals/globals)
- ✅ Builtins injection
- ✅ Module loading

### Версия

- **VM:** v3.0

## 6. Модули - Замразени

**Статус:** ✅ Замразени  
**Референция:** `core/std_loader_v1.py`, `core/module.py`

### Замразени компоненти

- ✅ Module resolution (cwd → std → zharlibs → zpm vendor)
- ✅ Import statement (`импортирай ... [като ...]`)
- ✅ Module loading
- ✅ Namespace management

### Loader Order

1. **cwd** - Current working directory
2. **std** - Standard library
3. **zharlibs** - Vendor packages
4. **zpm vendor** - ZPM vendor cache

## 7. Грешки и диагностика - Замразени

**Статус:** ✅ Замразени  
**Референция:** `core/diagnostics/`, `core/exceptions.py`

### Замразени компоненти

#### Lexer/Parser Errors

- ✅ Positional errors (line/col)
- ✅ Error recovery
- ✅ Error synchronization

#### Semantic/Typecheck Errors

- ✅ Type errors с позиционни данни
- ✅ Soft/strict режим
- ✅ Ясни съобщения (на български)

#### Runtime Errors

- ✅ `NameError` - неизвестно име
- ✅ `TypeError` - неподдържана операция
- ✅ `ValueError` - невалидна стойност

## 8. API - Замразен

**Статус:** ✅ Замразен  
**Референция:** `core/native/cpp/v3/include/zhar/v3/`, `core/native/cpp/frontend/API.md`

### Замразени компоненти

#### Frontend API

- ✅ `lex()` - Tokenization
- ✅ `parse()` - Parsing
- ✅ `lex_and_parse()` - Combined

#### C ABI Interface

- ✅ `zhar_lex()` - C ABI lexer
- ✅ `zhar_parse()` - C ABI parser
- ✅ `zhar_compile()` - Compilation

### Версия

- **API Version:** v3.0

## 9. Имплементационен статус

### Python (Reference)

- ✅ **Lexer:** Пълно покритие
- ✅ **Parser:** Пълно покритие
- ✅ **Type checking:** Phase 1 имплементирано
- ✅ **VM:** Пълно покритие
- ✅ **Modules:** Пълно покритие

### C++ Core

- ✅ **Lexer:** Пълно покритие
- ✅ **Parser:** Пълно покритие
- ✅ **ZIR:** Пълно покритие
- ✅ **VM:** Пълно покритие
- ⚠️ **Type checking:** Частично (workaround за recursive types)

### Rust Core

- ✅ **Tokenizer:** Пълно покритие
- ✅ **Parser:** Пълно покритие
- ⚠️ **Types:** Частично (планирано)

## 10. Версиониране

### Версия на замразяване

- **Версия:** v3.0.0-core-freeze
- **Дата:** 2024-11-12
- **Git tag:** `v3-core-freeze` (създава се)

### Съвместимост

Всички имплементации трябва да са съвместими с тази спецификация:

- ✅ Python reference implementation
- ✅ C++ core implementation
- ✅ Rust core implementation
- ✅ LSP server

## 11. Процес за промени

### Замразени компоненти

Следните компоненти са **ЗАМРАЗЕНИ** и не могат да се променят без одобрение:

1. **Граматика** - Всички синтаксисни правила
2. **Типова система** - Базови типове, generics, unification
3. **Frontend API** - Публични интерфейси
4. **ZIR формат** - IR структура
5. **VM инструкции** - Базови операции
6. **Модулна система** - Loader order и resolution
7. **Error формати** - Error message структура

### Процес за одобрение на промени

За да се промени замразен компонент:

1. **Създай proposal** - Документирай предложената промяна
2. **Обсъждане** - Обсъди с екипа
3. **Одобрение** - Получи одобрение от maintainers
4. **Документация** - Актуализирай спецификацията
5. **Версиониране** - Създай нова версия на спецификацията

### Разрешени промени

Следните промени са разрешени без одобрение:

- ✅ Подобрения на error messages
- ✅ Подобрения на performance
- ✅ Bug fixes (които не променят поведението)
- ✅ Документация
- ✅ Тестове

## 12. Тестване

### Conformance тестове

Всички имплементации трябва да преминат conformance тестове:

```bash
# Run conformance tests
pytest tests/conformance/ -v
```

### Grammar тестове

Тестове за граматиката:

```bash
# Test grammar parsing
pytest tests/grammar/ -v
```

### Type checking тестове

Тестове за типовата система:

```bash
# Test type checking
pytest tests/typecheck/ -v
```

### VM тестове

Тестове за VM:

```bash
# Test VM execution
pytest tests/vm/ -v
```

## 13. Документация

### Референции

- **Grammar & Types Freeze:** `docs/GRAMMAR_TYPES_V3_FREEZE.md`
- **Grammar EBNF:** `docs/grammar/grammar.ebnf`
- **Type System v3:** `docs/TYPE_SYSTEM_V3.md`
- **Types v3 Phase 1:** `docs/TYPES_V3_PHASE1.md`
- **SPEC v3:** `docs/SPEC.md`
- **Compiler Architecture:** `core/native/cpp/COMPILER_ARCHITECTURE.md`
- **Frontend API:** `core/native/cpp/frontend/API.md`

### Имплементации

- **Python:** `core/lexer.py`, `core/parser.py`, `core/typecheck_v3.py`, `core/vm.py`
- **C++:** `core/native/cpp/frontend/`, `core/native/cpp/ir/zir/`, `core/native/cpp/backend/vm/`
- **Rust:** `rust_core/src/grammar/`

## 14. Миграция

### От v2 към v3

Миграцията от v2 към v3 е документирана в:

- `docs/SPEC.md` - Спецификация v3
- `docs/TYPE_SYSTEM_V3.md` - Типова система v3

### Breaking changes

Следните промени са breaking changes:

- ⚠️ Нова типова система (v3)
- ⚠️ Нов синтаксис за generics
- ⚠️ Strict mode по подразбиране за core модули
- ⚠️ Нов ZIR формат
- ⚠️ Нова VM архитектура

## 15. Заключение

Тази спецификация замразява минималното стабилно ядро на ЖАР v3 като стабилна версия преди широки интеграции. Всички промени трябва да бъдат одобрени и документирани.

**Следващи стъпки:**

1. ✅ Замразяване на граматиката
2. ✅ Замразяване на типовата система (Phase 1)
3. ✅ Замразяване на frontend
4. ✅ Замразяване на IR (ZIR)
5. ✅ Замразяване на VM
6. ✅ Замразяване на модулна система
7. ✅ Замразяване на error handling
8. ⏳ Широки интеграции (LSP, компилатори, инструменти)
9. ⏳ Phase 2 на типовата система (след стабилизация)

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-core-freeze

