//! Diagnostics handler за LSP с български съобщения за грешки.
//!
//! Този модул валидира че всички граматични конструкции са разпознати
//! и не генерират "unknown construct" грешки (0 unknown construct goal).

use tower_lsp::lsp_types::*;
use std::collections::HashMap;
use crate::parser_bridge::ErrorInfo;
use crate::grammar_validation::{validate_no_unknown_constructs, get_grammar_stats};

/// Diagnostic handler с български съобщения
pub struct DiagnosticsHandler {
    diagnostics: HashMap<String, Vec<Diagnostic>>,
}

impl DiagnosticsHandler {
    pub fn new() -> Self {
        Self {
            diagnostics: HashMap::new(),
        }
    }
    
    /// Генерира diagnostics от парсер грешки
    /// Валидира че няма "unknown construct" грешки (0 unknown construct goal)
    pub fn generate_diagnostics(&mut self, uri: String, errors: Vec<ErrorInfo>) {
        // Парсиране на URI за използване в related information
        let uri_parsed = uri.parse().ok();
        // Валидация за 0 unknown construct с grammar validation модула
        let has_unknown_constructs = !validate_no_unknown_constructs(&errors);
        
        if has_unknown_constructs {
            // Логиране на unknown construct грешки (за debugging)
            // В production това не трябва да се случва - всички конструкции трябва да са разпознати
            let unknown_construct_errors: Vec<&ErrorInfo> = errors.iter()
                .filter(|err| {
                    let code_upper = err.code.to_uppercase();
                    let message_lower = err.message.to_lowercase();
                    (code_upper.contains("UNKNOWN") && code_upper != "PARSE_ERROR") ||
                    message_lower.contains("unknown construct") ||
                    message_lower.contains("неизвестна конструкция")
                })
                .collect();
            
            if !unknown_construct_errors.is_empty() {
                let (total, key) = get_grammar_stats();
                eprintln!("⚠️  Unknown construct detected in {}: {} errors (Grammar: {} total, {} key constructs)", 
                    uri, unknown_construct_errors.len(), total, key);
                for err in &unknown_construct_errors {
                    eprintln!("   - {}: {} (line {}, col {})", err.code, err.message, err.line, err.column);
                }
            }
        }
        
        let diagnostics: Vec<Diagnostic> = errors
            .into_iter()
            .map(|err| self.error_to_diagnostic_with_uri(err, uri_parsed.as_ref()))
            .collect();
        
        self.diagnostics.insert(uri, diagnostics);
    }
    
    /// Конвертира парсер грешка към LSP Diagnostic
    fn error_to_diagnostic(&self, error: ErrorInfo) -> Diagnostic {
        self.error_to_diagnostic_with_uri(error, None)
    }
    
    /// Конвертира парсер грешка към LSP Diagnostic с URI за related information
    fn error_to_diagnostic_with_uri(&self, error: ErrorInfo, uri: Option<&tower_lsp::lsp_types::Url>) -> Diagnostic {
        // Определяне на severity според код на грешката
        let severity = match error.code.as_str() {
            "LEX_ERROR" | "PARSE_ERROR" => DiagnosticSeverity::ERROR,
            "TYPE_ERROR" | "TYPE_MISMATCH" | "UNDEFINED_VARIABLE" => DiagnosticSeverity::ERROR,
            "RESOLVE_UNDEFINED_NAME" | "RESOLVE_DUPLICATE_DECL" => DiagnosticSeverity::ERROR,
            "WARNING" => DiagnosticSeverity::WARNING,
            _ => DiagnosticSeverity::ERROR,
        };
        
        // Определяне на source според тип на грешката
        let source = if error.code.starts_with("LEX_") {
            "ЖАР лексер"
        } else if error.code.starts_with("PARSE_") {
            "ЖАР парсер"
        } else if error.code.starts_with("TYPE_") {
            "ЖАР типова проверка"
        } else if error.code.starts_with("RESOLVE_") {
            "ЖАР резолвер"
        } else {
            "ЖАР"
        };
        
        // Добавяне на suggestion като related information
        let related_information = if let Some(suggestion) = error.suggestion.as_ref() {
            let suggestion_uri = uri.cloned().unwrap_or_else(|| tower_lsp::lsp_types::Url::parse("file:///").unwrap());
            Some(vec![DiagnosticRelatedInformation {
                location: Location {
                    uri: suggestion_uri,
                    range: Range {
                        start: Position {
                            line: error.line.saturating_sub(1) as u32,
                            character: error.column.saturating_sub(1) as u32,
                        },
                        end: Position {
                            line: error.line.saturating_sub(1) as u32,
                            character: (error.column + error.length.unwrap_or(1)).saturating_sub(1) as u32,
                        },
                    },
                },
                message: format!("Предложение: {}", suggestion),
            }])
        } else {
            None
        };
        
        Diagnostic {
            range: Range {
                start: Position {
                    line: error.line.saturating_sub(1) as u32,
                    character: error.column.saturating_sub(1) as u32,
                },
                end: Position {
                    line: error.line.saturating_sub(1) as u32,
                    character: (error.column + error.length.unwrap_or(1)).saturating_sub(1) as u32,
                },
            },
            severity: Some(severity),
            code: Some(NumberOrString::String(error.code)),
            code_description: None,
            source: Some(source.to_string()),
            message: error.message_bg.clone().unwrap_or(error.message),
            related_information,
            tags: None,
            data: None,
        }
    }
    
    /// Връща diagnostics за URI
    pub fn get_diagnostics(&self, uri: &str) -> Vec<Diagnostic> {
        self.diagnostics.get(uri).cloned().unwrap_or_default()
    }
    
    /// Изчиства diagnostics за URI
    pub fn clear_diagnostics(&mut self, uri: &str) {
        self.diagnostics.remove(uri);
    }
    
    /// Проверява дали има unknown construct грешки
    pub fn has_unknown_constructs(&self, uri: &str) -> bool {
        if let Some(diags) = self.diagnostics.get(uri) {
            diags.iter().any(|diag| {
                if let Some(NumberOrString::String(code)) = &diag.code {
                    code.contains("UNKNOWN") || code == "UNKNOWN_ERROR"
                } else {
                    false
                }
            })
        } else {
            false
        }
    }
}

impl Default for DiagnosticsHandler {
    fn default() -> Self {
        Self::new()
    }
}


