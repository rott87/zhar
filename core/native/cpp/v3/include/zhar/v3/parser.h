/**
 * ЖАР C++ Core v3 - Parser Header
 */

#ifndef ZHAR_V3_PARSER_H
#define ZHAR_V3_PARSER_H

#include "lexer.h"
#include "../../frontend/ast/node.h"
#include <memory>
#include <vector>

// Export symbols
#ifdef _WIN32
    #define ZHAR_V3_EXPORT __declspec(dllexport)
#else
    #define ZHAR_V3_EXPORT __attribute__((visibility("default")))
#endif

namespace zhar {
namespace v3 {
namespace frontend {

class ZHAR_V3_EXPORT Parser {
public:
    explicit Parser(const std::vector<Token>& tokens);
    
    std::unique_ptr<::zhar::frontend::ast::Program> parse();
    
    bool has_errors() const { return !errors.empty(); }
    const std::vector<Error>& get_errors() const { return errors; }
    
private:
    std::vector<Token> tokens;
    size_t current;
    std::vector<Error> errors;
    
    const Token& peek() const;
    const Token& previous() const;
    bool is_at_end() const;
    bool check(TokenKind kind) const;
    bool match(TokenKind kind);
    const Token& advance();
    const Token& consume(TokenKind kind, const std::string& message);
    
    std::unique_ptr<::zhar::frontend::ast::Stmt> statement();
    std::unique_ptr<::zhar::frontend::ast::Stmt> let_statement();
    std::unique_ptr<::zhar::frontend::ast::Stmt> print_statement();
    std::unique_ptr<::zhar::frontend::ast::Stmt> expression_statement();
    
    std::unique_ptr<::zhar::frontend::ast::Expr> expression();
    std::unique_ptr<::zhar::frontend::ast::Expr> addition();
    std::unique_ptr<::zhar::frontend::ast::Expr> term();
    std::unique_ptr<::zhar::frontend::ast::Expr> factor();
    
    Span span_from_tokens(const Token& start, const Token& end) const;
};

} // namespace frontend
} // namespace v3
} // namespace zhar

#endif // ZHAR_V3_PARSER_H

