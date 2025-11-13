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
    fn fix_type_error(&self, diagnostic: &Diagnostic, text: &str) -> Option<CodeAction> {
        // Намиране на URI от diagnostic data
        let uri_str = diagnostic
            .data
            .as_ref()
            .and_then(|d| {
                if let Some(json_value) = d.get("uri") {
                    json_value.as_str().map(|s| s.to_string())
                } else {
                    None
                }
            })?;
        
        let uri = uri_str.parse().ok()?;
        let range = diagnostic.range.clone();
        
        // Извличане на типа на грешката от съобщението
        let message = diagnostic.message.clone();
        
        // Предлагане на конвертиране на типове базирано на съобщението
        // Например: "Очакван тип 'число', но получи 'низ'"
        let fix_text = if message.contains("число") && message.contains("низ") {
            // Конвертиране на низ към число
            let line_text = text.lines().nth(range.start.line as usize)?;
            let start_char = range.start.character as usize;
            let end_char = range.end.character as usize;
            
            if end_char <= line_text.len() && start_char < end_char {
                let expr = &line_text[start_char..end_char];
                format!("число({})", expr)
            } else {
                return None;
            }
        } else if message.contains("низ") && message.contains("число") {
            // Конвертиране на число към низ
            let line_text = text.lines().nth(range.start.line as usize)?;
            let start_char = range.start.character as usize;
            let end_char = range.end.character as usize;
            
            if end_char <= line_text.len() && start_char < end_char {
                let expr = &line_text[start_char..end_char];
                format!("низ({})", expr)
            } else {
                return None;
            }
        } else {
            return None;
        };
        
        Some(CodeAction {
            title: format!("Конвертирай тип: {}", fix_text),
            kind: Some(CodeActionKind::QUICKFIX),
            diagnostics: Some(vec![diagnostic.clone()]),
            edit: Some(WorkspaceEdit {
                changes: Some({
                    let mut changes = HashMap::new();
                    changes.insert(
                        uri,
                        vec![TextEdit {
                            range: range.clone(),
                            new_text: fix_text,
                        }],
                    );
                    changes
                }),
                document_changes: None,
                change_annotations: None,
            }),
            command: None,
            is_preferred: Some(false),
            disabled: None,
            data: None,
        })
    }
    
    /// Поправка на недефинирана променлива
    fn fix_undefined_variable(&self, diagnostic: &Diagnostic, text: &str) -> Option<CodeAction> {
        // Намиране на URI от diagnostic data
        let uri_str = diagnostic
            .data
            .as_ref()
            .and_then(|d| {
                if let Some(json_value) = d.get("uri") {
                    json_value.as_str().map(|s| s.to_string())
                } else {
                    None
                }
            })?;
        
        let uri = uri_str.parse().ok()?;
        let range = diagnostic.range.clone();
        
        // Извличане на името на променливата от съобщението
        let message = diagnostic.message.clone();
        let var_name = if let Some(start) = message.find("'") {
            if let Some(end) = message[start+1..].find("'") {
                &message[start+1..start+1+end]
            } else {
                return None;
            }
        } else {
            // Опитваме се да извлечем от range
            let line_text = text.lines().nth(range.start.line as usize)?;
            let start_char = range.start.character as usize;
            let end_char = range.end.character as usize;
            
            if end_char <= line_text.len() && start_char < end_char {
                &line_text[start_char..end_char]
            } else {
                return None;
            }
        };
        
        // Предлагане на добавяне на декларация
        let declaration = format!("нека {} = ", var_name);
        
        Some(CodeAction {
            title: format!("Добави декларация за '{}'", var_name),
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
                                    line: range.start.line,
                                    character: 0,
                                },
                                end: Position {
                                    line: range.start.line,
                                    character: 0,
                                },
                            },
                            new_text: format!("{}\n", declaration),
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
    
    /// Поправка на липсващ параметър
    fn fix_missing_parameter(&self, diagnostic: &Diagnostic, text: &str) -> Option<CodeAction> {
        // Намиране на URI от diagnostic data
        let uri_str = diagnostic
            .data
            .as_ref()
            .and_then(|d| {
                if let Some(json_value) = d.get("uri") {
                    json_value.as_str().map(|s| s.to_string())
                } else {
                    None
                }
            })?;
        
        let uri = uri_str.parse().ok()?;
        let range = diagnostic.range.clone();
        
        // Извличане на името на параметъра от съобщението
        let message = diagnostic.message.clone();
        let param_name = if let Some(start) = message.find("'") {
            if let Some(end) = message[start+1..].find("'") {
                &message[start+1..start+1+end]
            } else {
                return None;
            }
        } else {
            return None;
        };
        
        // Намиране на функцията където трябва да се добави параметърът
        // Търсим назад от позицията на грешката за дефиниция на функция
        let lines: Vec<&str> = text.lines().collect();
        let error_line = range.start.line as usize;
        
        // Търсим функция преди грешката
        for i in (0..error_line.min(lines.len())).rev() {
            let line = lines[i];
            if line.contains("функция") || line.contains("function") {
                // Намираме позицията на скобите
                if let Some(params_start) = line.find('(') {
                    if let Some(params_end) = line.find(')') {
                        // Добавяме параметър в списъка
                        let before_params = &line[..params_start+1];
                        let after_params = &line[params_end..];
                        
                        // Проверка дали вече има параметри
                        let params_content = &line[params_start+1..params_end];
                        let param_text = if params_content.trim().is_empty() {
                            param_name.to_string()
                        } else {
                            format!("{}, {}", params_content.trim(), param_name)
                        };
                        
                        let new_line = format!("{}{}{}", before_params, param_text, after_params);
                        
                        return Some(CodeAction {
                            title: format!("Добави параметър '{}'", param_name),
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
                                                    line: i as u32,
                                                    character: 0,
                                                },
                                                end: Position {
                                                    line: i as u32,
                                                    character: line.len() as u32,
                                                },
                                            },
                                            new_text: new_line,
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
                        });
                    }
                }
            }
        }
        
        None
    }
    
    /// Връща code actions за URI
    #[allow(dead_code)]
    pub fn get_code_actions(&self, uri: &str) -> Vec<CodeAction> {
        self.actions.get(uri).cloned().unwrap_or_default()
    }
    
    /// Изчиства code actions за URI
    #[allow(dead_code)]
    pub fn clear_code_actions(&mut self, uri: &str) {
        self.actions.remove(uri);
    }
}

impl Default for CodeActionsHandler {
    fn default() -> Self {
        Self::new()
    }
}

