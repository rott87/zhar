# Unicode Policy – ЖАР 3.0.2

**Версия:** 3.0.2  
**Статус:** Нормативен документ  
**Дата:** 2025-11-28

---

## 📋 Съдържание

1. [Обзор](#обзор)
2. [Кодировка](#кодировка)
3. [Нормализация](#нормализация)
4. [Идентификатори](#идентификатори)
5. [Смесена азбука](#смесена-азбука)
6. [Низове и литерали](#низове-и-литерали)
7. [Грешки и съобщения](#грешки-и-съобщения)
8. [Имплементация по ядра](#имплементация-по-ядра)
9. [Тестване](#тестване)
10. [Справочник](#справочник)

---

## Обзор

ЖАР е програмен език с **пълна поддръжка на кирилица** като първокласна функционалност. Този документ дефинира правилата за обработка на Unicode текст във всички компоненти на езика.

### Основни принципи

1. **UTF-8 навсякъде** – Всички входове и изходи са UTF-8
2. **NFC нормализация** – Всички идентификатори и ключови думи се нормализират до NFC
3. **XID стандарт** – Идентификаторите следват Unicode XID (UAX #31)
4. **Еднозначност** – Забранено е смесване на визуално подобни символи от различни азбуки

---

## Кодировка

### Входни файлове

| Компонент | Изискване |
|-----------|-----------|
| `.zhar` файлове | UTF-8, без BOM |
| Конфигурация (`zhar.toml`) | UTF-8 |
| REPL вход | UTF-8 |
| stdin | UTF-8 |

### Изходи

| Компонент | Изискване |
|-----------|-----------|
| stdout/stderr | UTF-8 |
| Генериран код | UTF-8 |
| Bytecode константи | UTF-8 |
| LSP комуникация | UTF-8 (позиции в UTF-16 code units) |

### Имплементация

```python
# Python – винаги използвай explicit encoding
with open(path, "r", encoding="utf-8") as f:
    source = f.read()

# При четене на bytes
source = data.decode("utf-8")
```

```rust
// Rust – String е UTF-8 по дефиниция
let source = std::fs::read_to_string(path)?;  // UTF-8
```

```cpp
// C++ – explicit UTF-8 декодиране
std::ifstream file(path, std::ios::binary);
std::string content((std::istreambuf_iterator<char>(file)),
                     std::istreambuf_iterator<char>());
// Декодирай до char32_t за итерация
```

```go
// Go – strings са UTF-8, итерирай по rune
for _, r := range source {
    // r е rune (int32, Unicode code point)
}
```

---

## Нормализация

### NFC (Canonical Composition)

**Всички** идентификатори и ключови думи се нормализират до **NFC** преди:
- Сравнение с ключови думи
- Съхранение в symbol table
- Генериране на bytecode

### Защо NFC?

```
NFD: "й" = "и" + "̆"  (2 code points: U+0438 + U+0306)
NFC: "й" = "й"        (1 code point: U+0439)
```

Без NFC нормализация, `идентификатор` написан по различен начин няма да се разпознае.

### Имплементация

```python
# Python
from unicodedata import normalize
normalized = normalize("NFC", text)
```

```rust
// Rust (с unicode-normalization crate)
use unicode_normalization::UnicodeNormalization;
let normalized: String = text.nfc().collect();
```

```cpp
// C++ (с ICU или ръчна имплементация)
#include <unicode/normalizer2.h>
UErrorCode status = U_ZERO_ERROR;
const Normalizer2* nfc = Normalizer2::getNFCInstance(status);
UnicodeString normalized;
nfc->normalize(input, normalized, status);
```

```go
// Go (с golang.org/x/text/unicode/norm)
import "golang.org/x/text/unicode/norm"
normalized := norm.NFC.String(text)
```

### Кога се нормализира

| Етап | Нормализация |
|------|--------------|
| Четене на файл | ❌ Не |
| Лексер (идентификатор) | ✅ Да |
| Лексер (низ литерал) | ❌ Не |
| Сравнение с keyword | ✅ Да |
| Symbol table lookup | ✅ Да |

---

## Идентификатори

### UAX #31 – Unicode Identifier and Pattern Syntax

ЖАР следва [UAX #31](https://unicode.org/reports/tr31/) за идентификатори:

```
<identifier> ::= <XID_Start> <XID_Continue>*
               | "_" <XID_Continue>+
```

### XID_Start (първи символ)

Символи, които могат да **започват** идентификатор:

- Букви (Lu, Ll, Lt, Lm, Lo)
- Буквени числа (Nl)
- `_` (долна черта)

**Примери:** `а`, `Б`, `函`, `α`, `_`

### XID_Continue (следващи символи)

Символи, които могат да **продължават** идентификатор:

- Всички от XID_Start
- Цифри (Nd)
- Комбиниращи знаци (Mn, Mc)
- Connector punctuation (Pc)

**Примери:** `а`, `1`, `_`, `́` (combining accent)

### Валидни идентификатори

```zhar
# ✅ Валидни
нека променлива = 1
нека _приватно = 2
нека число123 = 3
нека αβγ = 4
нека 変数 = 5

# ❌ Невалидни
нека 123начало = 1    # Започва с цифра
нека про-менлива = 2  # Съдържа тире
нека про менлива = 3  # Съдържа интервал
```

### Имплементация

```python
# Python – собствени функции (не isalpha/isalnum)
from unicodedata import category

def is_xid_start(ch: str) -> bool:
    if ch == '_':
        return True
    cat = category(ch)
    return cat in {'Lu', 'Ll', 'Lt', 'Lm', 'Lo', 'Nl'}

def is_xid_continue(ch: str) -> bool:
    if ch == '_':
        return True
    cat = category(ch)
    return cat in {'Lu', 'Ll', 'Lt', 'Lm', 'Lo', 'Nl', 'Nd', 'Mn', 'Mc', 'Pc'}
```

```rust
// Rust – използвай unicode-ident crate
use unicode_ident::{is_xid_start, is_xid_continue};

fn is_valid_identifier(s: &str) -> bool {
    let mut chars = s.chars();
    match chars.next() {
        Some(c) => (c == '_' || is_xid_start(c)) 
                   && chars.all(|c| c == '_' || is_xid_continue(c)),
        None => false,
    }
}
```

```cpp
// C++ – ръчна имплементация или ICU
bool is_xid_start(char32_t c) {
    if (c == '_') return true;
    // Кирилица: U+0400 - U+04FF
    if (c >= 0x0410 && c <= 0x044F) return true;  // А-я
    if (c >= 0x0401 && c == 0x0401) return true;  // Ё
    if (c >= 0x0451 && c == 0x0451) return true;  // ё
    // Латиница
    if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')) return true;
    // ... други категории
    return false;
}
```

```go
// Go – използвай unicode package
import "unicode"

func isXIDStart(r rune) bool {
    return r == '_' || unicode.IsLetter(r)
}

func isXIDContinue(r rune) bool {
    return r == '_' || unicode.IsLetter(r) || unicode.IsDigit(r) ||
           unicode.Is(unicode.Mn, r) || unicode.Is(unicode.Mc, r)
}
```

---

## Смесена азбука

### Политика за смесване

ЖАР **позволява** смесване на азбуки в идентификатори, но **предупреждава** за потенциално объркващи случаи.

### Режими

| Режим | Поведение |
|-------|-----------|
| `--strict-script` (default) | Грешка при смесване на азбуки |
| `--warn-script` | Предупреждение при смесване (deprecated) |
| `--allow-mixed-script` | Без проверка |

**ВАЖНО:** По подразбиране ambiguous Unicode (confusables + mixed script) се третира като **грешка**, не като предупреждение. Това е променено в версия 3.1.0 за по-добра сигурност.

### Confusables (визуално подобни символи)

**КРИТИЧНО:** Кирилско "а" (U+0430) и латинско "a" (U+0061) изглеждат еднакво, но са различни символи!

```zhar
# ⚠️ ОПАСНО – тези са РАЗЛИЧНИ идентификатори!
нека data = 1        # латинско "a"
нека dаta = 2        # кирилско "а" (U+0430)
печат data           # 1
печат dаta           # 2
```

### Детекция на Confusables

ЖАР използва [UTS #39 Security](https://unicode.org/reports/tr39/) за детекция:

```python
# Confusables detection
CONFUSABLES = {
    'а': 'a',  # Cyrillic -> Latin
    'е': 'e',
    'о': 'o',
    'р': 'p',
    'с': 'c',
    'у': 'y',
    'х': 'x',
    'А': 'A',
    'В': 'B',
    'Е': 'E',
    'К': 'K',
    'М': 'M',
    'Н': 'H',
    'О': 'O',
    'Р': 'P',
    'С': 'C',
    'Т': 'T',
    'Х': 'X',
}

def has_confusable(identifier: str) -> bool:
    """Проверява дали идентификаторът съдържа confusable символи."""
    scripts = set()
    for ch in identifier:
        if '\u0400' <= ch <= '\u04FF':
            scripts.add('Cyrillic')
        elif 'A' <= ch <= 'Z' or 'a' <= ch <= 'z':
            scripts.add('Latin')
    return len(scripts) > 1
```

### Примери

```zhar
# ✅ Добре – само кирилица
нека променлива = 1

# ✅ Добре – само латиница
let variable = 1

# ⚠️ Предупреждение – смесено
нека myПроменлива = 1

# ❌ Грешка (с --strict-script) – confusable
нека dаta = 1  # кирилско "а" в латинска дума
```

---

## Низове и литерали

### Низови литерали

Низовите литерали **не се нормализират** – съхраняват се точно както са написани.

```zhar
нека текст = "Здравей, свят!"  # Запазва се точно така
```

### Escape последователности

| Escape | Значение |
|--------|----------|
| `\n` | Нов ред |
| `\t` | Табулация |
| `\r` | Carriage return |
| `\\` | Backslash |
| `\"` | Двойни кавички |
| `\'` | Единични кавички |
| `\uXXXX` | Unicode code point (4 hex digits) |
| `\u{XXXXXX}` | Unicode code point (1-6 hex digits) |

```zhar
нека символ = "\u0430"      # "а" (кирилско)
нека емоджи = "\u{1F600}"   # "😀"
```

### Raw низове

```zhar
нека път = r"C:\Users\Потребител"  # Без escape обработка
```

---

## Грешки и съобщения

### Съобщения на български

Всички съобщения за грешки са на **български** по подразбиране:

```
Грешка: Невалиден идентификатор "123abc" на ред 5, колона 10
        Идентификаторите не могат да започват с цифра.
```

### Unicode в съобщенията

```zhar
# Вход
нека 123невалидно = 1

# Изход
Грешка: Невалиден идентификатор "123невалидно" на ред 1, колона 6
        Идентификаторът започва с цифра '1'.
        Съвет: Идентификаторите трябва да започват с буква или '_'.
```

### Позиции в UTF-16

За LSP съвместимост, позициите се конвертират към **UTF-16 code units**:

```python
def utf8_offset_to_utf16(text: str, utf8_offset: int) -> int:
    """Конвертира UTF-8 byte offset към UTF-16 code unit offset."""
    prefix = text[:utf8_offset]
    utf16_offset = 0
    for ch in prefix:
        code_point = ord(ch)
        if code_point > 0xFFFF:
            utf16_offset += 2  # Surrogate pair
        else:
            utf16_offset += 1
    return utf16_offset
```

---

## Имплементация по ядра

### Python ядро

| Файл | Функция | Статус |
|------|---------|--------|
| `core/unicode_utils.py` | NFC нормализация | ✅ |
| `core/unicode_utils.py` | `is_unicode_identifier_start` | ✅ |
| `core/unicode_utils.py` | `is_unicode_identifier_continue` | ✅ |
| `core/lexer.py` | UTF-8 четене | ✅ |
| `core/lexer.py` | NFC при токениране | ✅ |

### Rust ядро

| Файл | Функция | Статус |
|------|---------|--------|
| `rust_core/src/unicode_utils.rs` | NFC нормализация | ✅ |
| `rust_core/src/unicode_utils.rs` | XID функции | ✅ |
| `rust_core/src/bulgarian_support.rs` | Keyword mapping | ✅ |
| `rust_core/Cargo.toml` | `unicode-ident` crate | 🔄 |

### C++ core v3

| Файл | Функция | Статус |
|------|---------|--------|
| `core/native/cpp/v3/unicode.h` | UTF-8 декодиране | 🔄 |
| `core/native/cpp/v3/unicode.h` | `is_ident_start` | 🔄 |
| `core/native/cpp/v3/unicode.h` | `is_ident_continue` | 🔄 |

### Go core

| Файл | Функция | Статус |
|------|---------|--------|
| `core/native/go/lexer.go` | Rune итерация | 🔄 |
| `core/native/go/lexer.go` | `isIdentStart` | 🔄 |
| `core/native/go/lexer.go` | `isIdentContinue` | 🔄 |

---

## Тестване

### Golden тестове за кирилица

```zhar
# tests/golden/cyrillic/identifiers.zhar
нека българска_променлива = 42
нека КОНСТАНТА = 100
нека _приватно = "скрито"
нека смесен123 = истина

печат българска_променлива
печат КОНСТАНТА
печат _приватно
печат смесен123
```

```
# tests/golden/cyrillic/identifiers.expect
42
100
скрито
истина
```

### Edge cases

```zhar
# tests/golden/cyrillic/edge_cases.zhar

# Комбиниращи знаци
нека йо = "й"  # U+0439 (precomposed)
нека ио = "й"  # U+0438 + U+0306 (decomposed) - трябва да е същото след NFC

# Дълги идентификатори
нека много_дълъг_български_идентификатор_с_много_символи = 1

# Unicode числа (Nd категория)
нека число = 123
```

### Тестови матрици

| Тест | Python | Rust | C++ | Go |
|------|--------|------|-----|-----|
| Кирилски идентификатор | ✅ | ✅ | 🔄 | 🔄 |
| NFC нормализация | ✅ | ✅ | 🔄 | 🔄 |
| Confusable детекция | 🔄 | 🔄 | 🔄 | 🔄 |
| UTF-8 файл | ✅ | ✅ | 🔄 | 🔄 |
| Грешки на български | ✅ | ✅ | 🔄 | 🔄 |

---

## Справочник

### Unicode категории

| Категория | Описание | Примери |
|-----------|----------|---------|
| Lu | Uppercase Letter | А, Б, A, B |
| Ll | Lowercase Letter | а, б, a, b |
| Lt | Titlecase Letter | ǅ, ǈ |
| Lm | Modifier Letter | ʰ, ˢ |
| Lo | Other Letter | 字, 漢 |
| Nl | Letter Number | Ⅰ, Ⅱ, Ⅲ |
| Nd | Decimal Number | 0-9 |
| Mn | Nonspacing Mark | ́, ̃ |
| Mc | Spacing Mark | ः |
| Pc | Connector Punct | _ |

### Кирилица Unicode ranges

| Блок | Range | Описание |
|------|-------|----------|
| Cyrillic | U+0400–U+04FF | Основна кирилица |
| Cyrillic Supplement | U+0500–U+052F | Допълнителни |
| Cyrillic Extended-A | U+2DE0–U+2DFF | Разширени |
| Cyrillic Extended-B | U+A640–U+A69F | Допълнителни |
| Cyrillic Extended-C | U+1C80–U+1C8F | Допълнителни |

### Полезни ресурси

- [UAX #31 – Unicode Identifier and Pattern Syntax](https://unicode.org/reports/tr31/)
- [UTS #39 – Unicode Security Mechanisms](https://unicode.org/reports/tr39/)
- [UAX #15 – Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- [Unicode Character Database](https://www.unicode.org/ucd/)

---

## История на промените

| Версия | Дата | Промени |
|--------|------|---------|
| 3.0.2 | 2025-11-28 | Първоначална версия |

---

**ЖАР** – Българският програмен език 🇧🇬🔥

