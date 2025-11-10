//! Fuzz target for invalid parser programs.

#![no_main]

use libfuzzer_sys::fuzz_target;
use zhar_core::grammar::parser::Parser;
use zhar_core::grammar::tokenizer::Tokenizer;
use zhar_core::grammar::arena::AstArena;
use zhar_core::grammar::errors::GrammarError;

fuzz_target!(|data: &[u8]| {
    // Convert bytes to string
    if let Ok(source) = std::str::from_utf8(data) {
        // Skip if source is too large
        if source.len() > 10000 {
            return;
        }
        
        // Create arena
        let arena = AstArena::new();
        
        // Tokenize (should handle invalid input gracefully)
        let mut tokenizer = Tokenizer::new(source);
        let tokens_result = tokenizer.tokenize();
        
        // If tokenization succeeds, try parsing
        if let Ok(tokens) = tokens_result {
            if let Ok(mut parser) = Parser::new(source, &arena) {
                // Parsing invalid programs should return errors, not panic
                let parse_result = parser.parse();
                // Both Ok and Err are valid outcomes for invalid input
                match parse_result {
                    Ok(_) => {
                        // Valid parse - this is fine
                    }
                    Err(_) => {
                        // Parse error - this is expected for invalid input
                    }
                }
            }
        } else {
            // Tokenization error - this is expected for invalid input
        }
    }
});

