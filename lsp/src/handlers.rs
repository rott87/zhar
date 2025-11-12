//! LSP handlers for ЖАР.

use tower_lsp::lsp_types::*;
use std::collections::HashMap;
pub use crate::diagnostics::DiagnosticsHandler;
pub use crate::semantic_tokens::SemanticTokensHandler;

/// Document handler
pub struct DocumentHandler {
    documents: HashMap<String, String>,
}

impl DocumentHandler {
    pub fn new() -> Self {
        Self {
            documents: HashMap::new(),
        }
    }
    
    pub fn update(&mut self, uri: String, text: String) {
        self.documents.insert(uri, text);
    }
    
    pub fn get(&self, uri: &str) -> Option<&String> {
        self.documents.get(uri)
    }
}

impl Default for DocumentHandler {
    fn default() -> Self {
        Self::new()
    }
}

/// Completion handler with Bulgarian keywords support
pub struct CompletionHandler {
    keywords: Vec<CompletionItem>,
    functions: Vec<CompletionItem>,
}

impl CompletionHandler {
    pub fn new() -> Self {
        // Bulgarian keywords
        let keywords = vec![
            ("ако", "Условен оператор - проверява условие"),
            ("иначе", "Алтернатива на ако"),
            ("тогава", "Следва условието в ако"),
            ("докато", "Цикъл - повтаря докато условие е истина"),
            ("за", "Цикъл - итерира през колекция"),
            ("в", "В цикъл - указва колекция"),
            ("функция", "Декларира функция"),
            ("връщай", "Връща стойност от функция"),
            ("край", "Завършва блок"),
            ("нека", "Декларира променлива"),
            ("константа", "Декларира константа"),
            ("и", "Логически оператор И"),
            ("или", "Логически оператор ИЛИ"),
            ("не", "Логически оператор НЕ"),
            ("истина", "Булева стойност истина"),
            ("лъжа", "Булева стойност лъжа"),
            ("клас", "Декларира клас"),
            ("нов", "Създава нова инстанция"),
            ("импортирай", "Импортира модул"),
        ];
        
        // Built-in functions
        let functions = vec![
            ("печат", "Печата стойност на конзолата"),
            ("покажи", "Показва стойност (алиас на печат)"),
            ("вход", "Чете вход от потребителя"),
            ("дължина", "Връща дължината на колекция"),
            ("тип", "Връща типа на стойност"),
            ("низ", "Конвертира към низ"),
            ("число", "Конвертира към число"),
            ("цяло", "Конвертира към цяло число"),
            ("реално", "Конвертира към реално число"),
            ("булев", "Конвертира към булева стойност"),
        ];
        
        Self {
            keywords: keywords.into_iter().map(|(label, detail)| {
                CompletionItem {
                    label: label.to_string(),
                    kind: Some(CompletionItemKind::KEYWORD),
                    detail: Some(detail.to_string()),
                    documentation: Some(Documentation::String(detail.to_string())),
                    ..Default::default()
                }
            }).collect(),
            functions: functions.into_iter().map(|(label, detail)| {
                CompletionItem {
                    label: label.to_string(),
                    kind: Some(CompletionItemKind::FUNCTION),
                    detail: Some(detail.to_string()),
                    documentation: Some(Documentation::String(detail.to_string())),
                    ..Default::default()
                }
            }).collect(),
        }
    }
    
    pub fn get_completions(&self, _uri: &str, _position: Position) -> Vec<CompletionItem> {
        // Return all completions (keywords + functions)
        let mut completions = Vec::new();
        completions.extend_from_slice(&self.keywords);
        completions.extend_from_slice(&self.functions);
        completions
    }
}

/// Hover handler
pub struct HoverHandler;

impl HoverHandler {
    pub fn new() -> Self {
        Self
    }
    
    pub fn get_hover(&self, _uri: &str, _position: Position) -> Option<Hover> {
        // TODO: Implement hover logic
        Some(Hover {
            contents: HoverContents::Scalar(MarkedString::String(
                "ЖАР keyword or identifier".to_string(),
            )),
            range: None,
        })
    }
}

