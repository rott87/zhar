//! Code actions handler за LSP с quick fixes за ЖАР код.
//!
//! Този модул предоставя code actions за:
//! - Поправка на липсващи `край`
//! - Поправка на типови грешки
//! - Добавяне на липсващи параметри
//! - Импортиране на липсващи модули

use tower_lsp::lsp_types::*;
use std::collections::HashMap;

/// Code action handler
pub struct CodeActionsHandler {
    /// Code actions по URI
    actions: HashMap<String, Vec<CodeAction>>,
}

impl CodeActionsHandler {
    /// Създава нов code actions handler
    pub fn new() -> Self {
        Self {
            actions: HashMap::new(),
        }
    }
    
    /// Генерира code actions за документ
    pub fn generate_code_actions(
        &mut self,
        uri: String,
        diagnostics: &[Diagnostic],
        text: &str,
    ) -> Vec<CodeAction> {
        let mut actions = Vec::new();
        
        for diagnostic in diagnostics {
            // Добавяне на URI към diagnostic data за code actions
            let mut diagnostic_with_uri = diagnostic.clone();
            if diagnostic_with_uri.data.is_none() {
                diagnostic_with_uri.data = Some(serde_json::json!({
                    "uri": uri
                }));
            } else if let Some(data) = &mut diagnostic_with_uri.data {
                data["uri"] = serde_json::Value::String(uri.clone());
            }
            
            // Генериране на code actions базирани на diagnostic код
            match diagnostic.code.as_ref() {
                Some(NumberOrString::String(code)) => {
                    match code.as_str() {
                        "PARSE_MISSING_END" | "PARSE_ERROR" => {
                            // Поправка на липсващ `край` или други parse грешки
                            if let Some(fix) = self.fix_missing_end(&diagnostic_with_uri, text) {
                                actions.push(fix);
                            }
                        }
                        "TYPE_MISMATCH" | "TYPE_ERROR" => {
                            // Поправка на типова грешка
                            if let Some(fix) = self.fix_type_error(&diagnostic_with_uri, text) {
                                actions.push(fix);
                            }
                        }
                        "UNDEFINED_VARIABLE" | "RESOLVE_UNDEFINED_NAME" => {
                            // Поправка на недефинирана променлива
                            if let Some(fix) = self.fix_undefined_variable(&diagnostic_with_uri, text) {
                                actions.push(fix);
                            }
                        }
                        "MISSING_PARAMETER" => {
                            // Добавяне на липсващ параметър
                            if let Some(fix) = self.fix_missing_parameter(&diagnostic_with_uri, text) {
                                actions.push(fix);
                            }
                        }
                        _ => {}
                    }
                }
                _ => {}
            }
        }
        
        self.actions.insert(uri, actions.clone());
        actions
    }
    
    /// Поправка на липсващ `край`
    fn fix_missing_end(&self, diagnostic: &Diagnostic, text: &str) -> Option<CodeAction> {
        // Намиране на позицията където трябва да се добави `край`
        let _range = diagnostic.range.clone();
        
        // Намиране на URI от diagnostic data или от контекста
        // За сега използваме празен URI - в бъдеще трябва да се подава от контекста
        let uri_str = diagnostic
            .data
            .as_ref()
            .and_then(|d| {
                if let Some(json_value) = d.get("uri") {
                    json_value.as_str().map(|s| s.to_string())
                } else {
                    None
                }
            });
        
        // Ако няма URI в diagnostic data, не можем да създадем code action
        let uri = uri_str.and_then(|u| u.parse().ok())?;
        
        // Намиране на последния ред на документа
        let lines: Vec<&str> = text.lines().collect();
        let last_line = if lines.is_empty() { 0 } else { (lines.len() - 1) as u32 };
        
        Some(CodeAction {
            title: "Добави липсващо 'край'".to_string(),
            kind: Some(CodeActionKind::QUICKFIX),
            diagnostics: Some(vec![diagnostic.clone()]),
            edit: Some(WorkspaceEdit {
                changes: Some({
                    let mut changes = HashMap::new();
                    changes.insert(
                        uri,
                        vec![TextEdit {
                            range: Range {
                                start: Position {
                                    line: last_line,
                                    character: 0,
                                },
                                end: Position {
                                    line: last_line,
                                    character: 0,
                                },
                            },
                            new_text: "\nкрай".to_string(),
                        }],
                    );
                    changes
                }),
                document_changes: None,
                change_annotations: None,
            }),
            command: None,
            is_preferred: Some(true),
            disabled: None,
            data: None,
        })
    }
    
    /// Поправка на типова грешка
    fn fix_type_error(&self, _diagnostic: &Diagnostic, _text: &str) -> Option<CodeAction> {
        // TODO: Имплементирай поправка на типова грешка
        // Може да предлага конвертиране на типове или поправка на израза
        None
    }
    
    /// Поправка на недефинирана променлива
    fn fix_undefined_variable(&self, _diagnostic: &Diagnostic, _text: &str) -> Option<CodeAction> {
        // TODO: Имплементирай поправка на недефинирана променлива
        // Може да предлага добавяне на декларация или импорт
        None
    }
    
    /// Поправка на липсващ параметър
    fn fix_missing_parameter(&self, _diagnostic: &Diagnostic, _text: &str) -> Option<CodeAction> {
        // TODO: Имплементирай поправка на липсващ параметър
        // Може да предлага добавяне на параметър в дефиницията на функцията
        None
    }
    
    /// Връща code actions за URI
    pub fn get_code_actions(&self, uri: &str) -> Vec<CodeAction> {
        self.actions.get(uri).cloned().unwrap_or_default()
    }
    
    /// Изчиства code actions за URI
    pub fn clear_code_actions(&mut self, uri: &str) {
        self.actions.remove(uri);
    }
}

impl Default for CodeActionsHandler {
    fn default() -> Self {
        Self::new()
    }
}

