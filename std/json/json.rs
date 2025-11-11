//! JSON операции
//!
//! Стабилен API v1.0.0

use std::collections::HashMap;

/// Чете JSON низ
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека данни = json.чети("{'а':1}")
/// ```
pub fn чети(json_str: &str) -> Result<HashMap<String, serde_json::Value>, String> {
    serde_json::from_str(json_str)
        .map_err(|e| format!("Грешка при парсиране на JSON: {}", e))
}

/// Записва данни като JSON
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека json_str = json.пиши({'а': 1, 'б': 2})
/// ```
pub fn пиши(data: &HashMap<String, serde_json::Value>) -> Result<String, String> {
    serde_json::to_string(data)
        .map_err(|e| format!("Грешка при сериализация на JSON: {}", e))
}

/// Чете TOML низ
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека данни = toml.чети("а = 1")
/// ```
pub fn toml_чети(toml_str: &str) -> Result<HashMap<String, toml::Value>, String> {
    toml::from_str(toml_str)
        .map_err(|e| format!("Грешка при парсиране на TOML: {}", e))
}

