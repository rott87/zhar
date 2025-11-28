//! Language Server Protocol (LSP) for ЖАР.
//!
//! Provides:
//! - Code completion
//! - Hover information
//! - Diagnostics
//! - Go to definition
//! - Symbol search

use tower_lsp::{LspService, Server};

mod handlers;
mod server;
mod diagnostics;
mod grammar_validation;
mod semantic_tokens;
mod parser_bridge;
mod symbols;
mod code_actions;
mod v3_bridge;
mod code_analysis;
mod unicode_positions;  // Cyrillic Core Hardening 3.0.2

pub use handlers::*;
pub use server::*;

#[tokio::main]
async fn main() {
    let stdin = tokio::io::stdin();
    let stdout = tokio::io::stdout();
    
    let (service, socket) = LspService::new(server::ZharLanguageServer::new);
    Server::new(stdin, stdout, socket).serve(service).await;
}

