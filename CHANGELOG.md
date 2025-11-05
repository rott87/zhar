# Changelog

Всички значими промени в проекта ЖАР са документирани тук.

Форматът е базиран на [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
и проектът следва [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### В процес
- LSP сървър за IDE интеграция
- Пълна типова проверка с извод
- JIT компилация
- ZPM регистър

---

## [2.0.0] - 2025-11-05

### 🇧🇬 Версия 1.9.3 - Пълна българизация

#### Добавени функционалности
- **70+ нови български ключови думи**: `когато`, `тогава`, `иначе`, `край`, `покажи`, `нека`, `процедура`, `връщай`
- **Unicode математически символи**: π (pi), ℯ (e), ≡ (еквивалентно), ≠ (неравно), ≤ (по-малко или равно), ≥ (по-голямо или равно)
- **Словни оператори**: `плюс`, `минус`, `умножено_по`, `по_голямо_от`, `по_малко_от`, `равно_на`
- **Булеви константи**: `истина` (true), `лъжа` (false)
- **IF-THEN-ELSE конструкции** с пълен български синтаксис

#### Технически подобрения
- Разширен **lexer** с поддръжка на Unicode идентификатори
- Обновен **parser** за нови граматични конструкции
- Нов **If AST възел** за условни изрази
- **VM поддръжка** за български builtin функции
- **Пълна интеграция** lexer → parser → compiler → VM

#### Примери
```zhar
# Условни конструкции
нека число = 15
когато число по_голямо_от 10 тогава
    покажи "числото е голямо"
иначе
    покажи "числото е малко"
край

# Unicode символи и словни оператори
нека площ = π умножено_по 5 умножено_по 5
покажи "Площта на кръга е: " плюс площ
```

#### Файлове
- `core/syntax/lexer.py` - българизиран лексер
- `core/syntax/parser.py` - поддръжка на нови конструкции
- `core/syntax/ast.py` - If AST възел
- `core/vm.py` - български builtin функции
- `test_bulgarian_final.zhar` - пълни тестове

**🎯 ЖАР сега поддържа пълноценно програмиране на български език!**

---

## [1.9.1] - 2025-11-25

### 🎯 Обектно-ориентирано програмиране

#### Добавени функционалности
- **Достъп до атрибути**: `обект.атрибут` синтаксис
- **AttributeAccess AST възел**: Представяне на достъп до атрибути в синтактичното дърво
- **Лексер поддръжка**: DOT токен за разграничаване на числа от атрибути
- **Парсер интеграция**: Приоритет 45 за DOT операция
- **Обектна система**: ZharObject и ZharClass за управление на обекти
- **Вградени класове**: Човек и Точка с методи и атрибути
- **Верижен достъп**: `обект.подобект.атрибут` за сложни структури
- **REPL интеграция**: Пълна поддръжка за обекти в интерактивния режим

#### Технически детайли
- Нов файл `core/objects.py` с обектната система
- Модификации в `core/syntax/lexer.py` за DOT токени
- Разширения в `core/syntax/ast.py` с AttributeAccess
- Обновления в `core/syntax/parser.py` за обработка на атрибути
- Интеграция в `core/bg_interpreter.py` за изпълнение на обекти
- REPL подобрения в `cli/zhar.py`

#### Тестове и примери
- 25+ нови тестове за обектната функционалност
- 5 демонстрационни файла в `examples/1.9.1/`
- Тест покритие: парсиране, интерпретация, обектна система
- Автоматизирани тестове за всички нови възможности

#### Файлове
- `core/objects.py` - обектна система
- `tests/test_attributes/` - тестове за атрибути
- `examples/1.9.1/` - примери за 1.9.1
- `README_1_9_1.md` - документация за обектното програмиране

---

## [0.2.0] - 2025-11-03

### 🎉 Основни промени

#### Унифицирана стандартна библиотека
- **КРИТИЧНО**: Обединени `std/` и `zharlibs/` → ЕДНА стабилна stdlib
- Нова структура: 13 категории (core, math, strings, collections, io, time, net, async, graphics, system, errors, logic, bridges)
- 49 модула организирани логически
- `zharlibs/` вече е САМО за vendored зависимости (`zhar pkg vendor`)
- Документация: `std/README.md`, `docs/std/STRUCTURE.md`, `docs/std/MIGRATION.md`

#### Пакетен мениджър (zpm)
- `zhar pkg init` — създава `zhar.toml` и `zpm.lock`
- `zhar pkg add NAME=PATH` — добавя локална зависимост
- `zhar pkg lock` — генерира lockfile с sha256 checksums
- `zhar pkg vendor` — копира зависимости в `zharlibs/`
- Документация: `docs/zpm/README.md`

#### CLI подобрения
- Централизирано изпълнение през `run_source()`
- `--strict-types` флаг за типова проверка
- `ZHAR_TC` environment variable за строг режим
- Стабилизирани подкоманди: run, repl, compile, check, fmt, test, doc, pkg

### ✨ Добавени

#### Компилатор и VM
- Байткод компилатор (`core/compiler_bc.py`) с оптимизиран печат
- VM с разширени builtins:
  - Стрингови: `ГорниБукви`, `ДолниБукви`, `Заглавни`, `Брой`, `Обръщане`
  - Списъчни: `Клонирай`, `Сортирай`, `Уникални`, `Реверсирай`, `Сума`, `Средно`
  - Други: `СлучайноЦяло`, sandbox-нати `ПрочетиТекст`/`ЗапишиТекст`
- Предотвратен дублиран `None` печат след `Печат(...)`

#### FFI Мостове
- AST интерпретатор с Python/Ruby/PHP мостове
- Soft fallback за PHP timeout в smoke тестове
- Безопасен Python мост (allow-list) в `core/bridges/python_safe.py`
- Конфигурация през `config/bridge.toml.sample`

#### Типова система и семантика
- Скелети `core/semantic.py` и `core/typecheck_v3.py`
- Wiring към CLI за `--strict-types`
- Функции за бърза проверка (`typecheck_quick`)

#### Документация
- `docs/SPEC.md` — Граматика, типове, области, модули, грешки (v3 чернова)
- `docs/vm/INSTR.md` — Пълна VM инструкциялна спецификация
- `docs/std/BUILTINS.md` — Списък на вградени функции с примери
- `docs/std/STRUCTURE.md` — Философия и правила за stdlib
- `docs/std/MIGRATION.md` — История на унификацията
- `docs/zpm/README.md` — Пълно zpm ръководство
- `std/README.md` — Въведение в стандартната библиотека
- `CONTRIBUTING.md` — Детайлно ръководство за contributors
- GitHub templates: bug report, feature request, question, PR template

### 🔧 Поправени
- IndentationError в `cli/zhar.py` (почистени счупени блокове)
- Дублиран печат след `Печат(...)` във VM
- AST `PythonВикай` връщаше `None` (сега извиква реалните мостове)
- PHP smoke timeout устойчивост
- Синтактични тестове очакват горно-нивови изрази (актуализирани примери)

### 🔄 Променени
- Структура на `std/`: кирилични директории преименувани на английски
- `.gitignore` обновен за `zharlibs/*` (не се комитва vendor кеш)
- Top-level .zhar файлове организирани в категории

### 🗑️ Премахнати
- Стари дублирани stdlib файлове от `zharlibs/`
- Временни `*_old/` директории
- Legacy Python файлове от `std/` (ast.py, __init__.py)

### ✅ Тестове
- 35+ автоматизирани теста (всички минават)
- Smoke тестове за Python/Ruby/PHP мостове
- Integration тестове за CLI команди
- Примери като acceptance тестове

---

## [0.1.0] - 2025-10-25

### Bridges & Demos

#### Добавени
- Ruby bridge:
  - Добавен `core/bridges/ruby_server.rb` с авто-require за stdlib.
  - Python мост `core/bridges/ruby_bridge.py` + алиаси `get_bridge()`/`available()`.
  - Вградено `RubyВикай` и `RubyЗареди` във VM.
  - Демота: `examples/ruby_demo.zhar` (v1.1, fix `String#upcase`), `examples/ruby_stdlib_demo.zhar` (v1.2).
- Python bridge:
  - Добавен `core/bridges/python_bridge.py` с авто-импорт на модули.
  - Вградени `PythonВикай` и `PythonЗареди`; демо `examples/python_stdlib_demo.zhar`.
- PHP bridge:
  - Добавен `core/bridges/php_server.php` и `core/bridges/php_bridge.py`.
  - Вградени `PHPВикай`, `PHPЗареди`, `PHPСъздай` (handle-базиран OOP).
  - Composer autoload се зарежда автоматично при наличие на `vendor/autoload.php`.
  - Демота: `examples/php_stdlib_demo.zhar`, `examples/php_oop_demo.zhar`.
- VM:
  - Регистрация на новите мостове; съвместимост с предишни импорти.
- Бележка:
  - Демотата избягват вложени списъци в аргументи поради ограничение в quick-лексера.

## 1.0-1α — Parser V1 (2025-10-25)
- Нов Unicode лексер с поддръжка на `()[]{},:` и escape-ни низове.
- Pratt парсер: изрази, списъци, речници, повиквания, присвояване.
- Временен AST изпълнител (dev режим).
- CLI override: при `-E ast` или `ZHAR_ENGINE=ast` се ползва Parser V1.
- Safety wrappers за `_cmd_run()` и `run_source()` за принудително минаване през Parser V1.
- Демота и тестове (към момента 10/40 acceptance).

## 1.0-2α — Hardening & CI (2025-10-25)
- Python bridge: safe-mode (allowlist/denylist) по подразбиране.
- Ruby/PHP bridges: таймаут, rlimits, stderr логове, опционално понижаване на привилегии.
- Smoke тестове + pytest/coverage; CI workflow (.github/workflows/ci.yml).
- Документация: SECURITY.md, BRIDGES.md, RELEASE.md.
