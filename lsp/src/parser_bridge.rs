//! Bridge между Python парсера и Rust LSP сървъра.
//!
//! Този модул предоставя интерфейс за извикване на Python парсера от Rust
//! за генериране на syntax tokens и diagnostics.

use std::process::Command;
use serde::{Deserialize, Serialize};

/// Резултат от парсиране
#[derive(Debug, Serialize, Deserialize)]
pub struct ParseResult {
    pub success: bool,
    pub tokens: Vec<TokenInfo>,
    pub errors: Vec<ErrorInfo>,
    #[serde(default)]
    pub symbols: Vec<SymbolInfo>,
    #[serde(default)]
    pub ast: Option<serde_json::Value>,
}

/// Информация за символ
#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct SymbolInfo {
    pub name: String,
    pub kind: String, // "function", "variable", "parameter", "constant"
    pub line: usize,
    pub column: usize,
    pub length: usize,
    #[serde(default)]
    pub symbol_type: Option<String>,
    #[serde(default)]
    pub documentation: Option<String>,
}

/// Информация за токен
#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct TokenInfo {
    pub line: usize,
    pub column: usize,
    pub length: usize,
    pub kind: String,
    pub value: String,
}

/// Информация за грешка
#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct ErrorInfo {
    pub line: usize,
    pub column: usize,
    pub length: Option<usize>,
    pub code: String,
    pub message: String,
    pub message_bg: Option<String>,
    #[serde(default)]
    pub suggestion: Option<String>,
}

/// Bridge към Python парсера
pub struct ParserBridge;

impl ParserBridge {
    /// Парсира код и връща tokens и errors
    pub fn parse(&self, code: &str) -> Result<ParseResult, String> {
        // Извикване на Python скрипт за парсиране
        let script_path = std::env::current_dir()
            .ok()
            .and_then(|dir| {
                let script = dir.join("lsp/scripts/parse_for_lsp.py");
                if script.exists() {
                    Some(script)
                } else {
                    // Fallback към родителска директория
                    dir.parent()
                        .map(|p| p.join("lsp/scripts/parse_for_lsp.py"))
                }
            })
            .ok_or_else(|| "Could not find parse_for_lsp.py".to_string())?;
        
        let output = Command::new("python3")
            .arg(script_path.to_str().unwrap())
            .arg(code)
            .output()
            .map_err(|e| format!("Failed to execute Python parser: {}", e))?;
        
        if !output.status.success() {
            return Err(format!(
                "Python parser failed: {}",
                String::from_utf8_lossy(&output.stderr)
            ));
        }
        
        let result_str = String::from_utf8(output.stdout)
            .map_err(|e| format!("Invalid UTF-8 in parser output: {}", e))?;
        
        serde_json::from_str(&result_str)
            .map_err(|e| format!("Failed to parse JSON: {}", e))
    }
    
    /// Парсира код чрез Python скрипт
    #[allow(dead_code)]
    fn parse_via_python(&self, _code: &str) -> Result<ParseResult, String> {
        // TODO: Реализирай извикване на Python парсера
        // Може да се използва subprocess или FFI
        Err("Not implemented".to_string())
    }
}

