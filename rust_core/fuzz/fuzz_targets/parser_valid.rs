//! Fuzz target for valid parser programs.

#![no_main]

use libfuzzer_sys::fuzz_target;
use zhar_core::grammar::parser::Parser;
use zhar_core::grammar::tokenizer::Tokenizer;
use zhar_core::grammar::arena::AstArena;

fuzz_target!(|data: &[u8]| {
    // Convert bytes to string
    if let Ok(source) = std::str::from_utf8(data) {
        // Skip if source is too large
        if source.len() > 10000 {
            return;
        }
        
        // Create arena
        let arena = AstArena::new();
        
        // Tokenize
        let mut tokenizer = Tokenizer::new(source);
        if let Ok(tokens) = tokenizer.tokenize() {
            // Parse
            if let Ok(mut parser) = Parser::new(source, &arena) {
                let _ = parser.parse();
            }
        }
    }
});

