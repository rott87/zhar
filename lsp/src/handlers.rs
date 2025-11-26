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

impl Default for CompletionHandler {
    fn default() -> Self {
        Self::new()
    }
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
    
    pub fn get_completions(&self, _uri: &str, position: Position, document_text: Option<&str>, symbol_table: Option<&crate::symbols::SymbolTable>) -> Vec<CompletionItem> {
        // Контекстно-осъзнат autocomplete с символи от symbol table
        let mut completions = Vec::new();
        
        // Добавяне на символи от symbol table
        if let Some(symbols) = symbol_table {
            for symbol in symbols.get_all_symbols() {
                let kind = match symbol.kind {
                    crate::symbols::SymbolKind::Function => CompletionItemKind::FUNCTION,
                    crate::symbols::SymbolKind::Variable => CompletionItemKind::VARIABLE,
                    crate::symbols::SymbolKind::Parameter => CompletionItemKind::VARIABLE,
                    crate::symbols::SymbolKind::Constant => CompletionItemKind::CONSTANT,
                    crate::symbols::SymbolKind::Class => CompletionItemKind::CLASS,
                    crate::symbols::SymbolKind::Module => CompletionItemKind::MODULE,
                };
                
                let detail = symbol.symbol_type.as_ref()
                    .map(|t| format!("Тип: {}", t))
                    .or_else(|| symbol.documentation.clone());
                
                completions.push(CompletionItem {
                    label: symbol.name.clone(),
                    kind: Some(kind),
                    detail,
                    documentation: symbol.documentation.as_ref().map(|d| Documentation::String(d.clone())),
                    ..Default::default()
                });
            }
        }
        
        // Анализиране на контекста около позицията
        if let Some(text) = document_text {
            let context = Self::analyze_context(text, position);
            
            match context {
                CompletionContext::AfterKeyword(keyword) => {
                    // След ключова дума - предлагаме подходящи completions
                    match keyword.as_str() {
                        "функция" | "нека" | "константа" => {
                            // Предлагаме само функции и променливи
                            completions.extend_from_slice(&self.functions);
                        }
                        "ако" | "докато" | "за" => {
                            // Предлагаме променливи и функции
                            completions.extend_from_slice(&self.functions);
                        }
                        _ => {
                            // По подразбиране - всички
                            completions.extend_from_slice(&self.keywords);
                            completions.extend_from_slice(&self.functions);
                        }
                    }
                }
                CompletionContext::AfterDot => {
                    // След точка - предлагаме методи/атрибути
                    // Символите вече са добавени по-горе
                    completions.extend_from_slice(&self.functions);
                }
                CompletionContext::InExpression => {
                    // В израз - предлагаме променливи и функции
                    // Символите вече са добавени по-горе
                    completions.extend_from_slice(&self.functions);
                }
                CompletionContext::StartOfLine => {
                    // Начало на ред - предлагаме ключови думи
                    completions.extend_from_slice(&self.keywords);
                }
                CompletionContext::Default => {
                    // По подразбиране - всички
                    completions.extend_from_slice(&self.keywords);
                    completions.extend_from_slice(&self.functions);
                }
            }
        } else {
            // Ако няма контекст, връщаме всички
            completions.extend_from_slice(&self.keywords);
            completions.extend_from_slice(&self.functions);
        }
        
        // Премахване на дубликати (ако символ и функция имат същото име)
        completions.sort_by(|a, b| a.label.cmp(&b.label));
        completions.dedup_by(|a, b| a.label == b.label);
        
        completions
    }
    
    /// Анализира контекста около позицията
    fn analyze_context(text: &str, position: Position) -> CompletionContext {
        let lines: Vec<&str> = text.lines().collect();
        let line_idx = position.line as usize;
        
        if line_idx >= lines.len() {
            return CompletionContext::Default;
        }
        
        let line = lines[line_idx];
        let char_idx = position.character as usize;
        
        if char_idx > line.len() {
            return CompletionContext::Default;
        }
        
        // Търсим назад за последния символ
        let before_cursor = &line[..char_idx];
        
        // Проверка за точка
        if before_cursor.ends_with('.') {
            return CompletionContext::AfterDot;
        }
        
        // Проверка за ключови думи
        let keywords = ["функция", "нека", "константа", "ако", "докато", "за", "в", "връщай"];
        for keyword in &keywords {
            if before_cursor.trim_end().ends_with(keyword) {
                return CompletionContext::AfterKeyword(keyword.to_string());
            }
        }
        
        // Проверка за начало на ред
        if before_cursor.trim().is_empty() {
            return CompletionContext::StartOfLine;
        }
        
        // Проверка за израз (след оператор или скоба)
        if before_cursor.ends_with('(') || before_cursor.ends_with('+') 
            || before_cursor.ends_with('-') || before_cursor.ends_with('*') 
            || before_cursor.ends_with('/') || before_cursor.ends_with('=') {
            return CompletionContext::InExpression;
        }
        
        CompletionContext::Default
    }
}

/// Контекст за completion
#[derive(Debug, Clone)]
enum CompletionContext {
    AfterKeyword(String),
    AfterDot,
    InExpression,
    StartOfLine,
    Default,
}

/// Hover handler с информация за символи
pub struct HoverHandler {
    keyword_docs: std::collections::HashMap<String, String>,
    function_docs: std::collections::HashMap<String, String>,
}

impl Default for HoverHandler {
    fn default() -> Self {
        Self::new()
    }
}

impl HoverHandler {
    pub fn new() -> Self {
        let mut keyword_docs = std::collections::HashMap::new();
        keyword_docs.insert("ако".to_string(), "Условен оператор - проверява условие и изпълнява код ако е истина".to_string());
        keyword_docs.insert("иначе".to_string(), "Алтернатива на ако - изпълнява се ако условието е лъжа".to_string());
        keyword_docs.insert("докато".to_string(), "Цикъл - повтаря код докато условие е истина".to_string());
        keyword_docs.insert("за".to_string(), "Цикъл - итерира през колекция (списък, речник, и т.н.)".to_string());
        keyword_docs.insert("функция".to_string(), "Декларира функция с име, параметри и тяло".to_string());
        keyword_docs.insert("връщай".to_string(), "Връща стойност от функция и прекратява изпълнението".to_string());
        keyword_docs.insert("нека".to_string(), "Декларира променлива с име и стойност".to_string());
        keyword_docs.insert("константа".to_string(), "Декларира константа - променлива която не може да се променя".to_string());
        
        let mut function_docs = std::collections::HashMap::new();
        function_docs.insert("печат".to_string(), "Печата стойност на конзолата\n\nПример: печат(\"Здравей\")".to_string());
        function_docs.insert("дължина".to_string(), "Връща дължината на колекция (списък, речник, низ)\n\nПример: дължина([1, 2, 3]) → 3".to_string());
        function_docs.insert("тип".to_string(), "Връща типа на стойност\n\nПример: тип(42) → \"число\"".to_string());
        
        Self {
            keyword_docs,
            function_docs,
        }
    }
    
    pub fn get_hover(&self, _uri: &str, position: Position, document_text: Option<&str>, symbol_table: Option<&crate::symbols::SymbolTable>) -> Option<Hover> {
        // Намиране на идентификатор или ключова дума на позицията
        if let Some(text) = document_text {
            if let Some(identifier) = Self::find_identifier_at_position(text, position) {
                // Проверка за ключова дума
                if let Some(doc) = self.keyword_docs.get(&identifier) {
                    return Some(Hover {
                        contents: HoverContents::Scalar(MarkedString::String(
                            format!("**{}**\n\n{}", identifier, doc)
                        )),
                        range: None,
                    });
                }
                
                // Проверка за функция
                if let Some(doc) = self.function_docs.get(&identifier) {
                    return Some(Hover {
                        contents: HoverContents::Scalar(MarkedString::String(
                            format!("**{}**\n\n{}", identifier, doc)
                        )),
                        range: None,
                    });
                }
                
                // Проверка за символ в symbol table
                if let Some(symbols) = symbol_table {
                    if let Some(symbol) = symbols.get_symbol(&identifier) {
                        let kind_str = match symbol.kind {
                            crate::symbols::SymbolKind::Function => "Функция",
                            crate::symbols::SymbolKind::Variable => "Променлива",
                            crate::symbols::SymbolKind::Parameter => "Параметър",
                            crate::symbols::SymbolKind::Constant => "Константа",
                            crate::symbols::SymbolKind::Class => "Клас",
                            crate::symbols::SymbolKind::Module => "Модул",
                        };
                        
                        let type_info = symbol.symbol_type.as_ref()
                            .map(|t| format!("\n\n**Тип:** {}", t))
                            .unwrap_or_default();
                        
                        let doc_info = symbol.documentation.as_ref()
                            .map(|d| format!("\n\n{}", d))
                            .unwrap_or_default();
                        
                        return Some(Hover {
                            contents: HoverContents::Scalar(MarkedString::String(
                                format!("**{}** ({}){}{}", identifier, kind_str, type_info, doc_info)
                            )),
                            range: Some(symbol.definition.range),
                        });
                    }
                }
            }
        }
        
        None
    }
    
    /// Намира идентификатор на позицията
    fn find_identifier_at_position(text: &str, position: Position) -> Option<String> {
        let lines: Vec<&str> = text.lines().collect();
        let line_idx = position.line as usize;
        
        if line_idx >= lines.len() {
            return None;
        }
        
        let line = lines[line_idx];
        let char_idx = position.character as usize;
        
        if char_idx > line.len() {
            return None;
        }
        
        // Търсим назад и напред за идентификатор
        let mut start = char_idx;
        while start > 0 && (line.chars().nth(start - 1).map(|c| c.is_alphanumeric() || c == '_' || c.is_alphabetic()).unwrap_or(false)) {
            start -= 1;
        }
        
        let mut end = char_idx;
        while end < line.len() && (line.chars().nth(end).map(|c| c.is_alphanumeric() || c == '_' || c.is_alphabetic()).unwrap_or(false)) {
            end += 1;
        }
        
        if start < end {
            Some(line[start..end].to_string())
        } else {
            None
        }
    }
}

