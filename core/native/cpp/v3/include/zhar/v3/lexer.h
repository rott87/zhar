/**
 * ЖАР C++ Core v3 - Lexer Header
 */

#ifndef ZHAR_V3_LEXER_H
#define ZHAR_V3_LEXER_H

#include "../../diagnostics/error.h"
#include "../../frontend/lexer/token.h"
#include <string>
#include <vector>

// Export symbols for shared library
#ifdef _WIN32
    #define ZHAR_V3_EXPORT __declspec(dllexport)
#else
    #define ZHAR_V3_EXPORT __attribute__((visibility("default")))
#endif

namespace zhar {
namespace v3 {
namespace frontend {

using Token = ::zhar::frontend::Token;
using TokenKind = ::zhar::frontend::TokenKind;

class ZHAR_V3_EXPORT Lexer {
public:
    explicit Lexer(const std::string& source);
    
    std::vector<Token> tokenize();
    Token next_token();
    
    bool has_errors() const { return !errors.empty(); }
    const std::vector<Error>& get_errors() const { return errors; }
    
private:
    std::string source;
    size_t pos;
    uint32_t line;
    uint32_t col;
    std::vector<Error> errors;
    
    char current() const;
    char peek(size_t offset = 1) const;
    void advance();
    void skip_whitespace();
    bool match(char expected);
    bool is_at_end() const;
    
    Token scan_number(char first);
    Token scan_string(char quote);
    Token scan_identifier(char first);
    
    Span current_span() const;
    Span previous_span() const;
    Span span_from_to(size_t start_pos, size_t end_pos) const;
};

} // namespace frontend
} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_LEXER_H
