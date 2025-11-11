/**
 * ЖАР C++ Core v2 - Lexer (Tokenization)
 */

#ifndef ZHAR_TOKEN_H
#define ZHAR_TOKEN_H

#include "../../diagnostics/error.h"
#include <cstdint>
#include <string>
#include <vector>

namespace zhar {
namespace frontend {

// Token kinds
enum class TokenKind : uint16_t {
    // Literals
    NUMBER,
    STRING,
    IDENTIFIER,
    BOOLEAN,
    
    // Keywords (български)
    KW_АКО,      // ако
    KW_ИНАЧЕ,    // иначе
    KW_ДОКАТО,   // докато
    KW_ЗА,       // за
    KW_В,        // в
    KW_ФУНКЦИЯ,  // функция
    KW_ВРЪЩАЙ,   // връщай
    KW_КРАЙ,     // край
    KW_НЕКА,     // нека
    KW_ПЕЧАТ,    // печат
    KW_И,        // и
    KW_ИЛИ,      // или
    KW_НЕ,       // не
    
    // Operators
    OP_PLUS,      // +
    OP_MINUS,     // -
    OP_MULTIPLY,  // *
    OP_DIVIDE,    // /
    OP_MODULO,    // %
    OP_ASSIGN,    // =
    OP_EQ,        // ==
    OP_NE,        // !=
    OP_LT,        // <
    OP_LE,        // <=
    OP_GT,        // >
    OP_GE,        // >=
    OP_AND,       // &&
    OP_OR,        // ||
    OP_NOT,       // !
    
    // Symbols
    SYM_LPAREN,   // (
    SYM_RPAREN,   // )
    SYM_LBRACE,   // {
    SYM_RBRACE,   // }
    SYM_LBRACKET, // [
    SYM_RBRACKET, // ]
    SYM_COMMA,    // ,
    SYM_SEMICOLON,// ;
    SYM_COLON,    // :
    SYM_DOT,      // .
    SYM_ARROW,    // ->
    
    // Special
    EOF_TOKEN,
    ERROR_TOKEN
};

// Token
struct Token {
    TokenKind kind;
    std::string value;
    Span span;
    
    Token() : kind(TokenKind::ERROR_TOKEN), value(""), span() {}
    Token(TokenKind k, const std::string& v, const Span& s) : kind(k), value(v), span(s) {}
    
    bool is_keyword() const;
    bool is_operator() const;
    bool is_literal() const;
    
    static const char* kind_to_string(TokenKind kind);
};

// Lexer
class Lexer {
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
    void skip_comment();
    
    Token scan_number();
    Token scan_string();
    Token scan_identifier();
    Token scan_operator();
    
    Span current_span() const;
    Span span_from_to(size_t start_pos, size_t end_pos) const;
};

} // namespace frontend
} // namespace zhar

#endif // ZHAR_TOKEN_H

