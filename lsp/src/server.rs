//! LSP server implementation for ЖАР.

use tower_lsp::lsp_types::*;
use tower_lsp::{Client, LanguageServer};
use tower_lsp::jsonrpc::Result;
use crate::handlers::{DocumentHandler, CompletionHandler, HoverHandler, DiagnosticsHandler, SemanticTokensHandler};
use std::sync::Arc;
use tokio::sync::Mutex;

pub struct ZharLanguageServer {
    client: Client,
    documents: Arc<Mutex<DocumentHandler>>,
    completions: Arc<CompletionHandler>,
    hover: Arc<HoverHandler>,
    diagnostics: Arc<Mutex<DiagnosticsHandler>>,
    semantic_tokens: Arc<Mutex<SemanticTokensHandler>>,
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
        }
    }
}

#[tower_lsp::async_trait]
impl LanguageServer for ZharLanguageServer {
    async fn initialize(&self, _: InitializeParams) -> Result<InitializeResult> {
        Ok(InitializeResult {
            server_info: Some(ServerInfo {
                name: "ЖАР Language Server".to_string(),
                version: Some("2.2.15".to_string()),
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
        _params: GotoDefinitionParams,
    ) -> Result<Option<GotoDefinitionResponse>> {
        // Go to definition
        // TODO: Implement goto definition logic
        Ok(None)
    }
    
    async fn document_symbol(
        &self,
        _params: DocumentSymbolParams,
    ) -> Result<Option<DocumentSymbolResponse>> {
        // Document symbols
        // TODO: Implement symbol extraction
        Ok(None)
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
    async fn update_diagnostics(&self, uri: &str, text: &str) {
        use crate::parser_bridge::ParserBridge;
        
        let bridge = ParserBridge;
        match bridge.parse(text) {
            Ok(result) => {
                let mut diagnostics = self.diagnostics.lock().await;
                diagnostics.generate_diagnostics(uri.to_string(), result.errors);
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
        
        let bridge = ParserBridge;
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

