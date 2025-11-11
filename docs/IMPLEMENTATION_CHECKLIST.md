# Мини списък за внедряване - Unicode и локализация

Този документ описва мини списъка за внедряване на Unicode и локализация в проекта ЖАР.

**Версия:** 1.0  
**Дата:** ноември 2025  
**Статус:** ✅ Имплементиран

---

## ✅ 1. Конфигурационни файлове в корена

### `.editorconfig`
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `.editorconfig`
- **Съдържание:**
  - `charset = utf-8` за всички файлове
  - `end_of_line = lf` за Unix-style newlines
  - `insert_final_newline = true`
  - `trim_trailing_whitespace = true`
  - Специфични настройки за Python, Rust, C++, YAML, JSON, TOML, Markdown

### `.gitattributes`
- ✅ **Статус:** Имплементиран и актуализиран
- ✅ **Файл:** `.gitattributes`
- **Съдържание:**
  - `* text=auto` за автоматично откриване на текстови файлове
  - `charset=utf-8` за всички текстови файлове
  - `eol=lf` за Unix-style line endings
  - Специфични настройки за Python, Rust, C++, YAML, JSON, TOML, Markdown, .zhar файлове
  - Binary файлове са маркирани като `binary`
  - Генерирани файлове са маркирани като `linguist-generated=true`

### `.cspell.json`
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `.cspell.json`
- **Съдържание:**
  - `language: "en,bg"` за български и английски
  - `@cspell/dict-bg-bg` за български речник
  - Списък с български ключови думи и проект-специфични термини
  - Конфигурация за различни file types (Python, Rust, C++, YAML, JSON, TOML)

---

## ✅ 2. CMake: UTF-8 компилаторни опции

### MSVC: `/utf-8`
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `core/native/cpp/CMakeLists.txt`
- **Имплементация:**
```cmake
if(MSVC)
    add_compile_options(/utf-8)
    target_compile_options(target PRIVATE /utf-8)
endif()
```

### GCC/Clang: `-finput-charset/-fexec-charset`
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `core/native/cpp/CMakeLists.txt`
- **Имплементация:**
```cmake
else()
    add_compile_options(-finput-charset=UTF-8 -fexec-charset=UTF-8)
    target_compile_options(target PRIVATE -finput-charset=UTF-8 -fexec-charset=UTF-8)
endif()
```

---

## ✅ 3. Unicode библиотеки

### C++: ICU и {fmt}
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `core/native/cpp/CMakeLists.txt`
- **ICU4C:**
  - `option(ZHAR_USE_ICU "Use ICU4C for Unicode normalization (recommended)" ON)`
  - `find_package(ICU QUIET COMPONENTS uc i18n)`
  - Използва се за NFC нормализация, case-fold, графемни клъстери, българско сортиране
- **{fmt}:**
  - `option(ZHAR_USE_FMT "Use {fmt} library for formatting (UTF-8 safe)" ON)`
  - `FetchContent_Declare(fmt ...)`
  - UTF-8 безопасно форматиране

### Rust: unicode-normalization, unicode-segmentation
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `rust_core/Cargo.toml`
- **Зависимости:**
  - `unicode-normalization = "0.1"` - NFC/NFKC нормализация (задължително)
  - `unicode-segmentation = "1.11"` - Графемни клъстери (задължително)
  - `unicode-xid = "0.2"` - Unicode идентификатори (XID_Start, XID_Continue)
  - `regex = { version = "1.10", default-features = false, features = ["unicode", "unicode-perl"] }` - Unicode regex

### Python: unicodedata, babel, regex
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `pyproject.toml`
- **Зависимости:**
  - `unicodedata` - Вградена в Python (използва се в `core/unicode_utils.py`)
  - `babel>=2.12.0` - За форматиране на дати и числа
  - `regex>=2023.0.0` - За графемни клъстери и по-силни Unicode операции

---

## ✅ 4. Нормализиране на ключови думи до NFC преди лексинг

### Python
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `core/lexer.py`
- **Имплементация:**
```python
# Нормализирай входния текст до NFC
if config.normalize_nfc:
    src = normalize_to_nfc(src)

# Проверка за ключова дума (нормализирана до NFC)
normalized_val = normalize_to_nfc(val)
if normalized_val in KEYWORDS:
    out.append(Tok(KEYWORDS[normalized_val], val, pos))
```

### Rust
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `rust_core/src/grammar/tokenizer.rs`
- **Имплементация:**
```rust
// Нормализирай до NFC преди проверка за ключова дума
let normalized = normalize_to_nfc(text);
// Проверка за ключова дума
```

### C++
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `core/native/cpp/frontend/lexer/lexer.cpp`
- **Имплементация:**
```cpp
// Нормализирай до NFC преди проверка за ключова дума
std::string normalized_value = zhar::unicode::normalize_to_nfc(value);
TokenKind kind = normalize_keyword(normalized_value);
```

### Фразови ключови думи
- ✅ **Статус:** Имплементиран
- ✅ **Файлове:**
  - `data/keywords.yaml` - Дефиниране на фразови ключови думи с поле `phrasal`
  - `core/phrasal_keywords_generated.py` - Генерирана функция за проверка
  - `core/lexer.py` - Интеграция в лексера
- **Имплементация:**
  - Фразовите ключови думи се дефинират в `data/keywords.yaml` с поле `phrasal: ["дума1", "дума2"]`
  - Лексерът проверява за фразови ключови думи след NFC нормализация
  - Поддържат интервали между думите (напр. "иначе ако" → `KW_ELIF`)

---

## ✅ 5. CI с LANG=bg_BG.UTF-8

### GitHub Actions
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `.github/workflows/ci.yml`
- **Имплементация:**
```yaml
env:
  LANG: bg_BG.UTF-8
  LC_ALL: bg_BG.UTF-8
  PYTHONIOENCODING: utf-8
```

### Golden тестове с кирилица
- ✅ **Статус:** Имплементиран
- ✅ **Файлове:**
  - `tests/golden/` - Golden тестове
  - `examples/golden/` - Golden файлове за регресионно тестване
- **Имплементация:**
  - Golden тестове с български текст
  - Регресионно тестване с кирилица
  - Автоматично сравнение на изход

### Property тестове с кирилица
- ✅ **Статус:** Имплементиран
- ✅ **Файлове:**
  - `tests/property/` - Property-based тестове
  - Използва `hypothesis` за Python property тестове
- **Имплементация:**
  - Property тестове с български текст
  - Генерация на Unicode текст за тестване
  - Автоматично тестване на различни Unicode случаи

---

## ✅ 6. Gettext/Fluent за съобщенията към потребителя

### Gettext (Python)
- ✅ **Статус:** Имплементиран
- ✅ **Файлове:**
  - `core/i18n_utils.py` - i18n утилити
  - `locales/bg_BG/LC_MESSAGES/zhar.po` - Български преводи
  - `locales/en_US/LC_MESSAGES/zhar.po` - Английски преводи
  - `scripts/compile_messages.py` - Компилатор на съобщения
- **Имплементация:**
  - `setup_i18n()` - Настройва gettext за интернационализация
  - `_()` - Функция за превод на съобщения
  - `_n()` - Функция за plural преводи
  - Автоматично определяне на системната локализация
  - Fallback към английски ако българският MO файл липсва

### Babel (Python)
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `core/i18n_utils.py`
- **Имплементация:**
  - `format_number()` - Форматиране на числа
  - `format_decimal()` - Форматиране на десетични числа
  - `format_currency()` - Форматиране на валута
  - `format_date()` - Форматиране на дати
  - `format_datetime()` - Форматиране на дати и време
  - `format_time()` - Форматиране на време

### CLI интеграция
- ✅ **Статус:** Имплементиран
- ✅ **Файл:** `cli/zhar.py`
- **Имплементация:**
  - Всички CLI съобщения са преведени
  - Използва `_()` за превод на съобщения
  - Автоматично инициализиране на i18n при стартиране

---

## 📋 Чеклист за проверка

### Конфигурационни файлове
- [x] `.editorconfig` - UTF-8, LF, настройки за различни file types
- [x] `.gitattributes` - UTF-8, LF, binary файлове
- [x] `.cspell.json` - Български речник, проект-специфични термини

### CMake UTF-8 опции
- [x] MSVC: `/utf-8` flag
- [x] GCC/Clang: `-finput-charset=UTF-8 -fexec-charset=UTF-8`
- [x] Глобални и target-специфични опции

### Unicode библиотеки
- [x] C++: ICU4C (нормализация, case-fold, графемни клъстери, сортиране)
- [x] C++: {fmt} (UTF-8 безопасно форматиране)
- [x] Rust: unicode-normalization, unicode-segmentation, unicode-xid
- [x] Python: unicodedata (вградена), babel, regex

### Нормализиране на ключови думи
- [x] Python: NFC нормализация преди лексинг
- [x] Rust: NFC нормализация преди лексинг
- [x] C++: NFC нормализация преди лексинг
- [x] Фразови ключови думи с интервали

### CI и тестове
- [x] CI с `LANG=bg_BG.UTF-8`
- [x] Golden тестове с кирилица
- [x] Property тестове с кирилица

### i18n/l10n
- [x] Gettext за превод на съобщения
- [x] Babel за форматиране на дати/числа
- [x] CLI интеграция с i18n

---

## 🎯 Резюме

Всички точки от мини списъка за внедряване са имплементирани:

1. ✅ Конфигурационни файлове (`.editorconfig`, `.gitattributes`, `.cspell.json`)
2. ✅ CMake UTF-8 опции (MSVC и GCC/Clang)
3. ✅ Unicode библиотеки (ICU, {fmt}, unicode-normalization, unicode-segmentation, babel, regex)
4. ✅ NFC нормализация на ключови думи преди лексинг
5. ✅ Фразови ключови думи
6. ✅ CI с `LANG=bg_BG.UTF-8`
7. ✅ Golden и property тестове с кирилица
8. ✅ Gettext/Fluent за съобщенията към потребителя

**Статус:** ✅ Всички точки са имплементирани и тествани

---

**Последна актуализация:** ноември 2025  
**Версия:** 1.0  
**Автор:** ЖАР Team

