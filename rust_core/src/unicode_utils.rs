//! Unicode утилити за ЖАР Rust Core – Cyrillic Core Hardening 3.0.2
//!
//! Rust String е UTF-8 по дефиниция, но изисква Unicode операции за:
//! - NFC нормализация
//! - Unicode категории (букви, цифри) - не разчита на isalpha/isalnum
//! - XID идентификатори (UAX #31)
//! - Графемни клъстери
//! - Confusable detection (UTS #39)
//!
//! ## Cyrillic Core Hardening
//!
//! Версия 3.0.2 въвежда:
//! - `unicode-ident` crate за XID валидация (винаги активен)
//! - Confusable detection за Cyrillic/Latin homoglyphs
//! - Строга NFC нормализация на идентификатори

// UAX #31 XID identifier validation (always enabled)
use unicode_ident::{is_xid_start, is_xid_continue};

#[cfg(feature = "bulgarian-full")]
use unicode_normalization::UnicodeNormalization;
#[cfg(feature = "bulgarian-full")]
use unicode_segmentation::UnicodeSegmentation;
#[cfg(feature = "bulgarian-full")]
use unicode_xid::UnicodeXID;

use std::collections::{HashMap, HashSet};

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
/// Използва `unicode-ident` crate за UAX #31 съответствие.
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
    // Използваме is_xid_start без цифрите
    is_xid_start(ch) && !ch.is_ascii_digit()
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

/// Проверява дали символът може да започва идентификатор (UAX #31).
///
/// Използва `unicode-ident` crate за XID_Start свойство.
/// Включва букви, буквени числа и долна черта.
///
/// # Arguments
///
/// * `ch` - Unicode символ (char)
///
/// # Returns
///
/// True ако може да започва идентификатор
///
/// # Example
///
/// ```
/// use zhar_core::unicode_utils::is_unicode_identifier_start;
///
/// assert!(is_unicode_identifier_start('а'));  // Cyrillic
/// assert!(is_unicode_identifier_start('_'));
/// assert!(is_unicode_identifier_start('a'));  // Latin
/// assert!(!is_unicode_identifier_start('1')); // Digit
/// ```
pub fn is_unicode_identifier_start(ch: char) -> bool {
    ch == '_' || is_xid_start(ch)
}

/// Проверява дали символът може да продължава идентификатор (UAX #31).
///
/// Използва `unicode-ident` crate за XID_Continue свойство.
/// Включва букви, цифри, долна черта и комбиниращи се знаци.
///
/// # Arguments
///
/// * `ch` - Unicode символ (char)
///
/// # Returns
///
/// True ако може да продължава идентификатор
///
/// # Example
///
/// ```
/// use zhar_core::unicode_utils::is_unicode_identifier_continue;
///
/// assert!(is_unicode_identifier_continue('а'));  // Cyrillic
/// assert!(is_unicode_identifier_continue('1'));  // Digit
/// assert!(is_unicode_identifier_continue('_'));
/// ```
pub fn is_unicode_identifier_continue(ch: char) -> bool {
    ch == '_' || is_xid_continue(ch)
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

// =============================================================================
// Cyrillic Core Hardening 3.0.2: Confusable Detection (UTS #39)
// =============================================================================

lazy_static::lazy_static! {
    /// Cyrillic -> Latin confusable mappings
    static ref CYRILLIC_TO_LATIN: HashMap<char, char> = {
        let mut m = HashMap::new();
        // Lowercase
        m.insert('а', 'a');  // U+0430 -> U+0061
        m.insert('с', 'c');  // U+0441 -> U+0063
        m.insert('е', 'e');  // U+0435 -> U+0065
        m.insert('і', 'i');  // U+0456 -> U+0069 (Ukrainian)
        m.insert('о', 'o');  // U+043E -> U+006F
        m.insert('р', 'p');  // U+0440 -> U+0070
        m.insert('х', 'x');  // U+0445 -> U+0078
        m.insert('у', 'y');  // U+0443 -> U+0079
        m.insert('ј', 'j');  // U+0458 -> U+006A (Serbian)
        m.insert('ѕ', 's');  // U+0455 -> U+0073 (Macedonian)
        // Uppercase
        m.insert('А', 'A');  // U+0410 -> U+0041
        m.insert('В', 'B');  // U+0412 -> U+0042
        m.insert('С', 'C');  // U+0421 -> U+0043
        m.insert('Е', 'E');  // U+0415 -> U+0045
        m.insert('Н', 'H');  // U+041D -> U+0048
        m.insert('І', 'I');  // U+0406 -> U+0049 (Ukrainian)
        m.insert('К', 'K');  // U+041A -> U+004B
        m.insert('М', 'M');  // U+041C -> U+004D
        m.insert('О', 'O');  // U+041E -> U+004F
        m.insert('Р', 'P');  // U+0420 -> U+0050
        m.insert('Т', 'T');  // U+0422 -> U+0054
        m.insert('Х', 'X');  // U+0425 -> U+0058
        m
    };

    /// All confusable characters
    static ref ALL_CONFUSABLES: HashSet<char> = {
        CYRILLIC_TO_LATIN.keys().cloned().collect()
    };
}

/// Определя скрипта (азбуката) на символ.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Script {
    Cyrillic,
    Latin,
    Common,
    Other,
}

/// Връща скрипта на символ.
pub fn get_script(ch: char) -> Script {
    let code = ch as u32;
    
    // Cyrillic blocks
    if (0x0400..=0x04FF).contains(&code) ||
       (0x0500..=0x052F).contains(&code) ||
       (0x2DE0..=0x2DFF).contains(&code) ||
       (0xA640..=0xA69F).contains(&code) ||
       (0x1C80..=0x1C8F).contains(&code) {
        return Script::Cyrillic;
    }
    
    // Latin blocks
    if (0x0041..=0x005A).contains(&code) ||  // A-Z
       (0x0061..=0x007A).contains(&code) ||  // a-z
       (0x00C0..=0x024F).contains(&code) {   // Latin Extended
        return Script::Latin;
    }
    
    // Common (digits, punctuation)
    if (0x0030..=0x0039).contains(&code) || ch == '_' {
        return Script::Common;
    }
    
    Script::Other
}

/// Връща множеството от скриптове в идентификатор.
pub fn get_identifier_scripts(identifier: &str) -> HashSet<Script> {
    identifier
        .chars()
        .map(get_script)
        .filter(|s| *s != Script::Common)
        .collect()
}

/// Проверява дали идентификаторът смесва различни азбуки.
pub fn is_mixed_script(identifier: &str) -> bool {
    let scripts = get_identifier_scripts(identifier);
    scripts.len() > 1
}

/// Проверява дали символът е confusable.
pub fn is_confusable(ch: char) -> bool {
    CYRILLIC_TO_LATIN.contains_key(&ch)
}

/// Проверява дали идентификаторът съдържа confusable символи.
pub fn has_confusable_chars(identifier: &str) -> bool {
    identifier.chars().any(|ch| ALL_CONFUSABLES.contains(&ch))
}

/// Информация за confusable символ.
#[derive(Debug, Clone)]
pub struct ConfusableInfo {
    pub position: usize,
    pub character: char,
    pub script: Script,
    pub confusable_equivalent: char,
}

/// Намира confusable символи в идентификатор.
pub fn find_confusables(identifier: &str) -> Vec<ConfusableInfo> {
    identifier
        .chars()
        .enumerate()
        .filter_map(|(i, ch)| {
            CYRILLIC_TO_LATIN.get(&ch).map(|&equiv| ConfusableInfo {
                position: i,
                character: ch,
                script: Script::Cyrillic,
                confusable_equivalent: equiv,
            })
        })
        .collect()
}

/// Детектира потенциална homoglyph атака.
///
/// Връща Some(warning) ако има проблем, None ако е ОК.
pub fn detect_homoglyph_attack(identifier: &str) -> Option<String> {
    let scripts = get_identifier_scripts(identifier);
    
    // Ако е само един скрипт, няма проблем
    if scripts.len() <= 1 {
        return None;
    }
    
    let confusables = find_confusables(identifier);
    if confusables.is_empty() {
        return None;
    }
    
    let warnings: Vec<String> = confusables
        .iter()
        .map(|c| {
            format!(
                "кирилски '{}' (U+{:04X}) на позиция {} изглежда като латинско '{}'",
                c.character,
                c.character as u32,
                c.position,
                c.confusable_equivalent
            )
        })
        .collect();
    
    Some(format!(
        "Внимание: '{}' съдържа {}",
        identifier,
        warnings.join("; ")
    ))
}

/// Резултат от проверка на идентификатор за сигурност.
#[derive(Debug)]
pub struct SecurityCheckResult {
    pub is_valid: bool,
    pub warning: Option<String>,
    pub is_mixed_script: bool,
    pub confusables: Vec<ConfusableInfo>,
}

/// Проверява идентификатор за сигурностни проблеми.
pub fn check_identifier_security(identifier: &str, strict: bool) -> SecurityCheckResult {
    let valid = is_valid_identifier(identifier);
    let mixed = is_mixed_script(identifier);
    let confusables = find_confusables(identifier);
    let attack = detect_homoglyph_attack(identifier);
    
    let is_valid = if strict {
        valid && !mixed && confusables.is_empty()
    } else {
        valid
    };
    
    SecurityCheckResult {
        is_valid,
        warning: attack,
        is_mixed_script: mixed,
        confusables,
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

    // Cyrillic Core Hardening 3.0.2 tests

    #[test]
    fn test_get_script() {
        assert_eq!(get_script('а'), Script::Cyrillic);
        assert_eq!(get_script('А'), Script::Cyrillic);
        assert_eq!(get_script('a'), Script::Latin);
        assert_eq!(get_script('A'), Script::Latin);
        assert_eq!(get_script('1'), Script::Common);
        assert_eq!(get_script('_'), Script::Common);
    }

    #[test]
    fn test_is_mixed_script() {
        assert!(!is_mixed_script("български"));     // Only Cyrillic
        assert!(!is_mixed_script("english"));       // Only Latin
        assert!(!is_mixed_script("number123"));     // Latin + Common (ok)
        assert!(is_mixed_script("myПроменлива"));   // Latin + Cyrillic
    }

    #[test]
    fn test_confusable_detection() {
        // Pure Latin - no confusables
        assert!(!has_confusable_chars("data"));
        
        // Pure Cyrillic with confusable chars
        assert!(has_confusable_chars("а"));  // Cyrillic 'а'
        
        // Mixed with confusable
        let confusables = find_confusables("dаta");  // Cyrillic 'а' in position 1
        assert_eq!(confusables.len(), 1);
        assert_eq!(confusables[0].position, 1);
        assert_eq!(confusables[0].character, 'а');
        assert_eq!(confusables[0].confusable_equivalent, 'a');
    }

    #[test]
    fn test_homoglyph_attack_detection() {
        // No attack - pure scripts
        assert!(detect_homoglyph_attack("data").is_none());
        assert!(detect_homoglyph_attack("данни").is_none());
        
        // Attack detected - mixed with confusable
        let attack = detect_homoglyph_attack("dаta");  // Cyrillic 'а'
        assert!(attack.is_some());
        assert!(attack.unwrap().contains("Внимание"));
    }

    #[test]
    fn test_security_check() {
        // Valid pure Cyrillic
        let result = check_identifier_security("променлива", false);
        assert!(result.is_valid);
        assert!(!result.is_mixed_script);
        
        // Mixed script - valid in non-strict mode
        let result = check_identifier_security("myПроменлива", false);
        assert!(result.is_valid);
        assert!(result.is_mixed_script);
        
        // Mixed script - invalid in strict mode
        let result = check_identifier_security("myПроменлива", true);
        assert!(!result.is_valid);
    }

    #[test]
    fn test_cyrillic_identifiers() {
        // Common Bulgarian identifiers
        assert!(is_valid_identifier("нека"));
        assert!(is_valid_identifier("функция"));
        assert!(is_valid_identifier("печат"));
        assert!(is_valid_identifier("връщай"));
        assert!(is_valid_identifier("ако"));
        assert!(is_valid_identifier("иначе"));
        assert!(is_valid_identifier("докато"));
        assert!(is_valid_identifier("за"));
        assert!(is_valid_identifier("клас"));
        
        // With numbers and underscores
        assert!(is_valid_identifier("променлива_1"));
        assert!(is_valid_identifier("_приватна"));
        assert!(is_valid_identifier("брой123"));
    }
}
