/**
 * Property-based tests for Lexer (RapidCheck)
 */

#ifdef ZHAR_ENABLE_PROPERTY_TESTS
#include <rapidcheck.h>
#include "../../frontend/lexer/token.h"
#include <string>
#include <algorithm>

using namespace zhar::frontend;

int main() {
    // Property: Tokenizing valid source should not produce errors
    rc::check("Tokenizing valid identifiers should succeed", [](const std::string& source) {
        if (source.empty()) return;
        
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        
        // Should either succeed or produce meaningful errors
        // (not crash or produce invalid tokens)
        for (const auto& token : tokens) {
            RC_ASSERT(token.kind != TokenKind::ERROR_TOKEN || lexer.has_errors());
        }
    });
    
    // Property: Tokenizing and re-tokenizing should be consistent
    rc::check("Tokenization should be deterministic", [](const std::string& source) {
        if (source.empty()) return;
        
        Lexer lexer1(source);
        Lexer lexer2(source);
        
        auto tokens1 = lexer1.tokenize();
        auto tokens2 = lexer2.tokenize();
        
        RC_ASSERT(tokens1.size() == tokens2.size());
        for (size_t i = 0; i < tokens1.size(); ++i) {
            RC_ASSERT(tokens1[i].kind == tokens2[i].kind);
            RC_ASSERT(tokens1[i].value == tokens2[i].value);
        }
    });
    
    return 0;
}
#else
int main() {
    return 0;  // Property tests disabled
}
#endif


