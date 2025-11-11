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

/// Completion handler
pub struct CompletionHandler;

impl CompletionHandler {
    pub fn new() -> Self {
        Self
    }
    
    pub fn get_completions(&self, _uri: &str, _position: Position) -> Vec<CompletionItem> {
        // TODO: Implement completion logic
        vec![
            CompletionItem {
                label: "печат".to_string(),
                kind: Some(CompletionItemKind::FUNCTION),
                detail: Some("Печата стойност".to_string()),
                ..Default::default()
            },
            CompletionItem {
                label: "нека".to_string(),
                kind: Some(CompletionItemKind::KEYWORD),
                detail: Some("Декларира променлива".to_string()),
                ..Default::default()
            },
        ]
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

