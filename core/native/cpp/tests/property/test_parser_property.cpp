/**
 * Property-based tests for Parser (RapidCheck)
 */

#ifdef ZHAR_ENABLE_PROPERTY_TESTS
#include <rapidcheck.h>
#include "../../frontend/parser/parser.h"
#include "../../frontend/lexer/token.h"
#include <string>

using namespace zhar::frontend;

int main() {
    // Property: Parsing valid expressions should produce AST
    rc::check("Valid expressions should parse", [](const std::string& source) {
        if (source.empty() || source.length() > 1000) return;
        
        Lexer lexer(source);
        auto tokens = lexer.tokenize();
        
        if (lexer.has_errors()) return;
        
        Parser parser(tokens);
        auto program = parser.parse();
        
        // Should either parse successfully or produce meaningful errors
        RC_ASSERT(program != nullptr || parser.has_errors());
    });
    
    return 0;
}
#else
int main() {
    return 0;  // Property tests disabled
}
#endif


