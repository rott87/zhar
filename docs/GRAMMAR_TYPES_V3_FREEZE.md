# ЖАР v3 - Grammar & Types Freeze Specification

**Версия:** v3.0.0-freeze  
**Дата на замразяване:** 2024-11-12  
**Статус:** 🔒 **ЗАМРАЗЕНО** - Стабилна версия преди широки интеграции

## Преглед

Този документ замразява граматиката и типовата система на ЖАР v3 като стабилна спецификация преди широки интеграции. Всички промени в граматиката и типовете трябва да бъдат одобрени и документирани.

## Мотивация

Спецификацията v3 е все още чернова - типовата система и проверките са частично реализирани/планирани. За да осигурим стабилност преди широки интеграции (LSP, компилатори, инструменти), е необходимо да замразим:

1. **Граматика** - Синтаксис и структура на езика
2. **Типове** - Типова система и проверки

## 1. Граматика - Замразена спецификация

### 1.1 Референция

**Файл:** `docs/grammar/grammar.ebnf`  
**Версия:** Референция v1.0  
**Статус:** ✅ Замразена като референтна версия

### 1.2 Имплементирани конструктиви

#### Statements

- ✅ **Declarations**: `нека`, `константа`
- ✅ **Assignments**: `identifier = expression`
- ✅ **Control Flow**: `ако`/`иначе`/`тогава`, `докато`, `за ... в ...`
- ✅ **Functions**: `функция ... край`, `връщай`
- ✅ **I/O**: `печат(...)`
- ✅ **Modules**: `импортирай ... [като ...]`
- ✅ **Blocks**: `{ ... }`
- ✅ **Expressions**: expression statements

#### Expressions

- ✅ **Literals**: Numbers, Strings, Booleans, Null
- ✅ **Identifiers**: Unicode-aware (кирилица + ASCII + `_`)
- ✅ **Operators**: Binary (`+`, `-`, `*`, `/`, `%`, `==`, `!=`, `<`, `<=`, `>`, `>=`), Unary (`не`, `-`)
- ✅ **Calls**: Function calls, indexing, attribute access
- ✅ **Collections**: Lists `[ ... ]`, Dicts `{ ... }`
- ✅ **Parentheses**: `( ... )`

#### Expression Priorities (от най-нисък към най-висок)

```
1. assignment      (x = value) - right-associative
2. logical_or      (или)
3. logical_and     (и)
4. equality        (==, !=)
5. comparison      (<, <=, >, >=)
6. term            (+, -)
7. factor          (*, /, %)
8. unary           (не, -, !)
9. call            (function calls, indexing, attribute access)
10. primary        (literals, identifiers, parentheses)
```

### 1.3 Ключови думи (Bulgarian)

#### Control Flow
- `ако` / `когато` / `щом` - if
- `иначе` / `инак` / `другояче` - else
- `иначе_ако` - else if
- `тогава` - then
- `докато` / `повтаряй` - while
- `за` - for
- `в` / `във` - in

#### Functions
- `функция` / `процедура` / `подпрограма` - function
- `връщай` - return
- `край` / `крайфункция` / `крайдокато` / `крайако` - end

#### Variables
- `нека` - let
- `константа` - const

#### Logic
- `и` - and
- `или` - or
- `не` - not

#### Values
- `истина` - true
- `лъжа` - false
- `нищо` / `неопределено` - null/none

### 1.4 Unicode поддръжка

- ✅ **Идентификатори**: кирилица + ASCII + `_`
- ✅ **Низове**: UTF-8 с escape последовательности (`\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\uXXXX`)
- ✅ **Коментари**: Единични (`#`) и блокови (`(* ... *)`) с вложени
- ✅ **Keyword нормализация**: NFC нормализация за ключови думи

### 1.5 Замразени правила

**⚠️ ВАЖНО:** Следните правила са замразени и не могат да се променят без одобрение:

1. **Expression priorities** - Приоритетите на операторите са фиксирани
2. **Keyword syntax** - Синтаксисът на ключовите думи е фиксиран
3. **Statement structure** - Структурата на statements е фиксирана
4. **Unicode rules** - Правилата за Unicode идентификатори са фиксирани

## 2. Типова система - Замразена спецификация

### 2.1 Текущо състояние

**Файл:** `core/typecheck_v3.py`, `core/type_unification.py`  
**Версия:** v3.0.0 Phase 1  
**Статус:** ✅ Частично имплементирано

### 2.2 Имплементирани функции

#### ✅ Phase 1 (Имплементирано)

- ✅ **Базова инференция** - Извеждане на типове от литерали
- ✅ **Type checking** - Проверка на типова съвместимост
- ✅ **Strict mode** - Строг режим за по-строги проверки
- ✅ **Positional errors** - Грешки с позиционни данни
- ✅ **Унификация** - Унифициране на типове в изрази
- ✅ **Базови generics** - `Списък<T>`, `Речник<K, V>`
- ✅ **Strict-types за core** - Автоматично strict режим за core/std модули

#### ⚠️ Частично имплементирано

- ⚠️ **Type annotations** - Поддръжка на типови анотации (частична)
- ⚠️ **Function types** - Типове на функции (частична)

#### ❌ Планирано (НЕ замразено)

- ❌ **Union types** - `може(число | низ)`
- ❌ **Option types** - `може(T)`
- ❌ **Bounded generics** - `Списък<T where T: Number>`
- ❌ **Variance** - covariance/contravariance за generics
- ❌ **Type aliases** - `тип Числа = Списък<цяло>`

### 2.3 Базови типове (Замразени)

Следните типове са замразени и не могат да се променят:

- ✅ `число` / `цяло` / `реално` - Number types
- ✅ `низ` - String
- ✅ `булев` - Boolean
- ✅ `нищо` - Null/None
- ✅ `Списък<T>` - Generic list
- ✅ `Речник<K, V>` - Generic dictionary

### 2.4 Type checking правила (Замразени)

1. **Numeric coercion**: `цяло` и `реално` са съвместими в permissive режим
2. **Strict mode**: В strict режим, несъвместимите типове генерират грешки
3. **Core modules**: Core/std модули винаги използват strict режим
4. **Unification**: Типове се унифицират автоматично в изрази

### 2.5 Замразени правила

**⚠️ ВАЖНО:** Следните правила са замразени:

1. **Базови типове** - Списъкът от базови типове е фиксиран
2. **Generic синтаксис** - Синтаксисът за generics (`Списък<T>`, `Речник<K, V>`) е фиксиран
3. **Unification правила** - Правилата за унификация са фиксирани
4. **Strict mode поведение** - Поведението на strict режим е фиксирано

## 3. Имплементации

### 3.1 Python (Reference)

- **Lexer**: `core/lexer.py`
- **Parser**: `core/parser.py`
- **Type checking**: `core/typecheck_v3.py`
- **Type unification**: `core/type_unification.py`

### 3.2 C++ Core

- **Lexer**: `core/native/cpp/frontend/lexer/`
- **Parser**: `core/native/cpp/frontend/parser/`
- **Type checking**: `core/native/cpp/semantics/typecheck/`

### 3.3 Rust Core

- **Grammar**: `rust_core/src/grammar/`
- **Tokenizer**: `rust_core/src/grammar/tokenizer.rs`
- **Parser**: `rust_core/src/grammar/parser.rs`
- **Types**: `rust_core/src/grammar/types.rs`

## 4. Версиониране

### 4.1 Версия на замразяване

- **Версия**: v3.0.0-freeze
- **Дата**: 2024-11-12
- **Git tag**: `grammar-types-v3-freeze` (създава се)

### 4.2 Съвместимост

Всички имплементации трябва да са съвместими с тази спецификация:

- ✅ Python reference implementation
- ✅ C++ core implementation
- ✅ Rust core implementation
- ✅ LSP server

## 5. Процес за промени

### 5.1 Замразени компоненти

Следните компоненти са **ЗАМРАЗЕНИ** и не могат да се променят без одобрение:

1. **Граматика** - Всички синтаксисни правила
2. **Ключови думи** - Списъкът и синтаксисът на ключовите думи
3. **Expression priorities** - Приоритетите на операторите
4. **Базови типове** - Списъкът от базови типове
5. **Generic синтаксис** - Синтаксисът за generics
6. **Unification правила** - Правилата за унификация

### 5.2 Процес за одобрение на промени

За да се промени замразен компонент:

1. **Създай proposal** - Документирай предложената промяна
2. **Обсъждане** - Обсъди с екипа
3. **Одобрение** - Получи одобрение от maintainers
4. **Документация** - Актуализирай спецификацията
5. **Версиониране** - Създай нова версия на спецификацията

### 5.3 Разрешени промени

Следните промени са разрешени без одобрение:

- ✅ Подобрения на error messages
- ✅ Подобрения на performance
- ✅ Bug fixes (които не променят поведението)
- ✅ Документация
- ✅ Тестове

## 6. Тестване

### 6.1 Conformance тестове

Всички имплементации трябва да преминат conformance тестове:

```bash
# Run conformance tests
pytest tests/conformance/ -v
```

### 6.2 Grammar тестове

Тестове за граматиката:

```bash
# Test grammar parsing
pytest tests/grammar/ -v
```

### 6.3 Type checking тестове

Тестове за типовата система:

```bash
# Test type checking
pytest tests/typecheck/ -v
```

## 7. Документация

### 7.1 Референции

- **Grammar EBNF**: `docs/grammar/grammar.ebnf`
- **Type System v3**: `docs/TYPE_SYSTEM_V3.md`
- **Types v3 Phase 1**: `docs/TYPES_V3_PHASE1.md`
- **SPEC v3**: `docs/SPEC.md`

### 7.2 Имплементации

- **Python**: `core/lexer.py`, `core/parser.py`, `core/typecheck_v3.py`
- **C++**: `core/native/cpp/frontend/`
- **Rust**: `rust_core/src/grammar/`

## 8. Миграция

### 8.1 От v2 към v3

Миграцията от v2 към v3 е документирана в:

- `docs/SPEC.md` - Спецификация v3
- `docs/TYPE_SYSTEM_V3.md` - Типова система v3

### 8.2 Breaking changes

Следните промени са breaking changes:

- ⚠️ Нова типова система (v3)
- ⚠️ Нов синтаксис за generics
- ⚠️ Strict mode по подразбиране за core модули

## 9. Статус на имплементациите

### 9.1 Python (Reference)

- ✅ **Lexer**: Пълно покритие
- ✅ **Parser**: Пълно покритие
- ✅ **Type checking**: Phase 1 имплементирано
- ✅ **Type unification**: Имплементирано

### 9.2 C++ Core

- ✅ **Lexer**: Пълно покритие
- ✅ **Parser**: Пълно покритие
- ⚠️ **Type checking**: Частично (workaround за recursive types)

### 9.3 Rust Core

- ✅ **Tokenizer**: Пълно покритие
- ✅ **Parser**: Пълно покритие
- ⚠️ **Types**: Частично (планирано)

## 10. Заключение

Тази спецификация замразява граматиката и типовата система на ЖАР v3 като стабилна версия преди широки интеграции. Всички промени трябва да бъдат одобрени и документирани.

**Следващи стъпки:**

1. ✅ Замразяване на граматиката
2. ✅ Замразяване на типовата система (Phase 1)
3. ⏳ Широки интеграции (LSP, компилатори, инструменти)
4. ⏳ Phase 2 на типовата система (след стабилизация)

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-freeze

