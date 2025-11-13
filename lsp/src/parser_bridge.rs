//! Bridge между Python парсера/v3 ядро и Rust LSP сървъра.
//!
//! Този модул предоставя интерфейс за извикване на Python парсера или v3 C++ ядро от Rust
//! за генериране на syntax tokens и diagnostics.
//!
//! Приоритет: v3 ядро (ако е налично) > Python парсер (fallback)

use std::process::Command;
use serde::{Deserialize, Serialize};
use crate::v3_bridge::V3Bridge;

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

/// Bridge към Python парсера или v3 ядро
pub struct ParserBridge {
    v3_bridge: V3Bridge,
    use_v3: bool,
}

impl ParserBridge {
    /// Създава нов ParserBridge
    pub fn new() -> Self {
        let v3_bridge = V3Bridge::new();
        let use_v3 = v3_bridge.is_available();
        
        Self {
            v3_bridge,
            use_v3,
        }
    }
    
    /// Парсира код и връща tokens и errors
    /// Използва v3 ядро ако е налично, иначе fallback към Python парсер
    pub fn parse(&self, code: &str) -> Result<ParseResult, String> {
        // Първо опитай v3 ядро
        if self.use_v3 {
            match self.parse_v3(code) {
                Ok(result) => return Ok(result),
                Err(e) => {
                    // Fallback към Python ако v3 не работи
                    eprintln!("⚠️  v3 parse failed: {}, falling back to Python parser", e);
                }
            }
        }
        
        // Fallback към Python скрипт за парсиране
        self.parse_python(code)
    }
    
    /// Парсира чрез v3 ядро
    fn parse_v3(&self, code: &str) -> Result<ParseResult, String> {
        // Лексиране
        let tokens_result = self.v3_bridge.lex(code);
        let tokens = match tokens_result {
            Ok(v3_tokens) => v3_tokens.into_iter()
                .map(|t| t.into())
                .collect(),
            Err(e) => {
                return Ok(ParseResult {
                    success: false,
                    tokens: vec![],
                    errors: vec![e.into()],
                    symbols: vec![],
                    ast: None,
                });
            }
        };
        
        // Парсиране
        let ast_result = self.v3_bridge.parse(code);
        let errors = match ast_result {
            Ok(_) => vec![],
            Err(e) => vec![e.into()],
        };
        
        Ok(ParseResult {
            success: errors.is_empty(),
            tokens,
            errors,
            symbols: vec![], // TODO: Извличане на symbols от v3 AST
            ast: None, // TODO: Сериализация на v3 AST
        })
    }
    
    /// Парсира чрез Python парсер (fallback)
    fn parse_python(&self, code: &str) -> Result<ParseResult, String> {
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
    
}

impl Default for ParserBridge {
    fn default() -> Self {
        Self::new()
    }
}

