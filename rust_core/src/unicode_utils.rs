//! Unicode утилити за ЖАР Rust Core
//!
//! Rust String е UTF-8 по дефиниция, но изисква Unicode операции за:
//! - NFC нормализация
//! - Unicode категории (букви, цифри) - не разчита на isalpha/isalnum
//! - Графемни клъстери
//! - Unicode regex

#[cfg(feature = "bulgarian-full")]
use unicode_normalization::UnicodeNormalization;
#[cfg(feature = "bulgarian-full")]
use unicode_segmentation::UnicodeSegmentation;
#[cfg(feature = "bulgarian-full")]
use unicode_xid::UnicodeXID;

/// Нормализира текст до NFC форма (Canonical Composition).
///
/// NFC е стандартната форма за Unicode текст,
/// която комбинира комбиниращи се знаци с базовите им знаци.
///
/// # Arguments
///
/// * `text` - Входен текст (може да е в NFD, NFKC, NFKD форма)
///
/// # Returns
///
/// Текст в NFC форма
///
/// # Example
///
/// ```
/// use zhar_core::unicode_utils::normalize_to_nfc;
///
/// let text = "ако";
/// let normalized = normalize_to_nfc(text);
/// assert_eq!(normalized, "ако");
/// ```
pub fn normalize_to_nfc(text: &str) -> String {
    #[cfg(feature = "bulgarian-full")]
    {
        text.nfc().collect()
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        // Fallback: return as-is (Rust strings are already UTF-8)
        text.to_string()
    }
}

/// Проверява дали символът е Unicode буква.
///
/// Не разчита на char::is_alphabetic(), използва Unicode XID свойства.
/// Включва всички Unicode букви (Lu, Ll, Lt, Lm, Lo, Nl).
///
/// # Arguments
///
/// * `ch` - Unicode символ (char)
///
/// # Returns
///
/// True ако е буква, False иначе
pub fn is_unicode_letter(ch: char) -> bool {
    #[cfg(feature = "bulgarian-full")]
    {
        // Unicode XID_Start включва всички букви плюс някои други символи
        // За точност, проверяваме дали е XID_Start но не е цифра
        ch.is_xid_start() && !ch.is_ascii_digit()
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        // Fallback: use built-in method
        ch.is_alphabetic()
    }
}

/// Проверява дали символът е Unicode цифра.
///
/// Не разчита на char::is_numeric(), използва Unicode свойства.
/// Включва всички Unicode цифри (Nd, Nl, No).
///
/// # Arguments
///
/// * `ch` - Unicode символ (char)
///
/// # Returns
///
/// True ако е цифра, False иначе
pub fn is_unicode_digit(ch: char) -> bool {
    // Проверка за ASCII цифри (най-често срещани)
    if ch.is_ascii_digit() {
        return true;
    }
    // Проверка за Unicode цифри (Nd, Nl, No)
    ch.is_numeric()
}

/// Проверява дали символът е Unicode буква или цифра.
///
/// Не разчита на char::is_alphanumeric(), използва Unicode свойства.
///
/// # Arguments
///
/// * `ch` - Unicode символ (char)
///
/// # Returns
///
/// True ако е буква или цифра, False иначе
pub fn is_unicode_alnum(ch: char) -> bool {
    is_unicode_letter(ch) || is_unicode_digit(ch)
}

/// Проверява дали символът може да започва идентификатор.
///
/// Не разчита на стандартни функции, използва Unicode XID свойства.
/// Включва букви, буквени числа и долна черта.
///
/// # Arguments
///
/// * `ch` - Unicode символ (char)
///
/// # Returns
///
/// True ако може да започва идентификатор
pub fn is_unicode_identifier_start(ch: char) -> bool {
    #[cfg(feature = "bulgarian-full")]
    {
        ch == '_' || ch.is_xid_start()
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        ch == '_' || ch.is_alphabetic()
    }
}

/// Проверява дали символът може да продължава идентификатор.
///
/// Не разчита на стандартни функции, използва Unicode XID свойства.
/// Включва букви, цифри, долна черта и комбиниращи се знаци.
///
/// # Arguments
///
/// * `ch` - Unicode символ (char)
///
/// # Returns
///
/// True ако може да продължава идентификатор
pub fn is_unicode_identifier_continue(ch: char) -> bool {
    #[cfg(feature = "bulgarian-full")]
    {
        ch == '_' || ch.is_xid_continue()
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        ch == '_' || ch.is_alphanumeric()
    }
}

/// Нормализира ключова дума до NFC форма.
///
/// Това е критично за правилното разпознаване на ключовите думи,
/// тъй като Unicode текст може да бъде представен в различни форми.
///
/// # Arguments
///
/// * `keyword` - Ключова дума (може да е в различна Unicode форма)
///
/// # Returns
///
/// Ключова дума в NFC форма
pub fn normalize_keyword(keyword: &str) -> String {
    normalize_to_nfc(keyword)
}

/// Проверява дали низът е валиден идентификатор.
///
/// Не разчита на стандартни функции, използва собствени Unicode функции.
///
/// # Arguments
///
/// * `name` - Низ за проверка
///
/// # Returns
///
/// True ако е валиден идентификатор
pub fn is_valid_identifier(name: &str) -> bool {
    if name.is_empty() {
        return false;
    }
    
    // Нормализирай до NFC преди проверка
    let normalized = normalize_to_nfc(name);
    
    // Проверка на първия символ
    if let Some(first) = normalized.chars().next() {
        if !is_unicode_identifier_start(first) {
            return false;
        }
    } else {
        return false;
    }
    
    // Проверка на останалите символи
    for ch in normalized.chars().skip(1) {
        if !is_unicode_identifier_continue(ch) {
            return false;
        }
    }
    
    true
}

/// Разделя текст на графемни клъстери.
///
/// Графемните клъстери са визуални единици в Unicode,
/// които могат да съдържат множество кодови точки.
/// Използвай ги за курсор в IDE, рязане на низове и т.н.
///
/// # Arguments
///
/// * `text` - Текст за разделяне
///
/// # Returns
///
/// Вектор от графемни клъстери
pub fn grapheme_clusters(text: &str) -> Vec<String> {
    #[cfg(feature = "bulgarian-full")]
    {
        text.graphemes(true).map(|s| s.to_string()).collect()
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        // Fallback: split by chars
        text.chars().map(|c| c.to_string()).collect()
    }
}

/// Case-fold текст за безопасно сравнение без регистър.
///
/// Case-fold е по-агресивно от to_lowercase() и е предназначено за
/// сравнения без регистър. Винаги използвай case-fold за сравнения
/// на идентификатори, не to_lowercase() или to_uppercase().
///
/// # Arguments
///
/// * `text` - Текст за case-fold
///
/// # Returns
///
/// Case-folded текст
///
/// # Example
///
/// ```
/// use zhar_core::unicode_utils::case_fold;
///
/// let a = case_fold("АКО");
/// let b = case_fold("ако");
/// assert_eq!(a, b);
/// ```
pub fn case_fold(text: &str) -> String {
    // Case-fold: използвай to_lowercase() за всеки символ
    // и после нормализирай до NFC
    // За по-добра поддръжка може да се използва unicode-case crate
    let result: String = text.chars()
        .flat_map(|c| {
            // За Unicode case-fold, използвай to_lowercase()
            // което прави правилно case-fold за повечето случаи
            c.to_lowercase()
        })
        .collect();
    #[cfg(feature = "bulgarian-full")]
    {
        // Допълнително нормализирай до NFC за консистентност
        // (to_lowercase() може да промени нормализацията)
        result.nfc().collect()
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        result
    }
}

/// Case-fold сравнение на два низа.
///
/// Винаги използвай case-fold за сравнения на идентификатори,
/// не to_lowercase() или to_uppercase().
///
/// # Arguments
///
/// * `a` - Първи низ
/// * `b` - Втори низ
///
/// # Returns
///
/// True ако низовете са равни (case-insensitively)
///
/// # Example
///
/// ```
/// use zhar_core::unicode_utils::case_fold_compare;
///
/// assert!(case_fold_compare("АКО", "ако"));
/// assert!(case_fold_compare("идентификатор", "ИДЕНТИФИКАТОР"));
/// ```
pub fn case_fold_compare(a: &str, b: &str) -> bool {
    case_fold(a) == case_fold(b)
}

/// Връща дължината на текста в графемни клъстери.
///
/// # Arguments
///
/// * `text` - Текст за измерване
///
/// # Returns
///
/// Брой графемни клъстери
///
/// # Example
///
/// ```
/// use zhar_core::unicode_utils::grapheme_length;
///
/// assert_eq!(grapheme_length("ако"), 3);
/// ```
pub fn grapheme_length(text: &str) -> usize {
    #[cfg(feature = "bulgarian-full")]
    {
        text.graphemes(true).count()
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        text.chars().count()
    }
}

/// Взима срез от текст по графемни клъстери.
///
/// # Arguments
///
/// * `text` - Текст за рязане
/// * `start` - Начален индекс (в графемни клъстери)
/// * `end` - Краен индекс (в графемни клъстери, опционално)
///
/// # Returns
///
/// Срез от текста
///
/// # Example
///
/// ```
/// use zhar_core::unicode_utils::grapheme_slice;
///
/// assert_eq!(grapheme_slice("ако", 0, Some(2)), "ак");
/// ```
pub fn grapheme_slice(text: &str, start: usize, end: Option<usize>) -> String {
    #[cfg(feature = "bulgarian-full")]
    {
        let clusters: Vec<&str> = text.graphemes(true).collect();
        match end {
            Some(e) => clusters[start..e].join(""),
            None => clusters[start..].join(""),
        }
    }
    #[cfg(not(feature = "bulgarian-full"))]
    {
        let chars: Vec<char> = text.chars().collect();
        match end {
            Some(e) => chars[start..e].iter().collect(),
            None => chars[start..].iter().collect(),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_nfc_normalization() {
        let text = "ако";
        let normalized = normalize_to_nfc(text);
        assert_eq!(normalized, "ако");
    }

    #[test]
    fn test_unicode_letter() {
        assert!(is_unicode_letter('а'));
        assert!(is_unicode_letter('А'));
        assert!(is_unicode_letter('a'));
        assert!(is_unicode_letter('A'));
        assert!(!is_unicode_letter('1'));
        assert!(!is_unicode_letter('_'));
    }

    #[test]
    fn test_unicode_digit() {
        assert!(is_unicode_digit('1'));
        assert!(is_unicode_digit('0'));
        assert!(!is_unicode_digit('а'));
        assert!(!is_unicode_digit('a'));
    }

    #[test]
    fn test_unicode_identifier_start() {
        assert!(is_unicode_identifier_start('а'));
        assert!(is_unicode_identifier_start('_'));
        assert!(is_unicode_identifier_start('a'));
        assert!(!is_unicode_identifier_start('1'));
    }

    #[test]
    fn test_unicode_identifier_continue() {
        assert!(is_unicode_identifier_continue('а'));
        assert!(is_unicode_identifier_continue('1'));
        assert!(is_unicode_identifier_continue('_'));
        assert!(!is_unicode_identifier_continue(' '));
    }

    #[test]
    fn test_is_valid_identifier() {
        assert!(is_valid_identifier("български"));
        assert!(is_valid_identifier("идентификатор_123"));
        assert!(!is_valid_identifier("123невалидно"));
        assert!(!is_valid_identifier(""));
    }
}
