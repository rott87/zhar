/**
 * ЖАР C++ Core v3 - Parser Implementation
 * 
 * Минимална имплементация за числа и суми
 */

#include "zhar/v3/parser.h"
#include "zhar/v3/lexer.h"
#include "../../diagnostics/error.h"
#include <stdexcept>

namespace zhar {
namespace v3 {
namespace frontend {

namespace ast = ::zhar::frontend::ast;

Parser::Parser(const std::vector<Token>& tokens)
    : tokens(tokens), current(0) {
}

std::unique_ptr<ast::Program> Parser::parse() {
    auto program = std::make_unique<ast::Program>();
    errors.clear();
    
    while (!is_at_end()) {
        try {
            program->statements.push_back(statement());
        } catch (const std::runtime_error& e) {
            // Convert runtime_error to Error
            Span span = is_at_end() ? previous().span : peek().span;
            errors.push_back(Error(
                ErrorCode::PARSE_UNEXPECTED_TOKEN,
                span,
                e.what()
            ));
            // Skip to next statement by advancing
            if (!is_at_end()) advance();
        }
    }
    
    return program;
}

std::unique_ptr<ast::Stmt> Parser::statement() {
    if (match(TokenKind::KW_НЕКА)) {
        return let_statement();
    }
    if (match(TokenKind::KW_ПЕЧАТ)) {
        return print_statement();
    }
    return expression_statement();
}

std::unique_ptr<ast::Stmt> Parser::let_statement() {
    Token name_token = consume(TokenKind::IDENTIFIER, "Очаквах идентификатор");
    if (name_token.kind == TokenKind::ERROR_TOKEN) {
        // Return dummy statement on error
        return std::make_unique<ast::ExprStmt>(Span(), std::make_unique<ast::NumberExpr>(Span(), 0.0));
    }
    
    consume(TokenKind::OP_ASSIGN, "Очаквах '='");
    auto value = expression();
    Span span = span_from_tokens(name_token, previous());
    return std::make_unique<ast::LetStmt>(span, name_token.value, std::move(value));
}

std::unique_ptr<ast::Stmt> Parser::print_statement() {
    Token print_token = previous(); // KW_ПЕЧАТ
    auto expr = expression();
    Span span = span_from_tokens(print_token, previous());
    return std::make_unique<ast::PrintStmt>(span, std::move(expr));
}

std::unique_ptr<ast::Stmt> Parser::expression_statement() {
    size_t start = current;
    auto expr = expression();
    Token start_token = tokens[start > 0 ? start - 1 : 0];
    Token end_token = previous();
    Span span = span_from_tokens(start_token, end_token);
    return std::make_unique<ast::ExprStmt>(span, std::move(expr));
}

std::unique_ptr<ast::Expr> Parser::expression() {
    return addition();
}

std::unique_ptr<ast::Expr> Parser::addition() {
    auto expr = term();
    
    while (match(TokenKind::OP_PLUS) || match(TokenKind::OP_MINUS)) {
        Token op = previous();
        auto right = term();
        Span span = Span(
            expr->span.start_line, expr->span.start_col,
            right->span.end_line, right->span.end_col,
            expr->span.start_pos, right->span.end_pos
        );
        expr = std::make_unique<ast::BinaryExpr>(
            span,
            std::move(expr),
            op.value,
            std::move(right)
        );
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::term() {
    auto expr = factor();
    
    while (match(TokenKind::OP_MULTIPLY) || match(TokenKind::OP_DIVIDE)) {
        Token op = previous();
        auto right = factor();
        Span span = Span(
            expr->span.start_line, expr->span.start_col,
            right->span.end_line, right->span.end_col,
            expr->span.start_pos, right->span.end_pos
        );
        expr = std::make_unique<ast::BinaryExpr>(
            span,
            std::move(expr),
            op.value,
            std::move(right)
        );
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::factor() {
    if (match(TokenKind::NUMBER)) {
        Token token = previous();
        double value = std::stod(token.value);
        return std::make_unique<ast::NumberExpr>(token.span, value);
    }
    
    if (match(TokenKind::IDENTIFIER)) {
        Token token = previous();
        return std::make_unique<ast::IdentifierExpr>(token.span, token.value);
    }
    
    if (match(TokenKind::SYM_LPAREN)) {
        auto expr = expression();
        consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
        return expr;
    }
    
    // Add error instead of throwing
    Span span = is_at_end() ? previous().span : peek().span;
    errors.push_back(Error(
        ErrorCode::PARSE_UNEXPECTED_TOKEN,
        span,
        "Неочакван токен при парсиране на factor"
    ));
    
    // Return a dummy number expression to allow parsing to continue
    return std::make_unique<ast::NumberExpr>(span, 0.0);
}

const Token& Parser::peek() const {
    return tokens[current];
}

const Token& Parser::previous() const {
    return tokens[current - 1];
}

bool Parser::is_at_end() const {
    return peek().kind == TokenKind::EOF_TOKEN;
}

bool Parser::check(TokenKind kind) const {
    if (is_at_end()) return false;
    return peek().kind == kind;
}

bool Parser::match(TokenKind kind) {
    if (check(kind)) {
        advance();
        return true;
    }
    return false;
}

const Token& Parser::advance() {
    if (!is_at_end()) current++;
    return previous();
}

const Token& Parser::consume(TokenKind kind, const std::string& message) {
    if (check(kind)) return advance();
    
    // Add error instead of throwing
    Span span = is_at_end() ? previous().span : peek().span;
    errors.push_back(Error(
        ErrorCode::PARSE_UNEXPECTED_TOKEN,
        span,
        message
    ));
    
    // Return a dummy token to allow parsing to continue
    static Token dummy(TokenKind::ERROR_TOKEN, "", Span());
    return dummy;
}

Span Parser::span_from_tokens(const Token& start, const Token& end) const {
    return Span(
        start.span.start_line, start.span.start_col,
        end.span.end_line, end.span.end_col,
        start.span.start_pos, end.span.end_pos
    );
}

} // namespace frontend
} // namespace v3
} // namespace zhar

