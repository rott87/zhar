# Rust Unicode стандарт - ЖАР

## Преглед

Rust String е UTF-8 по дефиниция, но изисква специални библиотеки за Unicode операции. Този документ описва Unicode поддръжката в Rust core.

## 1. Rust String и UTF-8

### UTF-8 по дефиниция

Rust `String` и `&str` са винаги валиден UTF-8. Няма нужда от специална обработка за UTF-8 кодиране.

```rust
// Rust String е UTF-8 по дефиниция
let text = "ако";
let bytes = text.as_bytes();  // UTF-8 bytes
```

## 2. Unicode Crates

### Задължителни crates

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

### Опционални crates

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

## 3. Unicode операции

### NFC нормализация

```rust
use unicode_normalization::UnicodeNormalization;
use zhar_core::unicode_utils::normalize_to_nfc;

let text = "ако";
let normalized = normalize_to_nfc(text);
```

### Unicode категории (не разчита на isalpha/isalnum)

```rust
use zhar_core::unicode_utils::{is_unicode_letter, is_unicode_digit, is_unicode_alnum};

// Проверка на букви (не използва char::is_alphabetic())
assert!(is_unicode_letter('а'));
assert!(is_unicode_letter('А'));

// Проверка на цифри (не използва char::is_numeric() директно)
assert!(is_unicode_digit('1'));

// Проверка на буква или цифра
assert!(is_unicode_alnum('а'));
```

### Unicode идентификатори

```rust
use zhar_core::unicode_utils::{is_unicode_identifier_start, is_unicode_identifier_continue};

// Проверка дали може да започва идентификатор
assert!(is_unicode_identifier_start('а'));
assert!(is_unicode_identifier_start('_'));

// Проверка дали може да продължава идентификатор
assert!(is_unicode_identifier_continue('а'));
assert!(is_unicode_identifier_continue('1'));
assert!(is_unicode_identifier_continue('_'));
```

### Графемни клъстери

```rust
use unicode_segmentation::UnicodeSegmentation;
use zhar_core::unicode_utils::{grapheme_clusters, grapheme_length, grapheme_slice};

let text = "ако";
let clusters = grapheme_clusters(text);
// clusters == ["а", "к", "о"]

// Дължина в графемни клъстери
let length = grapheme_length("ако");  // 3

// Срез по графемни клъстери
let slice_text = grapheme_slice("ако", 0, Some(2));  // "ак"
```

### Case-fold (безопасно сравнение)

```rust
use zhar_core::unicode_utils::{case_fold, case_fold_compare};

// Case-fold за сравнение
let text1 = case_fold("АКО");
let text2 = case_fold("ако");
assert_eq!(text1, text2);

// Case-fold сравнение
assert!(case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР"));
```

**Важно:** Винаги използвай case-fold за сравнения на идентификатори, не `to_lowercase()` или `to_uppercase()`.

## 4. Regex с Unicode поддръжка

### Стандартен regex (Unicode by default)

```rust
use regex::Regex;

// Regex е Unicode-aware по подразбиране в Rust
let re = Regex::new(r"\w+").unwrap();
let matches: Vec<&str> = re.find_iter("български текст")
    .map(|m| m.as_str())
    .collect();
```

### PCRE2 (опционално)

```rust
#[cfg(feature = "pcre2")]
use pcre2;

// PCRE2 с Unicode поддръжка
let pattern = r"\w+";
let re = pcre2::bytes::RegexBuilder::new()
    .utf(true)
    .ucp(true)  // Unicode properties
    .build(pattern)?;
```

## 5. CLI аргументи с кирилица

### Clap (препоръчително)

```rust
#[cfg(feature = "cli")]
use clap::{Parser, Arg};

#[derive(Parser)]
#[command(name = "zhar")]
struct Cli {
    /// Ключова дума за търсене
    #[arg(short, long)]
    keyword: String,
}

// Clap поддържа Unicode аргументи автоматично
let cli = Cli::parse();
println!("Ключова дума: {}", cli.keyword);
```

### Argh (минимална алтернатива)

```rust
#[cfg(feature = "cli-minimal")]
use argh::FromArgs;

#[derive(FromArgs)]
struct Cli {
    /// Ключова дума за търсене
    #[argh(option)]
    keyword: String,
}
```

## 6. ICU поддръжка (опционално)

### ICU нормализация

```rust
#[cfg(feature = "icu")]
use icu_normalizer::Normalizer;

let normalizer = Normalizer::new_nfc();
let normalized = normalizer.normalize("ако");
```

### ICU свойства (UCD)

```rust
#[cfg(feature = "icu")]
use icu_properties::{maps, sets};

// Проверка на Unicode категории
let letter_set = sets::letter();
assert!(letter_set.contains('а'));
```

## 7. Фразови ключови думи

### Поддръжка на фразови ключови думи с интервали

Фразовите ключови думи се нормализират до NFC преди проверка.

```rust
use zhar_core::bulgarian_support::BulgarianKeywords;
use zhar_core::unicode_utils::normalize_to_nfc;

let keywords = BulgarianKeywords::new();

// Нормализация на ключови думи
let keyword = "иначе ако";  // С интервал
let normalized = normalize_to_nfc(keyword);
// Проверка за фразова ключова дума
```

## 8. Конфигурация на Cargo.toml

### Пълна конфигурация

```toml
[dependencies]
# Unicode поддръжка
unicode-normalization = "0.1"
unicode-segmentation = "1.11"
unicode-xid = "0.2"
regex = { version = "1.10", default-features = false, features = ["unicode", "unicode-perl"] }

# Опционални
pcre2 = { version = "0.2", optional = true }
clap = { version = "4.5", features = ["derive", "unicode"], optional = true }
icu = { version = "1.5", optional = true, features = ["compiled_data"] }

[features]
default = ["unicode-full"]
unicode-full = ["unicode-normalization", "unicode-segmentation", "unicode-xid", "regex/unicode", "regex/unicode-perl"]
pcre2 = ["dep:pcre2"]
cli = ["dep:clap"]
icu = ["dep:icu", "dep:icu_properties", "dep:icu_normalizer"]
```

## 9. Тестване

### Тест на NFC нормализация

```rust
#[cfg(test)]
mod tests {
    use super::*;
    use zhar_core::unicode_utils::normalize_to_nfc;

    #[test]
    fn test_nfc_normalization() {
        let text = "ако";
        let normalized = normalize_to_nfc(text);
        assert_eq!(normalized, "ако");
    }
}
```

### Тест на Unicode идентификатори

```rust
#[test]
fn test_unicode_identifiers() {
    use zhar_core::unicode_utils::{is_unicode_identifier_start, is_valid_identifier};

    assert!(is_unicode_identifier_start('а'));
    assert!(is_valid_identifier("български"));
    assert!(!is_valid_identifier("123невалидно"));
}
```

## 10. Забележки

### Не разчитай на isalpha/isalnum

Rust има `char::is_alphabetic()` и `char::is_alphanumeric()`, но те не са достатъчно точни за всички Unicode символи. Използвай `unicode-xid` за идентификатори.

### Графемни клъстери

Графемните клъстери са важни за правилното показване на текст. Използвай `unicode-segmentation` за разделяне на графемни клъстери.

### Regex Unicode поддръжка

Rust `regex` crate е Unicode-aware по подразбиране. Не е необходимо да активираш специални флагове за Unicode поддръжка.

## 11. Референции

- [Unicode Normalization](https://unicode.org/reports/tr15/)
- [Unicode XID](https://unicode.org/reports/tr31/)
- [Rust regex crate](https://docs.rs/regex/)
- [unicode-xid crate](https://docs.rs/unicode-xid/)
- [ICU for Rust](https://docs.rs/icu/)

---

**Дата на имплементация:** 2025-01-10  
**Версия:** 1.0  
**Статус:** ✅ Имплементиран

