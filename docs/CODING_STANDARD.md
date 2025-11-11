# Базов стандарт за кодиране - ЖАР

## Преглед

Този документ описва базовия стандарт за кодиране, който важи за всички езици в проекта ЖАР (Python, Rust, C++). Стандартът гарантира консистентност, правилна Unicode поддръжка и локализация.

**Версия:** 2.0  
**Дата:** ноември 2025  
**Статус:** ✅ Имплементиран

---

## 1. Кодиране навсякъде: UTF-8, NFC

### Правило
- **Всички файлове се кодират в UTF-8**
- **Всички входни данни и ключови думи се нормализират до NFC (Canonical Composition)**

### Имплементация

#### Python
```python
from core.unicode_utils import normalize_to_nfc

# Нормализирай вход до NFC
text = normalize_to_nfc(user_input)

# Ключови думи се нормализират автоматично в лексера
from core.lexer import lex
tokens = lex(source_code)  # Автоматична NFC нормализация
```

#### Rust
```rust
use unicode_normalization::UnicodeNormalization;

// Нормализирай до NFC
let normalized: String = text.nfc().collect();
```

#### C++
```cpp
#include <unicode/unistr.h>
#include <unicode/normlzr.h>

// Нормализирай до NFC
UnicodeString text("...");
UnicodeString normalized;
Normalizer::normalize(text, UNORM_NFC, normalized);
```

### Валидация
- Всички входни данни се проверяват за валиден UTF-8
- Ключови думи се нормализират преди сравнение
- Файлови пътища се обработват като UTF-8 strings

---

## 2. Източник на истина за ключовите думи

### Правило
- **Един централизиран файл** (`data/keywords.yaml`) е източникът на истина
- **Генерирани таблици** за Python, Rust и C++ лексери

### Структура
```yaml
keywords:
  - keyword: "ако"
    token: "KW_IF"
    category: "control"
    alternatives: ["когато", "щом"]
  - keyword: "иначе_ако"
    token: "KW_ELIF"
    category: "control"
    phrasal: ["иначе", "ако"]  # Фразова ключова дума с интервал
```

### Генериране
```bash
# Генерирай таблици за всички лексери
python scripts/generate_keywords.py
```

Това генерира:
- `core/keywords_generated.py` - Python dictionary
- `core/phrasal_keywords_generated.py` - Python фразови ключови думи
- `rust_core/src/keywords_generated.rs` - Rust HashMap
- `core/native/cpp/keywords_generated.cpp` - C++ функции

### Употреба
```python
# Python - автоматично заредени от лексера
from core.lexer import lex
tokens = lex("ако условие тогава печат 'да' край")
```

---

## 3. Десетичен разделител

### Правило
- **Вътрешно приема само точка (`.`)**
- **Опционална поддръжка на запетая (`,`) чрез флаг**

### Конфигурация
```python
from core.lexer import LexerConfig, lex

# По подразбиране: само точка
config = LexerConfig()
tokens = lex("нека x = 3.14", config)

# Опционално: поддръжка на запетая
config = LexerConfig(allow_comma_decimal=True)
tokens = lex("нека x = 3,14", config)  # Автоматично конвертира до 3.14
```

### Вътрешна обработка
- Запетаята се конвертира автоматично до точка при токениране
- Вътрешно всички числа използват точка
- Конфигурацията е на ниво лексер (не на ниво парсър/VM)

---

## 4. Лексер/Идентификатори

### Правило
- **Не разчита на `isalpha/isalnum`** - използва собствени Unicode функции
- **Поддържа фразови ключови думи** с интервали след NFC нормализация

### Имплементация по език

#### Python
```python
from core.unicode_utils import is_unicode_letter, is_unicode_identifier_start

# Използва unicodedata.category() за Unicode категории
def is_unicode_letter(char: str) -> bool:
    cat = category(char)
    return cat in _UNICODE_LETTER_CATEGORIES

def is_unicode_identifier_start(char: str) -> bool:
    return char == '_' or is_unicode_letter(char)
```

**Файлове:**
- `core/unicode_utils.py` - Unicode функции
- `core/lexer.py` - Лексер с Unicode поддръжка
- `core/phrasal_keywords_generated.py` - Фразови ключови думи

#### Rust
```rust
use unicode_xid::UnicodeXID;

// Използва unicode-xid crate (XID_Start, XID_Continue)
pub fn is_unicode_identifier_start(ch: char) -> bool {
    ch == '_' || ch.is_xid_start()
}

pub fn is_unicode_identifier_continue(ch: char) -> bool {
    ch == '_' || ch.is_xid_continue()
}
```

**Файлове:**
- `rust_core/src/unicode_utils.rs` - Unicode функции
- `rust_core/src/grammar/tokenizer.rs` - Tokenizer с Unicode поддръжка
- `rust_core/Cargo.toml` - Unicode crates (unicode-xid, unicode-normalization)

#### C++
```cpp
#include <unicode/uchar.h>

// Използва ICU (u_isIDStart, u_isIDPart)
bool is_unicode_identifier_start(char32_t codepoint) {
    UChar32 uc = static_cast<UChar32>(codepoint);
    return u_isIDStart(uc) != 0 || uc == U'_';
}

bool is_unicode_identifier_continue(char32_t codepoint) {
    UChar32 uc = static_cast<UChar32>(codepoint);
    return u_isIDPart(uc) != 0;
}
```

**Файлове:**
- `core/native/cpp/unicode_utils.h` - Unicode функции
- `core/native/cpp/unicode_utils.cpp` - Имплементация (ICU/utfcpp)
- `core/native/cpp/frontend/lexer/lexer.cpp` - Лексер с Unicode поддръжка

### Фразови ключови думи

Фразовите ключови думи се дефинират в `data/keywords.yaml` с поле `phrasal`:

```yaml
- keyword: "иначе_ако"
  token: "KW_ELIF"
  phrasal: ["иначе", "ако"]  # Фразова ключова дума с интервал
```

**Примери:**
- `иначе ако` → `KW_ELIF`
- `край функция` → `KW_ENDFUNC`
- `край ако` → `KW_ENDIF`
- `край докато` → `KW_ENDWHILE`
- `край модул` → `KW_ENDMODULE`
- `със стъпка` → `KW_STEP`

**Обработка:**
1. Токенизира се изходният код до ID токени и whitespace
2. Проверява се дали последователни ID токени + whitespace формират фразова ключова дума
3. Всички думи се нормализират до NFC преди проверка
4. Фразовите ключови думи се комбинират в един токен

**Документация:** [docs/LEXER_IDENTIFIERS_IMPLEMENTATION.md](LEXER_IDENTIFIERS_IMPLEMENTATION.md)

---

## 5. Файлови пътища

### Правило
- **Пази и обработвай в UTF-8**
- **На Windows – използвай wide API/Path**

### Имплементация

#### Python
```python
from pathlib import Path

# Path обектите автоматично поддържат UTF-8
path = Path("път/до/файл.zhar")
content = path.read_text(encoding="utf-8")
```

#### Rust
```rust
use std::path::PathBuf;

// PathBuf поддържа UTF-8
let path = PathBuf::from("път/до/файл.zhar");
```

#### C++ (Windows)
```cpp
#ifdef _WIN32
#include <windows.h>
#include <string>

// Използвай wide API на Windows
std::wstring wide_path = L"път/до/файл.zhar";
HANDLE file = CreateFileW(wide_path.c_str(), ...);
#else
// На Linux/Mac използвай стандартни UTF-8 пътища
std::string path = "път/до/файл.zhar";
#endif
```

---

## 6. Конзола/терминал

### Правило
- **Гарантирай UTF-8 изход/вход**
- **Настройвай локализация преди използване**

### Имплементация

#### Python
```python
import sys

# Реконфигуриране на stdout/stderr/stdin за UTF-8 (Python 3.7+)
# Това гарантира правилно извеждане на Unicode текст, дори когато локала не е настроена правилно
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")
if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8")

# Или използвай утилитата от core.utf8_init
from core.utf8_init import ensure_utf8_io
ensure_utf8_io()

# За локализация (по желание)
import locale
try:
    locale.setlocale(locale.LC_ALL, 'bg_BG.UTF-8')
except locale.Error:
    # Fallback ако локалата не е налична
    pass
```

#### Rust
```rust
use std::io::{self, Write};

// Настрой UTF-8
let stdout = io::stdout();
let mut handle = stdout.lock();
writeln!(handle, "{}", "Български текст")?;
```

#### C++
```cpp
#include <locale>
#include <iostream>

// Настрой локализация
std::locale::global(std::locale("bg_BG.UTF-8"));
std::wcout.imbue(std::locale("bg_BG.UTF-8"));
```

---

## 7. Регекс/сегментация

### Правило
- **Използвай Unicode-осведомени библиотеки**
- **Правилна обработка на Unicode символи**

### Имплементация

#### Python
```python
import re

# Използвай re.UNICODE флаг (по подразбиране в Python 3)
pattern = re.compile(r'\w+', re.UNICODE)
matches = pattern.findall("български текст")
```

#### Rust
```rust
use regex::Regex;

// Използвай regex crate с unicode feature
let re = Regex::new(r"\w+")?;
let matches: Vec<&str> = re.find_iter("български текст").map(|m| m.as_str()).collect();
```

#### C++
```cpp
#include <regex>

// Използвай std::regex (поддържа Unicode в C++11+)
std::wregex pattern(L"\\w+");
std::wstring text = L"български текст";
std::wsregex_iterator iter(text.begin(), text.end(), pattern);
```

### Unicode категории
- **Идентификатори**: `Lu, Ll, Lt, Lm, Lo, Nl, _` (започва)
- **Продължение**: `Lu, Ll, Lt, Lm, Lo, Nl, Nd, Mn, Mc, Pc, _` (продължава)

---

## 8. CI: Българска локализация

### Правило
- **LANG=bg_BG.UTF-8**
- **Валидирай, че build/test минават под български locale**

### GitHub Actions
```yaml
- name: Set up Bulgarian locale
  run: |
    sudo apt-get update
    sudo apt-get install -y locales
    sudo locale-gen bg_BG.UTF-8

- name: Run tests
  env:
    LANG: bg_BG.UTF-8
    LC_ALL: bg_BG.UTF-8
    PYTHONIOENCODING: utf-8
  run: pytest tests/
```

### GitLab CI
```yaml
variables:
  LANG: bg_BG.UTF-8
  LC_ALL: bg_BG.UTF-8

before_script:
  - apt-get update -qq && apt-get install -y -qq locales
  - locale-gen bg_BG.UTF-8
  - export LANG=bg_BG.UTF-8
  - export LC_ALL=bg_BG.UTF-8
```

### Локална разработка
```bash
# Настрой локализация
export LANG=bg_BG.UTF-8
export LC_ALL=bg_BG.UTF-8
export PYTHONIOENCODING=utf-8

# Провери налични локализации
locale -a | grep bg_BG

# Генерирай локализация (ако липсва)
sudo locale-gen bg_BG.UTF-8
```

---

## 9. Rust Unicode стандарт

### Rust String и UTF-8

Rust `String` и `&str` са винаги валиден UTF-8. Няма нужда от специална обработка за UTF-8 кодиране.

### Unicode Crates

#### Задължителни crates
```toml
[dependencies]
# NFC/NFKC нормализация
unicode-normalization = "0.1"

# Графемни клъстери
unicode-segmentation = "1.11"

# Unicode идентификатори (XID_Start, XID_Continue)
# Не разчита на isalpha/isalnum
unicode-xid = "0.2"

# Regex (Unicode by default)
regex = { version = "1.10", default-features = false, features = ["unicode", "unicode-perl"] }
```

#### Опционални crates
```toml
[dependencies]
# PCRE2 поддръжка (алтернатива на regex)
pcre2 = { version = "0.2", optional = true }

# CLI аргументи (поддръжка на кирилица)
clap = { version = "4.5", features = ["derive", "unicode"], optional = true }
argh = { version = "0.1", optional = true }

# ICU поддръжка (Intl за Rust)
icu = { version = "1.5", optional = true, features = ["compiled_data"] }
icu_properties = { version = "1.5", optional = true }
icu_normalizer = { version = "1.5", optional = true }
```

### Unicode операции

#### NFC нормализация
```rust
use unicode_normalization::UnicodeNormalization;

let text = "ако";
let normalized: String = text.nfc().collect();
```

#### Unicode идентификатори
```rust
use unicode_xid::UnicodeXID;

// Проверка на идентификатори (не използва char::is_alphabetic())
assert!(ch.is_xid_start());
assert!(ch.is_xid_continue());
```

#### Графемни клъстери
```rust
use unicode_segmentation::UnicodeSegmentation;

let text = "ако";
let clusters: Vec<&str> = text.graphemes(true).collect();
```

**Документация:** [docs/RUST_UNICODE_STANDARD.md](RUST_UNICODE_STANDARD.md)

---

## 10. C++ Unicode стандарт

### C++20/23 и UTF-8

#### Компилаторни опции
```cmake
# C++20 стандарт
set(CMAKE_CXX_STANDARD 20)
target_compile_features(target PUBLIC cxx_std_20)

# UTF-8 компилаторни опции
if(MSVC)
    target_compile_options(target PRIVATE /utf-8)
else()
    target_compile_options(target PRIVATE -finput-charset=UTF-8 -fexec-charset=UTF-8)
endif()
```

### Unicode библиотеки

#### ICU4C (препоръчително)
```cmake
find_package(ICU REQUIRED COMPONENTS uc i18n)
target_link_libraries(target PUBLIC ICU::uc ICU::i18n)
```

```cpp
#include <unicode/unistr.h>
#include <unicode/normlzr.h>

// NFC нормализация
UnicodeString text("ако");
UnicodeString normalized;
Normalizer::normalize(text, UNORM_NFC, normalized);

// Unicode категории
UChar32 codepoint = 'а';
bool is_letter = u_isalpha(codepoint) != 0;
bool is_id_start = u_isIDStart(codepoint) != 0;
```

#### utfcpp (fallback)
```cmake
FetchContent_Declare(utfcpp
    GIT_REPOSITORY https://github.com/nemtrif/utfcpp.git
    GIT_TAG v4.0.3
)
FetchContent_MakeAvailable(utfcpp)
```

```cpp
#include "utf8.h"

// UTF-8 обхождане
std::string text = "ако";
auto it = text.begin();
char32_t codepoint = utf8::next(it, text.end());
```

#### {fmt} (UTF-8 безопасно форматиране)
```cmake
find_package(fmt REQUIRED)
target_link_libraries(target PUBLIC fmt::fmt)
```

```cpp
#include <fmt/core.h>

fmt::print("Български текст: {}\n", value);
```

#### PCRE2/ICU regex (Unicode regex)
```cmake
find_package(PCRE2 REQUIRED)
target_link_libraries(target PUBLIC ${PCRE2_LIBRARIES})
```

```cpp
#include <pcre2.h>

// PCRE2 с Unicode поддръжка
pcre2_code *re = pcre2_compile(
    pattern, PCRE2_ZERO_TERMINATED,
    PCRE2_UTF | PCRE2_UCP,  // UTF-8 и Unicode properties
    &error_code, &error_offset, NULL
);
```

**Документация:** [core/native/cpp/CPP_CODING_STANDARD.md](../core/native/cpp/CPP_CODING_STANDARD.md)

---

## 9. Case-fold (безопасно сравнение)

### Правило
- **Винаги използвай case-fold за сравнения на идентификатори без регистър**
- **НЕ използвай tolower() или upper() за сравнения**
- **Case-fold е по-агресивно и е предназначено за сравнения**

### Имплементация

#### Python
```python
from core.unicode_utils import case_fold, case_fold_compare

# Case-fold за сравнение
text1 = "АКО"
text2 = "ако"
if case_fold(text1) == case_fold(text2):
    print("Равни")

# Case-fold сравнение
if case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР"):
    print("Равни")
```

#### Rust
```rust
use zhar_core::unicode_utils::{case_fold, case_fold_compare};

// Case-fold за сравнение
let text1 = case_fold("АКО");
let text2 = case_fold("ако");
if text1 == text2 {
    println!("Равни");
}

// Case-fold сравнение
if case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР") {
    println!("Равни");
}
```

#### C++
```cpp
#include "unicode_utils.h"

// Case-fold за сравнение
std::string text1 = zhar::unicode::case_fold("АКО");
std::string text2 = zhar::unicode::case_fold("ако");
if (text1 == text2) {
    std::cout << "Равни" << std::endl;
}

// Case-fold сравнение
if (zhar::unicode::case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР")) {
    std::cout << "Равни" << std::endl;
}
```

### Важно
- **Case-fold е по-агресивно от tolower()**: например "Straße" и "STRASSE" са равни при case-fold
- **Винаги използвай case-fold за сравнения на идентификатори**
- **НЕ използвай tolower() или upper() за сравнения**

---

## 10. Графемни клъстери (курсор в IDE, рязане на низове)

### Правило
- **Използвай графемни клъстери за курсор в IDE, рязане на низове**
- **Графемните клъстери са визуални единици в Unicode**
- **Могат да съдържат множество кодови точки**

### Имплементация

#### Python
```python
from core.unicode_utils import grapheme_clusters, grapheme_length, grapheme_slice

# Раздели на графемни клъстери
text = "е\u0301"  # e + combining acute
clusters = grapheme_clusters(text)
# clusters == ["é"]

# Дължина в графемни клъстери
length = grapheme_length("ако")  # 3

# Срез по графемни клъстери
slice_text = grapheme_slice("ако", 0, 2)  # "ак"
```

**Забележка:** Python изисква `regex` библиотека за пълна поддръжка на графемни клъстери:
```bash
pip install regex
```

#### Rust
```rust
use zhar_core::unicode_utils::{grapheme_clusters, grapheme_length, grapheme_slice};

// Раздели на графемни клъстери
let text = "е\u{0301}";  // e + combining acute
let clusters = grapheme_clusters(text);
// clusters == ["é"]

// Дължина в графемни клъстери
let length = grapheme_length("ако");  // 3

// Срез по графемни клъстери
let slice_text = grapheme_slice("ако", 0, Some(2));  // "ак"
```

#### C++
```cpp
#include "unicode_utils.h"

// Раздели на графемни клъстери
std::string text = "е\u0301";  // e + combining acute
auto clusters = zhar::unicode::grapheme_clusters(text);
// clusters == {"é"}

// Дължина в графемни клъстери
size_t length = zhar::unicode::grapheme_length("ако");  // 3

// Срез по графемни клъстери
std::string slice_text = zhar::unicode::grapheme_slice("ако", 0, 2);  // "ак"
```

### Важно
- **Графемните клъстери са визуални единици**: например "é" може да бъде една кодова точка (U+00E9) или две (U+0065 + U+0301)
- **Използвай ги за курсор в IDE**: курсорът трябва да се движи по графемни клъстери, не по байтове
- **Използвай ги за рязане на низове**: когато режеш низ, режи по графемни клъстери, не по байтове

---

## 11. Сортиране (българска азбучна подредба)

### Правило
- **Използвай ICU колации или locale.strxfrm/babel за българска подредба**
- **НЕ използвай обикновено сортиране за български текст**

### Имплементация

#### Python
```python
from core.unicode_utils import sort_bulgarian

# Сортирай по българска азбучна подредба
texts = ["я", "а", "б", "в"]
sorted_texts = sort_bulgarian(texts)
# sorted_texts == ["а", "б", "в", "я"]
```

#### Rust
```rust
// Rust няма вградена поддръжка за българско сортиране
// Използвай ICU колации или локализация
// За сега използвай обикновено сортиране (не е идеално)
```

#### C++
```cpp
#include "unicode_utils.h"

// Сортирай по българска азбучна подредба
std::vector<std::string> texts = {"я", "а", "б", "в"};
auto sorted_texts = zhar::unicode::sort_bulgarian(texts);
// sorted_texts == {"а", "б", "в", "я"}
```

### Важно
- **Българската азбучна подредба е различна от ASCII**: например "я" идва след "в"
- **Използвай ICU колации за правилна подредба**
- **НЕ използвай обикновено сортиране за български текст**

---

## 12. Тестване

### Валидация на стандарта
```python
# Тест за NFC нормализация
def test_nfc_normalization():
    from core.unicode_utils import normalize_to_nfc
    assert normalize_to_nfc("ако") == "ако"

# Тест за ключови думи
def test_keywords():
    from core.lexer import lex
    tokens = lex("ако условие тогава печат 'да' край")
    assert tokens[0].kind == "KW_IF"

# Тест за фразови ключови думи
def test_phrasal_keywords():
    from core.lexer import lex
    tokens = lex("иначе ако условие тогава печат 'да' край")
    assert tokens[0].kind == "KW_ELIF"
    assert tokens[0].value == "иначе ако"

# Тест за десетичен разделител
def test_decimal_separator():
    from core.lexer import LexerConfig, lex
    config = LexerConfig(allow_comma_decimal=True)
    tokens = lex("нека x = 3,14")
    assert tokens[4].value == "3.14"  # Конвертирано до точка

# Тест за Unicode идентификатори
def test_unicode_identifiers():
    from core.unicode_utils import is_valid_identifier
    assert is_valid_identifier("български")
    assert not is_valid_identifier("123невалидно")
```

---

## 12. Документация

### Референции
- [Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- [UTF-8 Encoding](https://en.wikipedia.org/wiki/UTF-8)
- [Python Unicode HOWTO](https://docs.python.org/3/howto/unicode.html)
- [Rust Unicode Guide](https://doc.rust-lang.org/book/ch08-02-strings.html)
- [Unicode XID](https://unicode.org/reports/tr31/)

### Вътрешни документи
- `data/keywords.yaml` - Централизирана таблица с ключови думи
- `core/unicode_utils.py` - Unicode утилити (Python)
- `rust_core/src/unicode_utils.rs` - Unicode утилити (Rust)
- `core/native/cpp/unicode_utils.h` - Unicode утилити (C++)
- `scripts/generate_keywords.py` - Генератор на ключови думи
- `docs/LEXER_IDENTIFIERS_IMPLEMENTATION.md` - Имплементация на лексер/идентификатори
- `docs/RUST_UNICODE_STANDARD.md` - Rust Unicode стандарт
- `core/native/cpp/CPP_CODING_STANDARD.md` - C++ Unicode стандарт

---

## 13. Чеклист за разработчици

### Преди commit
- [ ] Всички файлове са в UTF-8
- [ ] Ключовите думи са нормализирани до NFC
- [ ] Тестовете минават под `LANG=bg_BG.UTF-8`
- [ ] Файловите пътища се обработват правилно (Windows/Linux)
- [ ] Regex patterns са Unicode-осведомени
- [ ] Не използва `isalpha/isalnum` - използва Unicode функции

### При добавяне на нова ключова дума
- [ ] Добави в `data/keywords.yaml`
- [ ] Регенерирай таблиците: `python scripts/generate_keywords.py`
- [ ] Тествай в Python, Rust и C++ лексери
- [ ] Обнови документацията

### При добавяне на фразова ключова дума
- [ ] Добави в `data/keywords.yaml` с поле `phrasal`
- [ ] Регенерирай таблиците: `python scripts/generate_keywords.py`
- [ ] Тествай с интервали между думите
- [ ] Провери NFC нормализация

### При проблеми с локализация
- [ ] Провери `locale -a | grep bg_BG`
- [ ] Настрой `LANG=bg_BG.UTF-8`
- [ ] Инсталирай локализация: `sudo locale-gen bg_BG.UTF-8`
- [ ] Рестартирай терминала

---

## Заключение

Този стандарт гарантира консистентност и правилна поддръжка на Unicode и български език в целия проект. Следването на тези правила осигурява, че кодът работи правилно независимо от локализацията на системата.

**Статус:** ✅ Имплементиран и тестван (ноември 2025)

---

**Последна актуализация:** ноември 2025  
**Версия:** 2.0  
**Автор:** ЖАР Team
