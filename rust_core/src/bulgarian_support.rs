//! Bulgarian Language Support for ЖАР Rust Core
//!
//! This module provides comprehensive support for Bulgarian keywords, operators,
//! and language features in the Rust core implementation.
//!
//! # Features
//!
//! - Full Bulgarian keyword mapping
//! - Word-based operators (natural language)
//! - Unicode symbol support
//! - Python bindings for integration
//!
//! # Example
//!
//! ```rust
//! use zhar_core::bulgarian_support::BulgarianKeywords;
//!
//! let keywords = BulgarianKeywords::new();
//! assert!(keywords.is_keyword("ако"));
//! assert_eq!(keywords.get_keyword_token("ако"), Some(&"IF".to_string()));
//! ```

use pyo3::prelude::*;
use std::collections::HashMap;
use crate::unicode_utils::normalize_to_nfc;

/// Bulgarian keywords mapping
pub struct BulgarianKeywords {
    keywords: HashMap<String, String>,
    word_operators: HashMap<String, String>,
    unicode_symbols: HashMap<char, String>,
}

/// Keyword information structure
pub struct KeywordInfo {
    pub keyword_type: String,
    pub description: String,
    pub english_equivalent: String,
}

impl BulgarianKeywords {
    /// Create a new Bulgarian keywords instance
    ///
    /// Initializes all Bulgarian keywords, word operators, and Unicode symbols.
    ///
    /// # Returns
    ///
    /// A new `BulgarianKeywords` instance with all mappings initialized.
    pub fn new() -> Self {
        let mut keywords = HashMap::new();

        // Core keywords
        keywords.insert("ако".to_string(), "IF".to_string());
        keywords.insert("иначе".to_string(), "ELSE".to_string());
        keywords.insert("докато".to_string(), "WHILE".to_string());
        keywords.insert("за".to_string(), "FOR".to_string());
        keywords.insert("в".to_string(), "IN".to_string());
        keywords.insert("функция".to_string(), "FUNC".to_string());
        keywords.insert("връщай".to_string(), "RETURN".to_string());
        keywords.insert("край".to_string(), "END".to_string());

        // Logical operators
        keywords.insert("и".to_string(), "AND".to_string());
        keywords.insert("или".to_string(), "OR".to_string());
        keywords.insert("не".to_string(), "NOT".to_string());

        // Control structures
        keywords.insert("прекъсни".to_string(), "BREAK".to_string());
        keywords.insert("продължи".to_string(), "CONTINUE".to_string());
        keywords.insert("опитай".to_string(), "TRY".to_string());
        keywords.insert("хвани".to_string(), "CATCH".to_string());
        keywords.insert("накрая".to_string(), "FINALLY".to_string());
        keywords.insert("хвърли".to_string(), "THROW".to_string());

        // Modules
        keywords.insert("импортирай".to_string(), "IMPORT".to_string());
        keywords.insert("като".to_string(), "AS".to_string());
        keywords.insert("експортирай".to_string(), "EXPORT".to_string());

        // Types
        keywords.insert("цяло".to_string(), "INT".to_string());
        keywords.insert("реално".to_string(), "FLOAT".to_string());
        keywords.insert("низ".to_string(), "STRING".to_string());
        keywords.insert("булев".to_string(), "BOOL".to_string());
        keywords.insert("списък".to_string(), "LIST".to_string());
        keywords.insert("речник".to_string(), "DICT".to_string());
        keywords.insert("множество".to_string(), "SET".to_string());
        keywords.insert("кортеж".to_string(), "TUPLE".to_string());

        // Classes
        keywords.insert("клас".to_string(), "CLASS".to_string());
        keywords.insert("нов".to_string(), "NEW".to_string());
        keywords.insert("себе_си".to_string(), "SELF".to_string());
        keywords.insert("наследи".to_string(), "EXTENDS".to_string());

        // Variables
        keywords.insert("нека".to_string(), "LET".to_string());
        keywords.insert("константа".to_string(), "CONST".to_string());

        // Boolean values
        keywords.insert("истина".to_string(), "TRUE".to_string());
        keywords.insert("лъжа".to_string(), "FALSE".to_string());
        keywords.insert("неопределено".to_string(), "NULL".to_string());

        // I/O
        keywords.insert("печат".to_string(), "PRINT".to_string());
        keywords.insert("покажи".to_string(), "SHOW".to_string());
        keywords.insert("прочети".to_string(), "READ".to_string());

        // Word operators
        let mut word_operators = HashMap::new();
        word_operators.insert("плюс".to_string(), "+".to_string());
        word_operators.insert("минус".to_string(), "-".to_string());
        word_operators.insert("умножено_по".to_string(), "*".to_string());
        word_operators.insert("разделено_на".to_string(), "/".to_string());
        word_operators.insert("на_степен".to_string(), "**".to_string());
        word_operators.insert("равно_на".to_string(), "==".to_string());
        word_operators.insert("различно_от".to_string(), "!=".to_string());
        word_operators.insert("по_голямо_от".to_string(), ">".to_string());
        word_operators.insert("по_малко_от".to_string(), "<".to_string());
        word_operators.insert("по_голямо_или_равно_на".to_string(), ">=".to_string());
        word_operators.insert("по_малко_или_равно_на".to_string(), "<=".to_string());

        // Unicode symbols
        let mut unicode_symbols = HashMap::new();
        unicode_symbols.insert('π', "PI".to_string());
        unicode_symbols.insert('ℯ', "E".to_string());
        unicode_symbols.insert('∞', "INF".to_string());
        unicode_symbols.insert('≡', "==".to_string());
        unicode_symbols.insert('≠', "!=".to_string());
        unicode_symbols.insert('≤', "<=".to_string());
        unicode_symbols.insert('≥', ">=".to_string());
        unicode_symbols.insert('√', "SQRT".to_string());
        unicode_symbols.insert('∑', "SUM".to_string());
        unicode_symbols.insert('∏', "PROD".to_string());

        Self {
            keywords,
            word_operators,
            unicode_symbols,
        }
    }

    /// Check if a word is a Bulgarian keyword
    /// 
    /// Ключовите думи се нормализират до NFC преди проверка.
    pub fn is_keyword(&self, word: &str) -> bool {
        let normalized = normalize_to_nfc(word);
        self.keywords.contains_key(&normalized)
    }

    /// Get keyword token type
    /// 
    /// Ключовите думи се нормализират до NFC преди проверка.
    pub fn get_keyword_token(&self, word: &str) -> Option<&String> {
        let normalized = normalize_to_nfc(word);
        self.keywords.get(&normalized)
    }

    /// Check if a word is a word operator
    pub fn is_word_operator(&self, word: &str) -> bool {
        self.word_operators.contains_key(word)
    }

    /// Get word operator symbol
    pub fn get_word_operator(&self, word: &str) -> Option<&String> {
        self.word_operators.get(word)
    }

    /// Check if a character is a Unicode symbol
    pub fn is_unicode_symbol(&self, ch: char) -> bool {
        self.unicode_symbols.contains_key(&ch)
    }

    /// Get Unicode symbol token
    pub fn get_unicode_symbol(&self, ch: char) -> Option<&String> {
        self.unicode_symbols.get(&ch)
    }

    /// Get all keywords
    pub fn get_all_keywords(&self) -> &HashMap<String, String> {
        &self.keywords
    }

    /// Get all word operators
    pub fn get_all_word_operators(&self) -> &HashMap<String, String> {
        &self.word_operators
    }

    /// Get all Unicode symbols
    pub fn get_all_unicode_symbols(&self) -> &HashMap<char, String> {
        &self.unicode_symbols
    }

    /// Check if a word is an operator (word operator or keyword operator)
    pub fn is_operator(&self, word: &str) -> bool {
        self.is_word_operator(word) || self.is_keyword(word)
    }

    /// Get all keywords as a vector of strings
    pub fn get_keywords(&self) -> Vec<String> {
        self.keywords.keys().cloned().collect()
    }

    /// Get all operators as a vector of strings
    pub fn get_operators(&self) -> Vec<String> {
        self.word_operators.keys().cloned().collect()
    }

    /// Translate English keyword to Bulgarian
    pub fn translate_from_english(&self, english: &str) -> Option<String> {
        // Reverse lookup: find Bulgarian keyword for English token
        self.keywords.iter()
            .find(|(_, token)| token == &english)
            .map(|(bg, _)| bg.clone())
    }

    /// Translate Bulgarian keyword to English
    pub fn translate_to_english(&self, bulgarian: &str) -> Option<String> {
        let normalized = normalize_to_nfc(bulgarian);
        self.keywords.get(&normalized).cloned()
    }

    /// Validate Bulgarian identifier
    pub fn is_valid_identifier(&self, name: &str) -> bool {
        use crate::unicode_utils::{is_unicode_identifier_start, is_unicode_identifier_continue};
        
        if name.is_empty() {
            return false;
        }
        
        let mut chars = name.chars();
        if let Some(first) = chars.next() {
            if !is_unicode_identifier_start(first) {
                return false;
            }
            chars.all(|c| is_unicode_identifier_continue(c))
        } else {
            false
        }
    }

    /// Get keyword information
    pub fn keyword_info(&self, keyword: &str) -> Option<KeywordInfo> {
        let normalized = normalize_to_nfc(keyword);
        
        if let Some(english) = self.keywords.get(&normalized) {
            let keyword_type = if self.is_keyword(&normalized) {
                "keyword".to_string()
            } else if self.is_word_operator(&normalized) {
                "operator".to_string()
            } else {
                "unknown".to_string()
            };
            
            Some(KeywordInfo {
                keyword_type,
                description: format!("Bulgarian keyword: {}", normalized),
                english_equivalent: english.clone(),
            })
        } else {
            None
        }
    }
}

impl Default for BulgarianKeywords {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_bulgarian_keywords() {
        let keywords = BulgarianKeywords::new();

        // Test core keywords
        assert!(keywords.is_keyword("ако"));
        assert!(keywords.is_keyword("функция"));
        assert!(keywords.is_keyword("импортирай"));

        // Test word operators
        assert!(keywords.is_word_operator("плюс"));
        assert!(keywords.is_word_operator("равно_на"));

        // Test Unicode symbols
        assert!(keywords.is_unicode_symbol('π'));
        assert!(keywords.is_unicode_symbol('∞'));

        // Test non-keywords
        assert!(!keywords.is_keyword("променлива"));
    }
}

/// Bulgarian language tokenizer helper
pub struct BulgarianTokenizer {
    keywords: BulgarianKeywords,
}

impl BulgarianTokenizer {
    pub fn new() -> Self {
        Self {
            keywords: BulgarianKeywords::new(),
        }
    }

    /// Tokenize Bulgarian identifier or keyword
    pub fn tokenize_identifier(&self, word: &str) -> String {
        if self.keywords.is_keyword(word) {
            self.keywords.get_keyword_token(word).unwrap().clone()
        } else if self.keywords.is_word_operator(word) {
            format!("OP_{}", self.keywords.get_word_operator(word).unwrap())
        } else {
            format!("IDENT_{}", word)
        }
    }

    /// Check if identifier is Bulgarian
    pub fn is_bulgarian_identifier(&self, word: &str) -> bool {
        // Check if contains Cyrillic characters
        word.chars().any(|c| ('\u{0400}'..='\u{04FF}').contains(&c))
    }
}

impl Default for BulgarianTokenizer {
    fn default() -> Self {
        Self::new()
    }
}

/// Python bindings for Bulgarian support
#[pyclass]
pub struct PyBulgarianKeywords {
    keywords: BulgarianKeywords,
}

#[pymethods]
impl PyBulgarianKeywords {
    #[new]
    fn new() -> Self {
        Self {
            keywords: BulgarianKeywords::new(),
        }
    }

    /// Check if word is a keyword
    fn is_keyword(&self, word: &str) -> bool {
        self.keywords.is_keyword(word)
    }

    /// Get keyword token
    fn get_keyword_token(&self, word: &str) -> Option<String> {
        self.keywords.get_keyword_token(word).cloned()
    }

    /// Check if word is a word operator
    fn is_word_operator(&self, word: &str) -> bool {
        self.keywords.is_word_operator(word)
    }

    /// Get word operator symbol
    fn get_word_operator(&self, word: &str) -> Option<String> {
        self.keywords.get_word_operator(word).cloned()
    }

    /// Get all keywords count
    fn get_keywords_count(&self) -> usize {
        self.keywords.get_all_keywords().len()
    }

    /// Get all word operators count
    fn get_word_operators_count(&self) -> usize {
        self.keywords.get_all_word_operators().len()
    }
}

/// Create Bulgarian keywords instance
#[pyfunction]
pub fn create_bulgarian_keywords() -> PyResult<PyBulgarianKeywords> {
    Ok(PyBulgarianKeywords::new())
}
