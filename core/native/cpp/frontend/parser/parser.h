/**
 * ЖАР C++ Core v2 - Parser (AST Generation)
 */

#ifndef ZHAR_PARSER_H
#define ZHAR_PARSER_H

#include "../lexer/token.h"
#include "../ast/node.h"
#include "../../diagnostics/error.h"
#include <memory>
#include <vector>

namespace zhar {
namespace frontend {

class Parser {
public:
    explicit Parser(const std::vector<Token>& tokens);
    
    std::unique_ptr<ast::Program> parse();
    
    bool has_errors() const { return !errors.empty(); }
    const std::vector<Error>& get_errors() const { return errors; }
    
private:
    std::vector<Token> tokens;
    size_t current;
    std::vector<Error> errors;
    
    // Token access
    const Token& peek() const;
    const Token& peek(size_t offset) const;
    const Token& previous() const;
    bool is_at_end() const;
    bool check(TokenKind kind) const;
    bool match(TokenKind kind);
    const Token& advance();
    const Token& consume(TokenKind kind, const std::string& message);
    
    // Error handling
    Error error(const Token& token, const std::string& message);
    void synchronize();
    
    // Parsing methods
    std::unique_ptr<ast::Stmt> statement();
    std::unique_ptr<ast::Stmt> declaration();
    std::unique_ptr<ast::Stmt> let_declaration();
    std::unique_ptr<ast::Stmt> const_declaration();
    std::unique_ptr<ast::Stmt> function_declaration();
    std::unique_ptr<ast::Stmt> print_statement();
    std::unique_ptr<ast::Stmt> if_statement();
    std::unique_ptr<ast::Stmt> while_statement();
    std::unique_ptr<ast::Stmt> for_statement();
    std::unique_ptr<ast::Stmt> import_statement();
    std::unique_ptr<ast::Stmt> block_statement();
    std::unique_ptr<ast::Stmt> return_statement();
    std::unique_ptr<ast::Stmt> expression_statement();
    
    std::unique_ptr<ast::Expr> expression();
    std::unique_ptr<ast::Expr> assignment();
    std::unique_ptr<ast::Expr> logical_or();
    std::unique_ptr<ast::Expr> logical_and();
    std::unique_ptr<ast::Expr> equality();
    std::unique_ptr<ast::Expr> comparison();
    std::unique_ptr<ast::Expr> term();
    std::unique_ptr<ast::Expr> factor();
    std::unique_ptr<ast::Expr> unary();
    std::unique_ptr<ast::Expr> call();
    std::unique_ptr<ast::Expr> primary();
    
    // Helper
    Span span_from_tokens(const Token& start, const Token& end) const;
    Span span_from_spans(const Span& start, const Span& end) const;
};

} // namespace frontend
} // namespace zhar

#endif // ZHAR_PARSER_H


