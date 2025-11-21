/**
 * ЖАР C++ Core v3 - Frontend API Implementation
 */

#include "../include/zhar/v3/frontend_api.h"
#include "../../frontend/lexer/token.h"
#include "../../frontend/parser/parser.h"

namespace zhar {
namespace v3 {

FrontendResult<std::vector<frontend::Token>> lex(const std::string& source) {
    try {
        // Lexer is defined in token.h (header) and implemented in lexer.cpp
        // lexer.cpp is already included in the build, so we can use Lexer directly
        frontend::Lexer lexer(source);
        auto tokens = lexer.tokenize();
        
        if (lexer.has_errors()) {
            const auto& errors = lexer.get_errors();
            if (!errors.empty()) {
                return unexpected<Error>(errors[0]);
            }
        }
        
        return tokens;
    } catch (const std::exception& e) {
        Error error(
            ErrorCode::UNKNOWN_ERROR,
            Span{1, 1, 1, 1, 0, 0},
            std::string("Lexer exception: ") + e.what()
        );
        return unexpected<Error>(error);
    }
}

FrontendResult<std::unique_ptr<frontend::ast::Program>> parse(const std::string& source) {
    auto lex_result = lex(source);
    if (!lex_result.has_value()) {
        return unexpected<Error>(lex_result.error());
    }
    
    return parse_tokens(lex_result.value());
}

FrontendResult<std::unique_ptr<frontend::ast::Program>> parse_tokens(const std::vector<frontend::Token>& tokens) {
    try {
        frontend::Parser parser(tokens);
        auto program = parser.parse();
        
        if (parser.has_errors()) {
            const auto& errors = parser.get_errors();
            if (!errors.empty()) {
                return unexpected<Error>(errors[0]);
            }
        }
        
        return program;
    } catch (const std::exception& e) {
        Error error(
            ErrorCode::UNKNOWN_ERROR,
            Span{1, 1, 1, 1, 0, 0},
            std::string("Parser exception: ") + e.what()
        );
        return unexpected<Error>(error);
    }
}

FrontendResult<std::unique_ptr<frontend::ast::Program>> lex_and_parse(const std::string& source) {
    return parse(source);
}

} // namespace v3
} // namespace zhar

