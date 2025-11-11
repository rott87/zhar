# Changelog

Всички значими промени в проекта ЖАР са документирани тук.

## [2.2.10] - 2025-11-11

### 🔮 Метапрограмиране и вътрешни функции

#### Рефлексия и компилаторно API

- **`тип(стойност)`** - Връща типа на стойността като низ
  - Мапира Rust типове към български имена
  - Пример: `печат(тип(5))` → `"цяло"`
  - Пример: `печат(тип("здравей"))` → `"низ"`

- **`функция_име(функция)`** - Връща името на функция като низ
  - Пример: `печат(функция_име(печат))` → `"печат"`

- **`модули()`** - Връща списък с имена на наличните модули
  - Пример: `печат(модули())` → `["core", "io", "math", "net", "text", "crypto", "data", "system", "async", "json", "fs", "ai"]`

- **`тип_инфо(стойност)`** - Връща подробна информация за тип
  - `име` - Име на типа
  - `размер` - Размер в байтове
  - `тип_id` - Уникален идентификатор на типа

- **`функции_в_модул(име)`** - Връща списък с функции в модул
  - Пример: `печат(функции_в_модул("core"))` → `["време", "тип", "ВЯРНО", "НЕВЯРНО", ...]`

- **`типове_в_модул(име)`** - Връща списък с типове в модул
  - Пример: `печат(типове_в_модул("core"))` → `["Точка", "Резултат", "Опция", ...]`

- **`версия_модул(име)`** - Връща версия на модул
  - Пример: `печат(версия_модул("core"))` → `"1.0.0"`

- **`модул_съществува(име)`** - Проверява дали модул съществува
  - Пример: `ако модул_съществува("core") { ... }`

#### Имплементация
- `std/core/рефлексия.rs` - Рефлексия и компилаторно API
- Интегрирано в `core::основен` модула
- Стабилни API подписи с документация
- Примери в документацията за всяка функция

#### Модули
- `core::рефлексия` - Рефлексия и компилаторно API
- Реекспортирано в `core` модула

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.9` → `2.2.10`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`
  - `rust_core/pyproject.toml`

## [2.2.9] - 2025-11-11

### 📚 Разширена типова библиотека

#### Нови типове за обектна и функционална парадигма

- **`Точка`** - Структура за 2D координати
  - `x: f64`, `y: f64` - Координати
  - `нова(x, y)` - Създава нова точка
  - `разстояние_до(друга)` - Връща разстоянието до друга точка
  - `разстояние_до_начало()` - Връща разстоянието до началото

- **`Резултат[Т, Г]`** - Алгебричен тип за успех или грешка
  - `Добре(Т)` - Успешен резултат
  - `Грешка(Г)` - Грешка
  - Методи: `unwrap()`, `unwrap_or()`, `unwrap_or_else()`, `map()`, `map_err()`
  - Методи: `е_добре()`, `е_грешка()`

- **`Вектор[Т]`** - Generic вектор тип (динамичен масив)
  - Тип alias за `Vec<T>`
  - Поддържа всички стандартни операции на Vec

- **`Множество[Т]`** - Generic множество тип (уникални елементи)
  - Тип alias за `HashSet<T>`
  - Автоматично премахва дубликати

- **`Канал[Т]`** - Канал за комуникация между нишки
  - `нов()` - Създава нов канал (връща изпращач и получател)
  - `Изпращач<T>` - За изпращане на стойности
    - `изпрати(стойност)` - Изпраща стойност
    - `клонирай()` - Клонира изпращача
  - `Получател<T>` - За получаване на стойности
    - `получи()` - Получава стойност (блокиращо)
    - `получи_неблокиращо()` - Получава стойност (неблокиращо)

#### Имплементация
- Всички типове са имплементирани в `std/core/типове.rs`
- `Канал` е реекспортиран в `std/async/канал.rs`
- Стабилни API подписи с документация
- Примери в документацията за всеки тип

#### Модули
- `core::типове` - Разширена типова библиотека
- `async::канал` - Канал за асинхронна комуникация

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.8` → `2.2.9`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`
  - `rust_core/pyproject.toml`

## [2.2.8] - 2025-11-11

### 🚀 Функционално разширяване - Модули от първо ниво

#### Основен модул (core)
- **`време()`** - Връща текущото време в милисекунди от epoch
- **`тип()`** - Връща типа на стойността като низ
- **`ВЯРНО`/`НЕВЯРНО`** - Булеви константи
- **`Резултат<T, E>`** - Резултат тип (успех или грешка)
- **`Опция<T>`** - Опция тип (стойност или нищо)

#### Низ модул (text)
- **`дължина()`** - Връща дължината на низа
- **`замени()`** - Заменя всички срещания на подниз
- **`съвпадение()`** - Проверява дали низ съвпада с pattern
- **`раздели()`** - Разделя низ по разделител
- **`обединение()`** - Обединява низове с разделител

#### Числа модул (math)
- **`sqrt()`** - Квадратен корен
- **`pow()`** - Степенуване
- **`round()`** - Закръгляване
- **`ПИ`/`Е`** - Математически константи
- **`Вектор`** - Вектор тип (2D/3D)
- **`Матрица`** - Матрица тип с операции

#### IO модул
- **`прочети_файл()`** - Прочита файл и връща съдържанието
- **`запиши_файл()`** - Записва данни във файл
- **`вход()`** - Чете вход от конзолата
- **`изход()`** - Извежда данни на конзолата

#### Data модул
- **`филтрирай()`** - Филтрира масив по предикат
- **`мап()`** - Мапва масив чрез функция
- **`редуцирай()`** - Редуцира масив до една стойност
- **`подреди()`** - Подрежда масив
- **`уникални()`** - Връща уникални елементи
- **`Речник<K, V>`** - Речник тип
- **`Вектор<T>`** - Вектор тип (динамичен масив)

#### Crypto модул
- **`md5()`** - MD5 хеш (с `crypto` feature)
- **`sha256()`** - SHA256 хеш (с `crypto` feature)
- **`bcrypt()`** - Bcrypt хеш (с `crypto` feature)
- **`encode()`/`decode()`** - Base64 encode/decode
- **`sign()`/`verify()`** - Криптографски подпис (с `crypto` feature)

#### Net модул
- **`http_get()`** - HTTP GET заявка (с `net` feature)
- **`http_post()`** - HTTP POST заявка (с `net` feature)
- **`socket()`** - TCP сокет (с `net` feature)
- **`dns_resolve()`** - DNS резолюция (с `net` feature)

#### System модул
- **`env()`** - Връща променлива на средата
- **`os()`** - Връща информация за операционната система
- **`exec()`** - Изпълнява команда
- **`памет()`** - Връща използваната памет
- **`cpu()`** - Връща използването на CPU
- **`време()`** - Връща текущото време

#### AI модул
- **`зареди_модел()`** - Зарежда ML модел (с `ai` feature)
- **`предскажи()`** - Прави предсказание с модел (с `ai` feature)
- **`анализирай_текст()`** - Анализира текст (с `ai` feature)

#### JSON модул
- **`чети()`** - Чете JSON низ
- **`пиши()`** - Записва данни като JSON
- **`toml_чети()`** - Чете TOML низ

#### Имплементация
- Всички модули са имплементирани като Rust модули
- Feature flags за опционални зависимости (`net`, `crypto`, `ai`)
- Стабилни API подписи с документация
- Примери в документацията за всяка функция

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.7` → `2.2.8`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`
  - `rust_core/pyproject.toml`

## [2.2.7] - 2025-11-11

### 📦 Версиониране и стабилност

#### Семантично версиониране
- **Semantic Versioning**: Въведено SemVer за стандартната библиотека
  - `zhar_std_core`: `0.2.0` - Минимален core за embedded/VM
  - `zhar_stdlib`: `1.0.0` - Главен модул
  - Други crates: `1.0.0` - Следват workspace версия

#### Feature Flags
- **Feature flags за специфични части**:
  ```toml
  [features]
  default = []
  net = ["tokio"]           # Мрежови операции
  crypto = ["ring"]        # Криптография
  ai = ["onnxruntime"]     # Машинно обучение
  full = ["net", "crypto", "ai"]  # Всички features
  ```

- **Feature flags по crate**:
  - `zhar_std_net`: `net` feature (tokio)
  - `zhar_std_crypto`: `crypto` feature (ring)
  - `zhar_std_ai`: `ai` feature (onnxruntime)
  - `zhar_stdlib`: `net`, `crypto`, `ai`, `full` features

#### Минимален Core (`std-core`)
- **Отделен crate**: `zhar_std_core` за embedded/VM
  - Няма зависимости - минимален за embedded системи
  - Само основни типове (`нищо`, `булев`, `цяло`, `реално`, `низ`)
  - Базови операции (аритметика без външни библиотеки)
  - Версия: `0.2.0`

- **Файлове**:
  - `std/std-core/Cargo.toml` - Конфигурация
  - `std/std-core/lib.rs` - Главен модул
  - `std/std-core/типове.rs` - Основни типове
  - `std/std-core/операции.rs` - Базови операции

#### Стабилност на API
- **Стабилни подписи**: Всички публични функции имат стабилен подпис
- **Документация за съвместимост**: Ясно посочена версия на API
- **Deprecation policy**: Минимум 2 версии преди премахване

- **Пример**:
  ```rust
  /// Събира две числа
  ///
  /// # Стабилност
  /// Стабилен API v0.2.0
  pub fn събери(a: &Стойност, b: &Стойност) -> Option<Стойност>
  ```

#### Документация
- `std/VERSIONING.md` - Пълна документация за версиониране и стабилност
  - Семантично версиониране
  - Feature flags
  - Минимален core
  - Стабилност на API
  - Версионна политика
  - Best practices

#### Workspace обновяване
- `std/Cargo.toml`: Версия `1.0.0` (семантично версиониране)
- Добавени workspace dependencies: `tokio`, `ring`, `onnxruntime` (optional)
- Добавен `std-core` в workspace members

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.6` → `2.2.7`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`
  - `rust_core/pyproject.toml`

## [2.2.6] - 2025-11-11

### 🔌 Стабилен FFI ABI интерфейс между runtime и std

#### FFI интерфейс
- **C ABI интерфейс**: Стабилен Foreign Function Interface за комуникация между runtime и std
  - `std/ffi/zhar_std_ffi.h` - C header файл с ABI дефиниции
  - Cross-language compatibility (Python, Rust, C++, Go)
  - Type-safe интерфейс за работа със стойности
  - Memory management чрез callback функции
  - Error handling с ясни резултати

#### Основни компоненти
- **Runtime контекст**: `zhar_runtime_context_t` за управление на runtime
  - `zhar_runtime_create()` - Създава runtime контекст
  - `zhar_runtime_destroy()` - Унищожава runtime контекст
  - `zhar_runtime_set_std_path()` - Задава път към std

- **Модули**: `zhar_std_module_t` за работа със стандартни модули
  - `zhar_std_load_module()` - Зарежда модул
  - `zhar_std_unload_module()` - Освобождава модул
  - `zhar_std_module_get_export()` - Взима експорт по име
  - `zhar_std_module_get_all_exports()` - Взима всички експорти

- **Функции**: Извикване на функции от модули
  - `zhar_std_call_function()` - Извиква функция с аргументи

- **Стойности**: Типобезопасни стойности
  - `zhar_value_t` - Универсална стойност
  - `zhar_value_type_t` - Типове (NULL, BOOL, INT, FLOAT, STRING, LIST, DICT, FUNCTION, OBJECT)
  - Helper функции за създаване на стойности

- **Грешки**: Управление на грешки
  - `zhar_result_t` - Резултати (OK, ERROR, NOT_FOUND, TYPE_ERROR, MEMORY_ERROR)
  - `zhar_get_last_error()` - Връща последното съобщение за грешка
  - `zhar_clear_error()` - Изчиства последната грешка

#### Rust bindings
- `std/ffi/rust_bindings.rs` - Safe Rust wrapper за FFI интерфейса
  - `RuntimeContextWrapper` - Safe wrapper за runtime контекст
  - `StdModuleWrapper` - Safe wrapper за модули
  - Helper функции за създаване на стойности
  - Automatic memory management (Drop trait)

#### Документация
- `std/ffi/README.md` - Пълна документация за FFI интерфейса
  - API референция
  - Примери за използване (C, Rust, Python)
  - Описание на типове и функции
  - Memory management guidelines

#### Версия
- FFI версия: `2.2.6` (0x020206)
- `zhar_std_ffi_get_version()` - Връща версия на FFI интерфейса

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.5` → `2.2.6`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`
  - `rust_core/pyproject.toml`
  - `std/Cargo.toml` (workspace)

## [2.2.5] - 2025-11-11

### 🏗️ Rust Workspace за стандартната библиотека

#### Workspace структура
- **Rust workspace**: Стандартната библиотека е организирана като Rust workspace
  - Всеки слой е отделен Rust crate с `Cargo.toml`
  - Главен модул `stdlib` реекспортира всички слоеве
  - Workspace root в `std/Cargo.toml`

#### Crates
- `zhar_std_core` - Фундамент (типове, грешки, време, низове)
- `zhar_std_io` - Вход/Изход (файлове, потоци, буфери)
- `zhar_std_math` - Математика (аритметика, вектори, статистика)
- `zhar_std_net` - Мрежа (TCP/UDP/HTTP, DNS, сокети)
- `zhar_std_text` - Текст (Unicode, шаблони, regex, формат)
- `zhar_std_crypto` - Криптография (хешове, криптография)
- `zhar_std_data` - Данни (колекции, масиви, множества, речници)
- `zhar_std_system` - Системни (OS достъп, процеси, нишки)
- `zhar_std_async` - Асинхронност (актьори, канали, таймери)
- `zhar_std_json` - Сериализация (JSON/TOML/YAML)
- `zhar_std_fs` - Файлова система (пътища, директории)
- `zhar_std_ai` - Машинно обучение (ML, inference)
- `zhar_stdlib` - Главен модул (реекспортира всички)

#### Главен модул (stdlib)
```rust
pub mod core;
pub mod io;
pub mod math;
pub mod net;
pub mod text;
pub mod crypto;
pub mod data;
pub mod system;
pub mod async;
pub mod json;
pub mod fs;
pub mod ai;
```

#### Документация
- `std/README_RUST.md` - Документация за Rust workspace структурата
- `std/Cargo.toml` - Workspace конфигурация
- Всеки crate има `lib.rs` с модулна структура

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.4` → `2.2.5`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`
  - `rust_core/pyproject.toml`
  - `std/Cargo.toml` (workspace)

## [2.2.4] - 2025-11-11

### 🎯 LSP/IDE интеграция

#### Syntax Tokens и Diagnostics
- **LSP/IDE слой**: Пълна интеграция с Language Server Protocol
  - `textDocument/semanticTokens` endpoint за syntax highlighting
  - `textDocument/publishDiagnostics` endpoint за грешки на български
  - Реално време актуализация при промени в документите
  - Интеграция с Python парсера чрез bridge скрипт

#### Ново в LSP
- `lsp/src/diagnostics.rs` - Handler за български diagnostics
- `lsp/src/semantic_tokens.rs` - Handler за syntax tokens
- `lsp/src/parser_bridge.rs` - Bridge към Python парсера
- `lsp/scripts/parse_for_lsp.py` - Python скрипт за парсиране
- `docs/LSP_INTEGRATION.md` - Пълна документация

### 🏗️ Реорганизация на стандартната библиотека

#### Разделяне по слоеве
- **Нова структура по логически слоеве**:
  - `core/` - Фундамент (типове, грешки, време, низове)
  - `io/` - Файлове, потоци, буфери, мрежа
  - `math/` - Аритметика, вектори, статистика
  - `system/` - OS достъп, процеси, нишки
  - `net/` - TCP/UDP/HTTP, DNS, сокети
  - `async/` - Актьори, канали, таймери
  - `data/` - Колекции, масиви, множества, речници (от `collections/`)
  - `text/` - Unicode, шаблони, regex, формат (от `strings/`)
  - `crypto/` - Хешове, криптография
  - `json/` - Сериализация (JSON/TOML/YAML) (от `io/serialization.zhar`)
  - `fs/` - Файлови системи, пътища, директории (нов)
  - `ai/` - Машинно обучение (от `ml/`)

#### Миграции
- `collections/` → `data/`
- `strings/` → `text/`
- `errors/` → `core/`
- `time/` → `core/`
- `ml/` → `ai/`
- `io/serialization.zhar` → `json/`

#### Нови модули
- `std/core/типове.zhar` - Типови операции
- `std/core/грешки.zhar` - Обработка на грешки
- `std/core/време.zhar` - Време и дата
- `std/core/низове.zhar` - Базови низови операции
- `std/data/масиви.zhar` - Операции с масиви
- `std/text/unicode.zhar` - Unicode операции
- `std/text/шаблони.zhar` - Текстови шаблони
- `std/json/json.zhar` - JSON сериализация
- `std/json/toml.zhar` - TOML сериализация
- `std/json/yaml.zhar` - YAML сериализация
- `std/fs/пътища.zhar` - Работа с пътища
- `std/fs/директории.zhar` - Работа с директории
- `std/fs/файлова_система.zhar` - Файлова система
- `std/net/dns.zhar` - DNS резолюция
- `std/system/нишки.zhar` - Многопоточност

#### Документация
- `std/LAYERS.md` - Пълна документация на слоевете
- Обновен `std/README.md` с новата структура

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.3` → `2.2.4`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`
  - `rust_core/pyproject.toml`

## [2.2.3] - 2025-11-11

### 🐛 Bug Fixes - Поправка на български код

#### Критична поправка на ключова дума
- **Поправена грешка**: Заменени всички случаи на `възвръща` с правилната ключова дума `връщай`
  - Поправени файлове:
    - `examples/игра_змия.zhar` (9 случая)
    - `examples/математика.zhar` (8 случая)
    - `examples/уеб_приложение.zhar` (8 случая)
    - `examples/README.zhar` (4 случая)
    - `docs/документация.zhar` (16 случая)
  - `възвръща` не е разпозната ключова дума в ЖАР
  - Правилната ключова дума е `връщай` (token: `KW_RETURN`)

#### Поправка на bg_interpreter.py
- **Поправени ключови думи**: Обновен `core/bg_interpreter.py` да използва правилните ключови думи
  - `"Върни"` → `"връщай"` (правилна ключова дума)
  - Всички ключови думи са с малки букви (съответстват на `keywords.yaml`)
  - Ключовите думи сега съответстват на официалната дефиниция в `data/keywords.yaml`

### 📝 Версия
- Обновена версия на всички компоненти: `2.2.2` → `2.2.3`
  - `pyproject.toml`
  - `rust_core/Cargo.toml`
  - `lsp/Cargo.toml`
  - `zhar.toml`
  - `rust_core/cbindgen.toml`

## [2.1.1] - 2025-11-11

### 🧪 Comprehensive Examples Testing

#### Test Infrastructure
- **Comprehensive test runner**: `scripts/test_all_examples_comprehensive.py`
  - Тества всички .zhar файлове в `examples/`
  - Изключва backup и autofix файлове
  - Измерва време за изпълнение
  - Статистика по директории
  - Цветен output за лесно четене
- **Test report generator**: `scripts/test_examples_report.py`
  - Генерира markdown отчет от тест резултати
  - Анализ по директории
  - Статистика и метрики
- **Examples test report**: `EXAMPLES_TEST_REPORT.md`
  - Обща статистика: 29/121 успешни (24.0%)
  - Детайлен анализ на причините за провал
  - Препоръки за подобрения

#### Резултати от тестването
- **Успешни категории:**
  - `basic/`: 14/24 (58.3%) - най-добър резултат
  - `calculators/`: 2/3 (66.7%)
  - `legacy_1_8/`: 2/3 (66.7%)
- **Проблемни категории:**
  - `1.9 примери`: 0% (изискват `импортирай` и ООП)
  - `bridges/`: 0% (изискват специфични зависимости)
- **Основни причини за провал:**
  - Неподдържан `импортирай` statement (~40 файла)
  - Неподдържани синтактични конструкции (~30 файла)
  - Bridge зависимости (~15 файла)

### 🔧 Golden Tests за EBNF Coverage

#### EBNF Coverage Tests
- **Създаден**: `tests/golden/ebnf_coverage.py`
  - Тества всеки синтактичен елемент от EBNF граматиката
  - Валидира tokenization и parsing за всички production rules
  - Генерира JSON отчет с резултати
  - Минимално покритие: 80%

#### Покрити EBNF елементи
- Literals: numbers, strings, booleans, null
- Declarations: `нека`, `константа`
- Assignments
- Expressions: arithmetic, comparison, equality, logical, unary
- Statements: `ако`, `докато`, `за`, `функция`, `връщай`, `печат`, `импортирай`
- Complex: nested if, function calls, lists, dicts

### 📝 Версия обновена
- `pyproject.toml`: 2.1.0 → 2.1.1

## [2.1.0] - В процес

### 📋 Синхронизация на граматика и изисквания

#### Референция на граматика
- **Замразена EBNF граматика**: `docs/grammar/grammar.ebnf` е маркирана като референтна версия v1.0
- **CHANGELOG обновен**: Добавена ревизия за замразяване на граматиката
- **Статус**: Референция версия за осигуряване на съвместимост между имплементациите

#### Референция на токени и ключови думи
- **Създадена таблица на лексемите**: `docs/grammar/TOKENS_REFERENCE.md`
- **Извлечени от Python прототипа**: Пълна таблица на всички ключови думи, оператори и символи
- **1:1 съвпадение**: Документирани всички варианти на ключови думи (напр. `ако`/`когато`/`щом` → `KW_IF`)
- **Източници**: `core/lexer.py`, `core/parser.py`
- **Версия**: Референция v1.0

#### Бележки
- Референцията на токените включва всички алтернативни варианти на български ключови думи
- Документирани са операторите, символите и литералите
- Добавени са бележки за съвместимост между Python прототип и C++ имплементация

## [2.1.0] - В процес

### 🔥 Нови ЖАР C++ Backend Integration 

#### ЖАР-specific функции
- **ZharProcessNumberArray**: Оптимизирано процесиране на ЖАР числа с automatic float/int detection
- **ZharStringOperations**: Bulgarian string operations с пълна UTF-8 кирилица поддръжка
- **ZharListAcceleration**: Memory-aligned ЖАР list операции за VM efficiency  
- **ZharVMOpcodeAccel**: Hardware acceleration за ЖАР VM opcodes (ADD, SUB, MUL, DIV)

#### Performance и Profiling
- **ZharProfiler**: Context manager за performance measurement на ЖАР операции
- **ZharGetPerfStats**: Detailed performance metrics с millisecond precision
- **OpenMP parallelization**: Multi-threading оптимизации за arrays и математика
- **VM Memory Integration**: GC cycle awareness и dynamic thread adjustment

#### Python FFI Integration
- **initialize_zhar_backend()**: Unified initialization за C++ backend
- **Automatic fallback**: Безпроблемна съвместимост с Python implementations
- **Error handling**: Production-ready error propagation със ZharStatus codes
- **Memory management**: RAII principles с safe ctypes integration

#### Benchmarks
- **Number processing**: ~17ms за 1000x1000 arrays (OpenMP parallel)
- **String operations**: <1ms за Bulgarian text processing
- **VM opcodes**: Hardware acceleration активен
- **Memory alignment**: 32-byte SIMD readiness

### 🏗️ Проектна организация и стабилизация
- **Подредена файлова структура**: организирани временни файлове в `temp/` директория
- **Архивирана документация**: стара документация преместена в `archive/old_docs/`
- **Обновена .gitignore**: подобрена организация за temporary и archive файлове
- **Навигационна документация**: централизиран `docs/README.md` с пътеводител

### В процес
- LSP сървър за IDE интеграция
- Пълна типова проверка с извод
- JIT компилация
- ZPM регистър

---

## [2.0.0] - 2025-11-05

### 🎯 Стабилизирано С++ ядро и платформа за достъпност

#### Добавени функционалности
- **RAII C++ Backend**: Производствено готово математическо ядро с модерно управление на паметта
- **15-минутен tutorial**: Пълна система за обучение на начинаещи с интерактивни примери
- **Web интерпретатор**: Flask-базирана платформа за програмиране в браузъра
- **Организирана документация**: Структурирана docs/ йерархия с правилна категоризация

#### Технически детайли
- **C++ RAII архитектура** в `core/native/cpp/`:
  - Template-базирани memory pools с автоматично освобождаване
  - Thread-safe операции с SIMD оптимизации
  - Cross-platform CMake build система
  - Production-ready API дефиниции
- **Tutorial система** в `docs/tutorials/` и `examples/tutorial/`:
  - Стъпка-по-стъпка ръководство за 15 минути
  - 6 интерактивни .zhar примера за практикуване
  - Прогресивно усложняване от променливи до функции
- **Web платформа** в `web/`:
  - Модерен responsive UI с real-time изпълнение
  - Flask backend с пълна ЖАР интеграция
  - Docker deployment готовност

#### Файлове
- `core/native/cpp/` - стабилизирано C++ ядро
- `docs/tutorials/ПЪРВИ_СТЪПКИ.md` - комплексен tutorial
- `web/index.html`, `web/server.py` - web интерпретатор
- `docs/README.md` - навигационен хъб

**🚀 ЖАР сега има стабилна техническа основа и пълна достъпност за потребители!**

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
