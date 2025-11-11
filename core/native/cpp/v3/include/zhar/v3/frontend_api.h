/**
 * ЖАР C++ Core v3 - Frontend API
 * 
 * Тънък публичен API за lexer и parser
 * lex() → tokens, parse() → Program → (по-късно) ZIR
 */

#ifndef ZHAR_V3_FRONTEND_API_H
#define ZHAR_V3_FRONTEND_API_H

#include "../../../frontend/lexer/token.h"
#include "../../../frontend/parser/parser.h"
#include "../../../frontend/ast/node.h"
#include "../../../diagnostics/error.h"
#include "../compiler.h"  // For expected/unexpected
#include <string>
#include <vector>
#include <memory>

// Export symbols
#ifdef _WIN32
    #define ZHAR_V3_EXPORT __declspec(dllexport)
#else
    #define ZHAR_V3_EXPORT __attribute__((visibility("default")))
#endif

namespace zhar {
namespace v3 {

// Result type for frontend operations (reuse from compiler.h)
template<typename T>
using FrontendResult = expected<T, Error>;

// Lex source code to tokens
ZHAR_V3_EXPORT FrontendResult<std::vector<frontend::Token>> lex(const std::string& source);

// Parse source code to AST Program
ZHAR_V3_EXPORT FrontendResult<std::unique_ptr<frontend::ast::Program>> parse(const std::string& source);

// Parse tokens to AST Program
ZHAR_V3_EXPORT FrontendResult<std::unique_ptr<frontend::ast::Program>> parse_tokens(const std::vector<frontend::Token>& tokens);

// Convenience: lex + parse in one call
ZHAR_V3_EXPORT FrontendResult<std::unique_ptr<frontend::ast::Program>> lex_and_parse(const std::string& source);

} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_FRONTEND_API_H

