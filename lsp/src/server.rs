//! LSP server implementation for ЖАР.

use tower_lsp::lsp_types::*;
use tower_lsp::{Client, LanguageServer};
use crate::handlers::{DocumentHandler, CompletionHandler, HoverHandler};
use std::sync::Arc;
use tokio::sync::Mutex;

pub struct ZharLanguageServer {
    client: Client,
    documents: Arc<Mutex<DocumentHandler>>,
    completions: Arc<CompletionHandler>,
    hover: Arc<HoverHandler>,
}

impl ZharLanguageServer {
    pub fn new(client: Client) -> Self {
        Self {
            client,
            documents: Arc::new(Mutex::new(DocumentHandler::new())),
            completions: Arc::new(CompletionHandler::new()),
            hover: Arc::new(HoverHandler::new()),
        }
    }
}

#[tower_lsp::async_trait]
impl LanguageServer for ZharLanguageServer {
    async fn initialize(&self, _: InitializeParams) -> Result<InitializeResult> {
        Ok(InitializeResult {
            server_info: Some(ServerInfo {
                name: "ЖАР Language Server".to_string(),
                version: Some("2.1.0".to_string()),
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
        documents.update(uri.clone(), text);
        
        // Parse and validate
        // TODO: Implement parsing and validation
    }
    
    async fn did_change(&self, params: DidChangeTextDocumentParams) {
        // Handle document change
        let uri = params.text_document.uri.to_string();
        
        // Update document
        if let Some(change) = params.content_changes.first() {
            let mut documents = self.documents.lock().await;
            documents.update(uri.clone(), change.text.clone());
        }
        
        // Re-parse and validate
        // TODO: Implement incremental parsing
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
        // TODO: Implement goto definition logic
        Ok(None)
    }
    
    async fn document_symbol(
        &self,
        params: DocumentSymbolParams,
    ) -> Result<Option<Vec<DocumentSymbol>>> {
        // Document symbols
        // TODO: Implement symbol extraction
        Ok(None)
    }
}

