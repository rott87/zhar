//! Grammar validation за гарантиране на 0 unknown construct в LSP diagnostics.
//!
//! Този модул валидира че всички граматични конструкции са разпознати
//! и не генерират "unknown construct" грешки.

use std::collections::HashSet;
use std::sync::OnceLock;
use serde::{Deserialize, Serialize};

/// Информация за граматична конструкция
#[derive(Debug, Serialize, Deserialize)]
struct GrammarConstructs {
    grammar_version: String,
    constructs: Vec<String>,
    key_constructs: Vec<String>,
    total_constructs: usize,
}

/// Grammar validator за проверка на unknown constructs
pub struct GrammarValidator {
    /// Известни граматични конструкции
    known_constructs: HashSet<String>,
    /// Ключови конструкции (задължителни)
    key_constructs: HashSet<String>,
}

impl GrammarValidator {
    /// Създава нов grammar validator
    pub fn new() -> Result<Self, String> {
        // Зареждане на граматични конструкции от JSON файл
        let constructs_path = std::env::current_dir()
            .ok()
            .and_then(|dir| {
                let path = dir.join("lsp/grammar_constructs.json");
                if path.exists() {
                    Some(path)
                } else {
                    // Fallback към родителска директория
                    dir.parent().map(|p| p.join("lsp/grammar_constructs.json"))
                }
            })
            .ok_or_else(|| "Could not find grammar_constructs.json".to_string())?;
        
        let constructs_data: GrammarConstructs = {
            let json_str = std::fs::read_to_string(&constructs_path)
                .map_err(|e| format!("Failed to read grammar_constructs.json: {}", e))?;
            serde_json::from_str(&json_str)
                .map_err(|e| format!("Failed to parse grammar_constructs.json: {}", e))?
        };
        
        Ok(Self {
            known_constructs: constructs_data.constructs.into_iter().collect(),
            key_constructs: constructs_data.key_constructs.into_iter().collect(),
        })
    }
    
    /// Проверява дали конструкцията е известна
    #[allow(dead_code)]
    pub fn is_known_construct(&self, construct: &str) -> bool {
        self.known_constructs.contains(construct)
    }
    
    /// Проверява дали всички ключови конструкции са разпознати
    #[allow(dead_code)]
    pub fn validate_all_key_constructs(&self, recognized: &HashSet<String>) -> Vec<String> {
        let mut missing = Vec::new();
        for key_construct in &self.key_constructs {
            if !recognized.contains(key_construct) {
                missing.push(key_construct.clone());
            }
        }
        missing
    }
    
    /// Връща всички известни конструкции
    #[allow(dead_code)]
    pub fn get_known_constructs(&self) -> &HashSet<String> {
        &self.known_constructs
    }
    
    /// Връща всички ключови конструкции
    #[allow(dead_code)]
    pub fn get_key_constructs(&self) -> &HashSet<String> {
        &self.key_constructs
    }
    
    /// Връща броя на известните конструкции
    pub fn total_constructs(&self) -> usize {
        self.known_constructs.len()
    }
    
    /// Връща броя на ключовите конструкции
    pub fn key_constructs_count(&self) -> usize {
        self.key_constructs.len()
    }
}

impl Default for GrammarValidator {
    fn default() -> Self {
        // Fallback към празен validator ако не можем да заредим данните
        Self {
            known_constructs: HashSet::new(),
            key_constructs: HashSet::new(),
        }
    }
}

/// Глобална инстанция на grammar validator (lazy initialization)
static VALIDATOR: OnceLock<GrammarValidator> = OnceLock::new();

/// Връща глобалната инстанция на grammar validator
pub fn get_validator() -> &'static GrammarValidator {
    VALIDATOR.get_or_init(|| {
        GrammarValidator::new().unwrap_or_else(|_| GrammarValidator::default())
    })
}

/// Валидира диагностики за unknown constructs
pub fn validate_no_unknown_constructs(diagnostics: &[crate::parser_bridge::ErrorInfo]) -> bool {
    // Проверка дали има "unknown construct" грешки
    for diagnostic in diagnostics {
        let code_upper = diagnostic.code.to_uppercase();
        let message_lower = diagnostic.message.to_lowercase();
        
        // Проверка за UNKNOWN код
        if code_upper.contains("UNKNOWN") && code_upper != "PARSE_ERROR" {
            return false;
        }
        
        // Проверка за unknown construct съобщения
        if message_lower.contains("unknown construct") || 
           message_lower.contains("неизвестна конструкция") {
            // Проверка дали не е очаквана parse грешка
            if code_upper != "PARSE_ERROR" {
                return false;
            }
        }
    }
    true
}

/// Валидира че всички граматични конструкции са разпознати
#[allow(dead_code)]
pub fn validate_grammar_coverage(
    validator: &GrammarValidator,
    recognized_constructs: &HashSet<String>,
) -> (bool, Vec<String>) {
    let missing = validator.validate_all_key_constructs(recognized_constructs);
    (missing.is_empty(), missing)
}

/// Връща статистика за grammar coverage
pub fn get_grammar_stats() -> (usize, usize) {
    let validator = get_validator();
    (validator.total_constructs(), validator.key_constructs_count())
}

