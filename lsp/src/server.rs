//! LSP server implementation for ЖАР.

use tower_lsp::lsp_types::*;
use tower_lsp::{Client, LanguageServer};
use tower_lsp::jsonrpc::Result;
use crate::handlers::{DocumentHandler, CompletionHandler, HoverHandler, DiagnosticsHandler, SemanticTokensHandler};
use crate::symbols::SymbolTable;
use crate::code_actions::CodeActionsHandler;
use std::sync::Arc;
use tokio::sync::Mutex;

pub struct ZharLanguageServer {
    client: Client,
    documents: Arc<Mutex<DocumentHandler>>,
    completions: Arc<CompletionHandler>,
    hover: Arc<HoverHandler>,
    diagnostics: Arc<Mutex<DiagnosticsHandler>>,
    semantic_tokens: Arc<Mutex<SemanticTokensHandler>>,
    symbols: Arc<Mutex<SymbolTable>>,
    code_actions: Arc<Mutex<CodeActionsHandler>>,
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
        // Handle document change
        let uri = params.text_document.uri.to_string();
        
        // Update document
        if let Some(change) = params.content_changes.first() {
            let mut documents = self.documents.lock().await;
            documents.update(uri.clone(), change.text.clone());
            let text = change.text.clone();
            drop(documents);
            
            // Re-parse and validate
            self.update_diagnostics(&uri, &text).await;
            self.update_semantic_tokens(&uri, &text).await;
            self.update_symbols(&uri, &text).await;
        }
    }
    
    async fn completion(&self, params: CompletionParams) -> Result<Option<CompletionResponse>> {
        // Provide code completion
        let uri = params.text_document_position.text_document.uri.to_string();
        let position = params.text_document_position.position;
        
        let items = self.completions.get_completions(&uri, position);
        Ok(Some(CompletionResponse::Array(items)))
    }
    
    async fn hover(&self, params: HoverParams) -> Result<Option<Hover>> {
        // Provide hover information
        let uri = params.text_document_position_params.text_document.uri.to_string();
        let position = params.text_document_position_params.position;
        
        Ok(self.hover.get_hover(&uri, position))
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
                let mut diagnostics = self.diagnostics.lock().await;
                diagnostics.generate_diagnostics(uri.to_string(), result.errors);
                
                // Проверка за unknown constructs (0 unknown construct goal)
                let has_unknown = diagnostics.has_unknown_constructs(uri);
                if has_unknown {
                    // Логиране на unknown construct грешки (за debugging)
                    // В production това не трябва да се случва
                    eprintln!("⚠️  Unknown construct detected in {} - validation failed!", uri);
                }
                
                drop(diagnostics);
            }
            Err(_e) => {
                // При грешка при парсиране, изчистваме diagnostics
                let mut diagnostics = self.diagnostics.lock().await;
                diagnostics.clear_diagnostics(uri);
                drop(diagnostics);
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
}

