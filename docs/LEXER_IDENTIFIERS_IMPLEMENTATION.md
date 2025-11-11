# Имплементация: Лексер/Идентификатори и Rust Unicode стандарт

## Преглед

Имплементация на Unicode поддръжка за лексери и идентификатори в Python, Rust и C++, без да се разчита на `isalpha/isalnum`. Добавена е поддръжка за фразови ключови думи с интервали след NFC нормализация.

## 1. Python лексер

### Unicode функции (не разчитат на isalpha/isalnum)

**Файл:** `core/unicode_utils.py`

```python
def is_unicode_letter(char: str) -> bool:
    """Проверява дали символът е Unicode буква."""
    cat = category(char)
    return cat in _UNICODE_LETTER_CATEGORIES

def is_unicode_identifier_start(char: str) -> bool:
    """Проверява дали символът може да започва идентификатор."""
    return char == '_' or is_unicode_letter(char)

def is_unicode_identifier_continue(char: str) -> bool:
    """Проверява дали символът може да продължава идентификатор."""
    cat = category(char)
    return cat in _UNICODE_IDENTIFIER_CONTINUE_CATEGORIES
```

### Фразови ключови думи

**Файл:** `core/phrasal_keywords_generated.py` (генериран от `scripts/generate_keywords.py`)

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
1. Токенизира се изходният код до ID токени и whitespace.
2. Проверява се дали последователни ID токени + whitespace формират фразова ключова дума.
3. Всички думи се нормализират до NFC преди проверка.
4. Фразовите ключови думи се комбинират в един токен.

### Regex за идентификатори

**Файл:** `core/lexer.py`

```python
# Unicode-осведомен pattern за идентификатори
# Използва \\w (което е Unicode-осведомено в Python 3 с re.UNICODE)
# и добавя explicit Unicode ranges за кирилица
pattern = (
    r'(?P<ID>[\wА-Яа-яЁёІіЇїЄєҐґ][\wА-Яа-яЁёІіЇїЄєҐґ_]*)|'
    # ...
)
```

## 2. Rust Unicode стандарт

### UTF-8 по дефиниция

Rust `String` и `&str` са винаги валиден UTF-8. Няма нужда от специална обработка за UTF-8 кодиране.

### Unicode Crates

**Файл:** `rust_core/Cargo.toml`

```toml
[dependencies]
# Unicode поддръжка
unicode-normalization = "0.1"  # NFC/NFKC нормализация (задължително)
unicode-segmentation = "1.11"  # Графемни клъстери (задължително)
unicode-xid = "0.2"  # Unicode идентификатори (XID_Start, XID_Continue) - не разчита на isalpha/isalnum
regex = { version = "1.10", default-features = false, features = ["unicode", "unicode-perl"] }  # Unicode regex

# Опционални
pcre2 = { version = "0.2", optional = true }  # PCRE2 поддръжка
clap = { version = "4.5", features = ["derive", "unicode"], optional = true }  # CLI аргументи с Unicode
icu = { version = "1.5", optional = true, features = ["compiled_data"] }  # ICU поддръжка
```

### Unicode функции (не разчитат на isalpha/isalnum)

**Файл:** `rust_core/src/unicode_utils.rs`

```rust
pub fn is_unicode_letter(ch: char) -> bool {
    // Unicode XID_Start включва всички букви плюс някои други символи
    // За точност, проверяваме дали е XID_Start но не е цифра
    ch.is_xid_start() && !ch.is_ascii_digit()
}

pub fn is_unicode_identifier_start(ch: char) -> bool {
    ch == '_' || ch.is_xid_start()
}

pub fn is_unicode_identifier_continue(ch: char) -> bool {
    ch == '_' || ch.is_xid_continue()
}
```

### Rust Tokenizer

**Файл:** `rust_core/src/grammar/tokenizer.rs`

```rust
// Не разчита на char::is_alphabetic() - използва Unicode функции
if zhar::unicode::is_unicode_identifier_start(ch) {
    return self.identifier_or_keyword();
}

// В identifier_or_keyword():
while !self.is_at_end() {
    let ch = self.peek_char();
    if zhar::unicode::is_unicode_identifier_continue(ch) {
        self.advance();
    } else {
        break;
    }
}

// Нормализирай до NFC преди проверка за ключова дума
let normalized_value = zhar::unicode::normalize_to_nfc(&value);
if self.keywords.is_keyword(&normalized_value) {
    // ...
}
```

### Bulgarian Keywords

**Файл:** `rust_core/src/bulgarian_support.rs`

```rust
pub fn is_keyword(&self, word: &str) -> bool {
    let normalized = normalize_to_nfc(word);
    self.keywords.contains_key(&normalized)
}

pub fn get_keyword_token(&self, word: &str) -> Option<&String> {
    let normalized = normalize_to_nfc(word);
    self.keywords.get(&normalized)
}
```

## 3. C++ лексер

### Unicode функции (не разчитат на isalpha/isalnum)

**Файл:** `core/native/cpp/unicode_utils.h` и `unicode_utils.cpp`

**С ICU (препоръчително):**
```cpp
bool is_unicode_letter(char32_t codepoint) {
    return u_isalpha(static_cast<UChar32>(codepoint)) != 0;
}

bool is_unicode_identifier_start(char32_t codepoint) {
    UChar32 uc = static_cast<UChar32>(codepoint);
    return u_isIDStart(uc) != 0 || uc == U'_';
}

bool is_unicode_identifier_continue(char32_t codepoint) {
    UChar32 uc = static_cast<UChar32>(codepoint);
    return u_isIDPart(uc) != 0;
}
```

**С utfcpp (fallback):**
```cpp
bool is_unicode_letter(char32_t codepoint) {
    return (codepoint >= 0x0041 && codepoint <= 0x005A) || // A-Z
           (codepoint >= 0x0061 && codepoint <= 0x007A) || // a-z
           (codepoint >= 0x0400 && codepoint <= 0x04FF) || // Cyrillic
           // ...
}
```

### C++ Tokenizer

**Файл:** `core/native/cpp/frontend/lexer/lexer.cpp`

```cpp
// Не разчита на std::isalpha() - използва Unicode утилити
char32_t c32 = read_utf8_char(source, temp_pos);
if (zhar::unicode::is_unicode_identifier_start(c32) || c == '_') {
    return scan_identifier();
}

// В scan_identifier():
char32_t first = read_utf8_char(source, temp_pos);
if (zhar::unicode::is_unicode_identifier_start(first) || first == U'_') {
    // ...
}

while (!is_at_end()) {
    char32_t c = read_utf8_char(source, temp_pos);
    if (zhar::unicode::is_unicode_identifier_continue(c) || c == U'_') {
        // ...
    } else {
        break;
    }
}

// Нормализирай до NFC преди проверка за ключова дума
std::string normalized_value = zhar::unicode::normalize_to_nfc(value);
TokenKind kind = normalize_keyword(normalized_value);
```

## 4. Генериране на ключови думи

**Файл:** `scripts/generate_keywords.py`

Генерира:
1. `core/keywords_generated.py` - Python ключови думи
2. `core/phrasal_keywords_generated.py` - Python фразови ключови думи
3. `rust_core/src/keywords_generated.rs` - Rust ключови думи
4. `core/native/cpp/keywords_generated.cpp` - C++ ключови думи
5. `data/keywords.json` - JSON файл

**Команда:**
```bash
python scripts/generate_keywords.py
```

## 5. Тестване

### Python тест

```python
from core.lexer import lex
from core.unicode_utils import is_unicode_letter, is_valid_identifier

# Тест на Unicode функции
assert is_unicode_letter("а") == True
assert is_valid_identifier("български") == True

# Тест на фразови ключови думи
tokens = lex("иначе ако условие тогава печат \"да\" край")
assert tokens[0].kind == "KW_ELIF"
assert tokens[0].value == "иначе ако"
```

### Rust тест

```rust
use zhar_core::unicode_utils::{is_unicode_letter, is_valid_identifier};

#[test]
fn test_unicode_functions() {
    assert!(is_unicode_letter('а'));
    assert!(is_valid_identifier("български"));
}
```

## 6. Документация

- **Python:** `core/unicode_utils.py` (docstrings)
- **Rust:** `rust_core/src/unicode_utils.rs` (doc comments)
- **C++:** `core/native/cpp/unicode_utils.h` (doxygen comments)
- **Rust Unicode стандарт:** `docs/RUST_UNICODE_STANDARD.md`

## 7. Забележки

### Не разчитай на isalpha/isalnum

- **Python:** Използвай `unicodedata.category()` или собствени Unicode категории
- **Rust:** Използвай `unicode-xid` crate (`is_xid_start()`, `is_xid_continue()`)
- **C++:** Използвай ICU (`u_isIDStart()`, `u_isIDPart()`) или собствена таблица

### Фразови ключови думи

- Всички думи се нормализират до NFC преди проверка
- Интервалите между думите се пропускат при проверка
- Фразовите ключови думи се комбинират в един токен

### NFC нормализация

- Всички ключови думи се нормализират до NFC преди проверка
- Всички идентификатори се нормализират до NFC
- Това гарантира консистентност независимо от входната Unicode форма

## 8. Статус

✅ **Имплементирано:**
- Python Unicode функции (не разчитат на isalpha/isalnum)
- Python фразови ключови думи
- Rust Unicode функции (unicode-xid)
- Rust tokenizer с Unicode поддръжка
- C++ Unicode функции (ICU/utfcpp)
- C++ tokenizer с Unicode поддръжка
- Генериране на ключови думи от YAML

✅ **Тествано:**
- Python лексер с фразови ключови думи
- Unicode функции в Python
- Rust Unicode функции

---

**Дата на имплементация:** 2025-01-10  
**Версия:** 1.0  
**Статус:** ✅ Имплементирано и тествано

