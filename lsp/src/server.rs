//! LSP server implementation for ЖАР.

use tower_lsp::lsp_types::*;
use tower_lsp::{Client, LanguageServer};
use tower_lsp::jsonrpc::Result;
use crate::handlers::{DocumentHandler, CompletionHandler, HoverHandler, DiagnosticsHandler, SemanticTokensHandler};
use crate::symbols::SymbolTable;
use crate::code_actions::CodeActionsHandler;
use crate::code_analysis::CodeAnalyzer;
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::Mutex;
use tokio::time::{Duration, Instant};

pub struct ZharLanguageServer {
    client: Client,
    documents: Arc<Mutex<DocumentHandler>>,
    completions: Arc<CompletionHandler>,
    hover: Arc<HoverHandler>,
    diagnostics: Arc<Mutex<DiagnosticsHandler>>,
    semantic_tokens: Arc<Mutex<SemanticTokensHandler>>,
    symbols: Arc<Mutex<SymbolTable>>,
    code_actions: Arc<Mutex<CodeActionsHandler>>,
    // Debouncing за real-time error checking
    last_parse_time: Arc<Mutex<std::collections::HashMap<String, Instant>>>,
    // Code analyzer за tooling
    code_analyzer: Arc<CodeAnalyzer>,
    analysis_suggestions: Arc<Mutex<HashMap<String, Vec<String>>>>,
}

impl ZharLanguageServer {
    pub fn new(client: Client) -> Self {
        Self {
            client,
            documents: Arc::new(Mutex::new(DocumentHandler::new())),
            completions: Arc::new(CompletionHandler::new()),
            hover: Arc::new(HoverHandler::new()),
            diagnostics: Arc::new(Mutex::new(DiagnosticsHandler::new())),
            semantic_tokens: Arc::new(Mutex::new(SemanticTokensHandler::new())),
            symbols: Arc::new(Mutex::new(SymbolTable::new())),
            code_actions: Arc::new(Mutex::new(CodeActionsHandler::new())),
            last_parse_time: Arc::new(Mutex::new(std::collections::HashMap::new())),
            code_analyzer: Arc::new(CodeAnalyzer::new()),
            analysis_suggestions: Arc::new(Mutex::new(HashMap::new())),
        }
    }
}

#[tower_lsp::async_trait]
impl LanguageServer for ZharLanguageServer {
    async fn initialize(&self, _: InitializeParams) -> Result<InitializeResult> {
        Ok(InitializeResult {
            server_info: Some(ServerInfo {
                name: "ЖАР Language Server".to_string(),
                version: Some("2.2.20".to_string()),
            }),
            capabilities: ServerCapabilities {
                text_document_sync: Some(TextDocumentSyncCapability::Kind(
                    TextDocumentSyncKind::FULL,
                )),
                completion_provider: Some(CompletionOptions {
                    resolve_provider: Some(false),
                    trigger_characters: Some(vec![".".to_string(), "(".to_string()]),
                    ..Default::default()
                }),
                hover_provider: Some(HoverProviderCapability::Simple(true)),
                definition_provider: Some(OneOf::Left(true)),
                references_provider: Some(OneOf::Left(true)),
                document_symbol_provider: Some(OneOf::Left(true)),
                code_action_provider: Some(CodeActionProviderCapability::Simple(true)),
                semantic_tokens_provider: Some(
                    SemanticTokensServerCapabilities::SemanticTokensOptions(
                        SemanticTokensOptions {
                            work_done_progress_options: Default::default(),
                            legend: SemanticTokensLegend {
                                token_types: vec![
                                    SemanticTokenType::KEYWORD,
                                    SemanticTokenType::STRING,
                                    SemanticTokenType::NUMBER,
                                    SemanticTokenType::VARIABLE,
                                    SemanticTokenType::OPERATOR,
                                    SemanticTokenType::COMMENT,
                                    SemanticTokenType::TYPE,
                                    SemanticTokenType::FUNCTION,
                                ],
                                token_modifiers: vec![SemanticTokenModifier::READONLY],
                            },
                            range: Some(true),
                            full: Some(SemanticTokensFullOptions::Bool(true)),
                        },
                    ),
                ),
                ..Default::default()
            },
            ..Default::default()
        })
    }
    
    async fn initialized(&self, _: InitializedParams) {
        self.client
            .log_message(MessageType::INFO, "ЖАР Language Server initialized")
            .await;
    }
    
    async fn shutdown(&self) -> Result<()> {
        Ok(())
    }
    
    async fn did_open(&self, params: DidOpenTextDocumentParams) {
        // Handle document open
        let uri = params.text_document.uri.to_string();
        let text = params.text_document.text;
        
        // Store document
        let mut documents = self.documents.lock().await;
        documents.update(uri.clone(), text.clone());
        drop(documents);
        
        // Parse and validate
        self.update_diagnostics(&uri, &text).await;
        self.update_semantic_tokens(&uri, &text).await;
        self.update_symbols(&uri, &text).await;
    }
    
    async fn did_change(&self, params: DidChangeTextDocumentParams) {
        // Handle document change with debouncing for performance
        let uri = params.text_document.uri.to_string();
        
        // Update document
        if let Some(change) = params.content_changes.first() {
            let mut documents = self.documents.lock().await;
            documents.update(uri.clone(), change.text.clone());
            let text = change.text.clone();
            drop(documents);
            
            // Debouncing: парсираме само ако е минало достатъчно време от последния parse
            let should_parse = {
                let mut last_parse = self.last_parse_time.lock().await;
                let now = Instant::now();
                let last = last_parse.get(&uri).copied();
                
                if let Some(last_time) = last {
                    // Парсираме само ако е минало поне 150ms от последния parse
                    if now.duration_since(last_time) >= Duration::from_millis(150) {
                        last_parse.insert(uri.clone(), now);
                        true
                    } else {
                        false
                    }
                } else {
                    // Първи път - парсираме веднага
                    last_parse.insert(uri.clone(), now);
                    true
                }
            };
            
            if should_parse {
                // Re-parse and validate (debounced)
                self.update_diagnostics(&uri, &text).await;
                self.update_semantic_tokens(&uri, &text).await;
                self.update_symbols(&uri, &text).await;
            }
        }
    }
    
    async fn completion(&self, params: CompletionParams) -> Result<Option<CompletionResponse>> {
        // Provide code completion with context awareness and symbols
        let uri = params.text_document_position.text_document.uri.to_string();
        let position = params.text_document_position.position;
        
        // Взимане на текст на документа за контекст (клонираме преди да освободим lock-а)
        let document_text_owned = {
            let documents = self.documents.lock().await;
            documents.get(&uri).cloned()
        };
        let document_text = document_text_owned.as_deref();
        
        // Взимане на symbol table за символи
        let symbols = self.symbols.lock().await;
        let items = self.completions.get_completions(&uri, position, document_text, Some(&*symbols));
        drop(symbols);
        
        Ok(Some(CompletionResponse::Array(items)))
    }
    
    async fn hover(&self, params: HoverParams) -> Result<Option<Hover>> {
        // Provide hover information with symbol table
        let uri = params.text_document_position_params.text_document.uri.to_string();
        let position = params.text_document_position_params.position;
        
        // Взимане на текст на документа (клонираме преди да освободим lock-а)
        let document_text_owned = {
            let documents = self.documents.lock().await;
            documents.get(&uri).cloned()
        };
        let document_text = document_text_owned.as_deref();
        
        // Взимане на symbol table
        let symbols = self.symbols.lock().await;
        let hover_result = self.hover.get_hover(&uri, position, document_text, Some(&*symbols));
        drop(symbols);
        
        Ok(hover_result)
    }
    
    async fn goto_definition(
        &self,
        params: GotoDefinitionParams,
    ) -> Result<Option<GotoDefinitionResponse>> {
        // Go to definition
        let uri = params.text_document_position_params.text_document.uri.to_string();
        let position = params.text_document_position_params.position;
        
        // Взимане на текст на документа за намиране на идентификатор на позицията
        let documents = self.documents.lock().await;
        let text = documents.get(&uri).cloned().unwrap_or_default();
        drop(documents);
        
        // Намиране на идентификатор на позицията
        let identifier = Self::find_identifier_at_position(&text, position.line, position.character);
        
        if let Some(ident) = identifier {
            // Търси дефиницията на идентификатора
            // Първо опитваме да намерим символа по име в текущия документ
            let result = {
                let symbols = self.symbols.lock().await;
                
                // Опит 1: Търси по име (за cross-reference в същия документ)
                if let Some(symbol) = symbols.get_symbol(&ident) {
                    Some(GotoDefinitionResponse::Scalar(symbol.definition.clone()))
                } else {
                    // Опит 2: Търси на позицията (за дефиниция на тази позиция)
                    if let Some(symbol) = symbols.find_definition_for_identifier(&ident, position.line, position.character) {
                        Some(GotoDefinitionResponse::Scalar(symbol.definition.clone()))
                    } else {
                        // Опит 3: Търси символа на позицията (fallback)
                        symbols.find_symbol_at_position(position.line, position.character)
                            .map(|symbol| GotoDefinitionResponse::Scalar(symbol.definition.clone()))
                    }
                }
            };
            Ok(result)
        } else {
            Ok(None)
        }
    }
    
    async fn references(&self, params: ReferenceParams) -> Result<Option<Vec<Location>>> {
        // Find all references to symbol at position
        let uri = params.text_document_position.text_document.uri.to_string();
        let position = params.text_document_position.position;
        
        // Взимане на текст на документа
        let documents = self.documents.lock().await;
        let text = documents.get(&uri).cloned().unwrap_or_default();
        drop(documents);
        
        // Намиране на идентификатор на позицията
        let identifier = Self::find_identifier_at_position(&text, position.line, position.character);
        
        if let Some(ident) = identifier {
            let symbols = self.symbols.lock().await;
            
            // Намиране на символа
            if let Some(symbol) = symbols.get_symbol(&ident) {
                // Връщане на дефиницията и всички употреби
                let mut locations = vec![symbol.definition.clone()];
                
                // Добавяне на употребите (ако има)
                locations.extend(symbol.usages.clone());
                
                drop(symbols);
                return Ok(Some(locations));
            }
            
            // Ако не намерим символа, търсим всички места където се използва това име
            let mut locations = Vec::new();
            let lines: Vec<&str> = text.lines().collect();
            
            for (line_idx, line) in lines.iter().enumerate() {
                // Просто търсене на идентификатора в текста
                let mut start = 0;
                while let Some(pos) = line[start..].find(&ident) {
                    let char_pos = start + pos;
                    // Проверка дали е валиден идентификатор (не част от друг идентификатор)
                    let is_valid = (char_pos == 0 || !line.chars().nth(char_pos - 1).map(|c| c.is_alphanumeric() || c == '_').unwrap_or(false))
                        && (char_pos + ident.len() >= line.len() || !line.chars().nth(char_pos + ident.len()).map(|c| c.is_alphanumeric() || c == '_').unwrap_or(false));
                    
                    if is_valid {
                        let uri_parsed = uri.parse().unwrap_or_else(|_| tower_lsp::lsp_types::Url::parse("file:///").unwrap());
                        locations.push(Location {
                            uri: uri_parsed.clone(),
                            range: Range {
                                start: Position {
                                    line: line_idx as u32,
                                    character: char_pos as u32,
                                },
                                end: Position {
                                    line: line_idx as u32,
                                    character: (char_pos + ident.len()) as u32,
                                },
                            },
                        });
                    }
                    start = char_pos + ident.len();
                }
            }
            
            drop(symbols);
            Ok(Some(locations))
        } else {
            Ok(None)
        }
    }
    
    async fn document_symbol(
        &self,
        params: DocumentSymbolParams,
    ) -> Result<Option<DocumentSymbolResponse>> {
        // Document symbols
        let _uri = params.text_document.uri.to_string();
        
        // Клонираме данните преди да освободим lock-а
        let symbol_informations: Vec<SymbolInformation> = {
            let symbols = self.symbols.lock().await;
            symbols.get_all_symbols()
                .iter()
                .map(|symbol| SymbolInformation {
                    name: symbol.name.clone(),
                    kind: symbol.kind.clone().into(),
                    location: symbol.definition.clone(),
                    tags: None,
                    container_name: None,
                    #[allow(deprecated)]
                    deprecated: None, // Deprecated field - използваме tags вместо това
                })
                .collect()
        };
        
        if symbol_informations.is_empty() {
            Ok(None)
        } else {
            Ok(Some(DocumentSymbolResponse::Flat(symbol_informations)))
        }
    }
    
    async fn code_action(
        &self,
        params: CodeActionParams,
    ) -> Result<Option<Vec<CodeActionOrCommand>>> {
        // Code actions
        let uri = params.text_document.uri.to_string();
        
        // Взимане на diagnostics за документа
        let diagnostics = self.diagnostics.lock().await;
        let diags = diagnostics.get_diagnostics(&uri);
        drop(diagnostics);
        
        // Взимане на текст на документа
        let documents = self.documents.lock().await;
        let text = documents.get(&uri).cloned().unwrap_or_default();
        drop(documents);
        
        // Генериране на code actions
        let mut code_actions = self.code_actions.lock().await;
        let actions = code_actions.generate_code_actions(uri, &diags, &text);
        drop(code_actions);
        
        if actions.is_empty() {
            Ok(None)
        } else {
            // Конвертиране на CodeAction към CodeActionOrCommand
            let code_actions_or_commands: Vec<CodeActionOrCommand> = actions
                .into_iter()
                .map(CodeActionOrCommand::CodeAction)
                .collect();
            Ok(Some(code_actions_or_commands))
        }
    }
    
    async fn semantic_tokens_full(
        &self,
        params: SemanticTokensParams,
    ) -> Result<Option<SemanticTokensResult>> {
        let uri = params.text_document.uri.to_string();
        let tokens = self.semantic_tokens.lock().await;
        let semantic_tokens = tokens.get_tokens(&uri);
        drop(tokens);
        
        // Конвертиране към LSP SemanticToken формат
        // tower_lsp използва Vec<SemanticToken> с custom serialization
        let lsp_tokens: Vec<SemanticToken> = semantic_tokens
            .iter()
            .map(|token| {
                SemanticToken {
                    delta_line: token.delta_line,
                    delta_start: token.delta_start,
                    length: token.length,
                    token_type: token.token_type,
                    token_modifiers_bitset: token.token_modifiers_bitset,
                }
            })
            .collect();
        
        Ok(Some(SemanticTokensResult::Tokens(SemanticTokens {
            result_id: None,
            data: lsp_tokens,
        })))
    }
}

impl ZharLanguageServer {
    /// Актуализира diagnostics за документ
    /// Валидира че няма "unknown construct" грешки (0 unknown construct goal)
    async fn update_diagnostics(&self, uri: &str, text: &str) {
        use crate::parser_bridge::ParserBridge;
        
        let bridge = ParserBridge::new();
        match bridge.parse(text) {
            Ok(result) => {
                let errors = result.errors.clone();
                let mut diagnostics = self.diagnostics.lock().await;
                diagnostics.generate_diagnostics(uri.to_string(), errors);
                
                // Проверка за unknown constructs (0 unknown construct goal)
                let has_unknown = diagnostics.has_unknown_constructs(uri);
                if has_unknown {
                    // Логиране на unknown construct грешки (за debugging)
                    // В production това не трябва да се случва
                    eprintln!("⚠️  Unknown construct detected in {} - validation failed!", uri);
                }
                
                drop(diagnostics);
                self.update_code_analysis(uri, &result, text).await;
            }
            Err(_e) => {
                // При грешка при парсиране, изчистваме diagnostics
                let mut diagnostics = self.diagnostics.lock().await;
                diagnostics.clear_diagnostics(uri);
                drop(diagnostics);
                let mut suggestions = self.analysis_suggestions.lock().await;
                suggestions.remove(uri);
            }
        }
        
        // Публикувай diagnostics
        self.publish_diagnostics(uri).await;
    }
    
    /// Актуализира semantic tokens за документ
    async fn update_semantic_tokens(&self, uri: &str, text: &str) {
        use crate::parser_bridge::ParserBridge;
        
        let bridge = ParserBridge::new();
        match bridge.parse(text) {
            Ok(result) => {
                let mut tokens = self.semantic_tokens.lock().await;
                tokens.generate_tokens(uri.to_string(), result.tokens);
                drop(tokens);
            }
            Err(_) => {
                // При грешка, изчистваме tokens
                let mut tokens = self.semantic_tokens.lock().await;
                tokens.clear_tokens(uri);
                drop(tokens);
            }
        }
    }
    
    /// Актуализира symbols за документ
    async fn update_symbols(&self, uri: &str, text: &str) {
        use crate::parser_bridge::ParserBridge;
        use crate::symbols::SymbolExtractor;
        
        let bridge = ParserBridge::new();
        if let Ok(result) = bridge.parse(text) {
            let extractor = SymbolExtractor;
            let mut symbols = self.symbols.lock().await;
            *symbols = extractor.extract_symbols(uri, &result);
            drop(symbols);
        }
    }
    
    /// Намира идентификатор на позицията
    fn find_identifier_at_position(text: &str, line: u32, column: u32) -> Option<String> {
        let lines: Vec<&str> = text.lines().collect();
        if let Some(line_text) = lines.get(line as usize) {
            // Намиране на идентификатор около позицията
            let chars: Vec<char> = line_text.chars().collect();
            if column as usize >= chars.len() {
                return None;
            }
            
            if let Some(&ch) = chars.get(column as usize) {
                if ch.is_alphanumeric() || ch == '_' || ch.is_alphabetic() {
                    // Търси началото на идентификатора
                    let mut start = column as usize;
                    while start > 0 {
                        let prev_ch = chars[start - 1];
                        if !prev_ch.is_alphanumeric() && prev_ch != '_' && !prev_ch.is_alphabetic() {
                            break;
                        }
                        start -= 1;
                    }
                    
                    // Търси края на идентификатора
                    let mut end = column as usize;
                    while end < chars.len() {
                        let next_ch = chars[end];
                        if !next_ch.is_alphanumeric() && next_ch != '_' && !next_ch.is_alphabetic() {
                            break;
                        }
                        end += 1;
                    }
                    
                    // Извлича идентификатора
                    if start < end {
                        let identifier: String = chars[start..end].iter().collect();
                        return Some(identifier);
                    }
                }
            }
        }
        None
    }
    
    /// Публикува diagnostics към клиента
    async fn publish_diagnostics(&self, uri: &str) {
        let diagnostics = self.diagnostics.lock().await;
        let diags = diagnostics.get_diagnostics(uri);
        drop(diagnostics);
        
        self.client
            .publish_diagnostics(
                uri.parse().unwrap(),
                diags,
                None,
            )
            .await;
    }

    async fn update_code_analysis(&self, uri: &str, parse_result: &crate::parser_bridge::ParseResult, text: &str) {
        let metrics = self.code_analyzer.analyze(parse_result, text);
        let suggestions = self.code_analyzer.generate_suggestions(&metrics);

        let mut suggestions_map = self.analysis_suggestions.lock().await;
        let should_notify = match suggestions_map.get(uri) {
            Some(previous) if *previous == suggestions => false,
            _ => true,
        };

        if suggestions.is_empty() {
            suggestions_map.remove(uri);
        } else {
            suggestions_map.insert(uri.to_string(), suggestions.clone());
        }
        drop(suggestions_map);

        if !should_notify {
            return;
        }

        let mut message = format!(
            "Анализ на {} → функции: {}, променливи: {}, LOC: {}, коментари: {}, сложност: {:.2}",
            uri,
            metrics.function_count,
            metrics.variable_count,
            metrics.lines_of_code,
            metrics.comment_count,
            metrics.average_complexity
        );

        if suggestions.is_empty() {
            message.push_str("\nНяма предложения – кодът изглежда добре.");
        } else {
            message.push_str("\nПредложения:");
            for suggestion in &suggestions {
                message.push_str(&format!("\n• {}", suggestion));
            }
        }

        self.client
            .log_message(MessageType::INFO, message)
            .await;
    }
}

