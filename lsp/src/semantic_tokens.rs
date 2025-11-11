//! Semantic tokens handler за LSP syntax highlighting.

use std::collections::HashMap;
use crate::parser_bridge::TokenInfo;

/// Semantic tokens handler
pub struct SemanticTokensHandler {
    tokens_cache: HashMap<String, Vec<SemanticToken>>,
}

impl SemanticTokensHandler {
    pub fn new() -> Self {
        Self {
            tokens_cache: HashMap::new(),
        }
    }
    
    /// Генерира semantic tokens от парсер токени
    pub fn generate_tokens(&mut self, uri: String, parser_tokens: Vec<TokenInfo>) {
        let semantic_tokens: Vec<SemanticToken> = parser_tokens
            .into_iter()
            .map(|token| self.parser_token_to_semantic(token))
            .collect();
        
        self.tokens_cache.insert(uri, semantic_tokens);
    }
    
    /// Конвертира парсер токен към LSP SemanticToken
    fn parser_token_to_semantic(&self, token: TokenInfo) -> SemanticToken {
        let token_kind = self.parse_token_kind(&token.kind);
        SemanticToken {
            delta_line: token.line.saturating_sub(1) as u32,
            delta_start: token.column.saturating_sub(1) as u32,
            length: token.length as u32,
            token_type: self.token_kind_to_lsp_type(token_kind),
            token_modifiers_bitset: self.token_modifiers(token_kind),
        }
    }
    
    /// Парсира token kind string към TokenKind enum
    fn parse_token_kind(&self, kind_str: &str) -> TokenKind {
        match kind_str {
            "keyword" => TokenKind::Keyword,
            "string" => TokenKind::String,
            "number" => TokenKind::Number,
            "variable" => TokenKind::Identifier,
            "operator" => TokenKind::Operator,
            "punctuation" => TokenKind::Punctuation,
            "comment" => TokenKind::Comment,
            "type" => TokenKind::Type,
            _ => TokenKind::Unknown,
        }
    }
    
    /// Мапира token kind към LSP SemanticTokenType
    fn token_kind_to_lsp_type(&self, kind: TokenKind) -> u32 {
        match kind {
            TokenKind::Keyword => 0, // KEYWORD
            TokenKind::String => 1,  // STRING
            TokenKind::Number => 2,  // NUMBER
            TokenKind::Identifier => 3, // VARIABLE
            TokenKind::Operator => 4, // OPERATOR
            TokenKind::Punctuation => 5, // PUNCTUATION
            TokenKind::Comment => 6, // COMMENT
            TokenKind::Type => 7, // TYPE
            _ => 8, // DEFAULT
        }
    }
    
    /// Връща token modifiers
    fn token_modifiers(&self, kind: TokenKind) -> u32 {
        match kind {
            TokenKind::Keyword => 0, // Няма модификатори за keywords
            TokenKind::Type => 1, // TYPE modifier
            _ => 0,
        }
    }
    
    /// Връща semantic tokens за URI
    pub fn get_tokens(&self, uri: &str) -> Vec<SemanticToken> {
        self.tokens_cache.get(uri).cloned().unwrap_or_default()
    }
    
    /// Изчиства tokens за URI
    pub fn clear_tokens(&mut self, uri: &str) {
        self.tokens_cache.remove(uri);
    }
}

impl Default for SemanticTokensHandler {
    fn default() -> Self {
        Self::new()
    }
}

/// Token kind enumeration
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TokenKind {
    Keyword,
    String,
    Number,
    Identifier,
    Operator,
    Punctuation,
    Comment,
    Type,
    Unknown,
}

/// LSP SemanticToken структура
#[derive(Debug, Clone)]
pub struct SemanticToken {
    pub delta_line: u32,
    pub delta_start: u32,
    pub length: u32,
    pub token_type: u32,
    pub token_modifiers_bitset: u32,
}

