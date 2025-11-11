//! Diagnostics handler за LSP с български съобщения за грешки.

use tower_lsp::lsp_types::*;
use std::collections::HashMap;
use crate::parser_bridge::ErrorInfo;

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
    pub fn generate_diagnostics(&mut self, uri: String, errors: Vec<ErrorInfo>) {
        let diagnostics: Vec<Diagnostic> = errors
            .into_iter()
            .map(|err| self.error_to_diagnostic(err))
            .collect();
        
        self.diagnostics.insert(uri, diagnostics);
    }
    
    /// Конвертира парсер грешка към LSP Diagnostic
    fn error_to_diagnostic(&self, error: ErrorInfo) -> Diagnostic {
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
            severity: Some(DiagnosticSeverity::ERROR),
            code: Some(NumberOrString::String(error.code)),
            code_description: None,
            source: Some("ЖАР парсер".to_string()),
            message: error.message_bg.clone().unwrap_or(error.message),
            related_information: None,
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
}

impl Default for DiagnosticsHandler {
    fn default() -> Self {
        Self::new()
    }
}


