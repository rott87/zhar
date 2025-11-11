/**
 * ЖАР C++ Core v2 - Parser Implementation
 */

#include "parser.h"
#include "../lexer/token.h"
#include "../ast/node.h"
#include "../../diagnostics/error.h"
#include <stdexcept>

namespace zhar {
namespace frontend {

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
        return let_declaration();
    }
    if (match(TokenKind::KW_ФУНКЦИЯ)) {
        return function_declaration();
    }
    if (match(TokenKind::KW_ПЕЧАТ)) {
        return print_statement();
    }
    if (match(TokenKind::KW_АКО)) {
        return if_statement();
    }
    if (match(TokenKind::KW_ДОКАТО)) {
        return while_statement();
    }
    if (match(TokenKind::KW_ВРЪЩАЙ)) {
        return return_statement();
    }
    return expression_statement();
}

std::unique_ptr<ast::Stmt> Parser::declaration() {
    if (match(TokenKind::KW_НЕКА)) {
        return let_declaration();
    }
    if (match(TokenKind::KW_ФУНКЦИЯ)) {
        return function_declaration();
    }
    return statement();
}

std::unique_ptr<ast::Stmt> Parser::let_declaration() {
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

std::unique_ptr<ast::Stmt> Parser::function_declaration() {
    Token name_token = consume(TokenKind::IDENTIFIER, "Очаквах име на функция");
    consume(TokenKind::SYM_LPAREN, "Очаквах '('");
    
    std::vector<std::string> params;
    if (!check(TokenKind::SYM_RPAREN)) {
        do {
            Token param = consume(TokenKind::IDENTIFIER, "Очаквах параметър");
            params.push_back(param.value);
        } while (match(TokenKind::SYM_COMMA));
    }
    
    consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
    
    std::vector<std::unique_ptr<ast::Stmt>> body;
    while (!check(TokenKind::KW_КРАЙ) && !is_at_end()) {
        body.push_back(statement());
    }
    
    consume(TokenKind::KW_КРАЙ, "Очаквах 'край'");
    Span span = span_from_tokens(name_token, previous());
    return std::make_unique<ast::FunctionStmt>(span, name_token.value, params, std::move(body));
}

std::unique_ptr<ast::Stmt> Parser::print_statement() {
    Token print_token = previous();
    consume(TokenKind::SYM_LPAREN, "Очаквах '('");
    auto expr = expression();
    consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
    Span span = span_from_tokens(print_token, previous());
    return std::make_unique<ast::PrintStmt>(span, std::move(expr));
}

std::unique_ptr<ast::Stmt> Parser::if_statement() {
    Token if_token = previous();
    auto condition = expression();
    consume(TokenKind::KW_КРАЙ, "Очаквах 'край'"); // Simplified - should be "тогава"
    
    std::vector<std::unique_ptr<ast::Stmt>> then_branch;
    while (!check(TokenKind::KW_ИНАЧЕ) && !check(TokenKind::KW_КРАЙ) && !is_at_end()) {
        then_branch.push_back(statement());
    }
    
    std::vector<std::unique_ptr<ast::Stmt>> else_branch;
    if (match(TokenKind::KW_ИНАЧЕ)) {
        while (!check(TokenKind::KW_КРАЙ) && !is_at_end()) {
            else_branch.push_back(statement());
        }
    }
    
    consume(TokenKind::KW_КРАЙ, "Очаквах 'край'");
    Span span = span_from_tokens(if_token, previous());
    return std::make_unique<ast::IfStmt>(span, std::move(condition), std::move(then_branch), std::move(else_branch));
}

std::unique_ptr<ast::Stmt> Parser::while_statement() {
    Token while_token = previous();
    auto condition = expression();
    
    std::vector<std::unique_ptr<ast::Stmt>> body;
    while (!check(TokenKind::KW_КРАЙ) && !is_at_end()) {
        body.push_back(statement());
    }
    
    consume(TokenKind::KW_КРАЙ, "Очаквах 'край'");
    Span span = span_from_tokens(while_token, previous());
    return std::make_unique<ast::WhileStmt>(span, std::move(condition), std::move(body));
}

std::unique_ptr<ast::Stmt> Parser::return_statement() {
    Token return_token = previous();
    auto value = check(TokenKind::KW_КРАЙ) || is_at_end() 
        ? nullptr 
        : expression();
    Span span = span_from_tokens(return_token, previous());
    return std::make_unique<ast::ReturnStmt>(span, std::move(value));
}

std::unique_ptr<ast::Stmt> Parser::expression_statement() {
    auto expr = expression();
    Span span = expr->span;
    return std::make_unique<ast::ExprStmt>(span, std::move(expr));
}

std::unique_ptr<ast::Expr> Parser::expression() {
    return assignment();
}

std::unique_ptr<ast::Expr> Parser::assignment() {
    auto expr = logical_or();
    
    if (match(TokenKind::OP_ASSIGN)) {
        Token equals = previous();
        auto value = assignment();
        
        if (auto* name = dynamic_cast<ast::IdentifierExpr*>(expr.get())) {
            Span span = span_from_tokens(name->span, value->span);
            return std::make_unique<ast::AssignmentExpr>(span, name->name, std::move(value));
        }
        
        error(equals, "Невалидна цел за присвояване");
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::logical_or() {
    auto expr = logical_and();
    
    while (match(TokenKind::KW_ИЛИ)) {
        Token op = previous();
        auto right = logical_and();
        Span span = span_from_tokens(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), "или", std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::logical_and() {
    auto expr = equality();
    
    while (match(TokenKind::KW_И)) {
        Token op = previous();
        auto right = equality();
        Span span = span_from_tokens(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), "и", std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::equality() {
    auto expr = comparison();
    
    while (match(TokenKind::OP_EQ) || match(TokenKind::OP_NE)) {
        Token op = previous();
        auto right = comparison();
        Span span = span_from_tokens(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), op.value, std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::comparison() {
    auto expr = term();
    
    while (match(TokenKind::OP_LT) || match(TokenKind::OP_LE) || 
           match(TokenKind::OP_GT) || match(TokenKind::OP_GE)) {
        Token op = previous();
        auto right = term();
        Span span = span_from_tokens(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), op.value, std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::term() {
    auto expr = factor();
    
    while (match(TokenKind::OP_PLUS) || match(TokenKind::OP_MINUS)) {
        Token op = previous();
        auto right = factor();
        Span span = span_from_tokens(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), op.value, std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::factor() {
    auto expr = unary();
    
    while (match(TokenKind::OP_MULTIPLY) || match(TokenKind::OP_DIVIDE) || match(TokenKind::OP_MODULO)) {
        Token op = previous();
        auto right = unary();
        Span span = span_from_tokens(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), op.value, std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::unary() {
    if (match(TokenKind::OP_MINUS) || match(TokenKind::OP_NOT) || match(TokenKind::KW_НЕ)) {
        Token op = previous();
        auto right = unary();
        Span span = span_from_tokens(op.span, right->span);
        return std::make_unique<ast::UnaryExpr>(span, op.value, std::move(right));
    }
    
    return call();
}

std::unique_ptr<ast::Expr> Parser::call() {
    auto expr = primary();
    
    while (true) {
        if (match(TokenKind::SYM_LPAREN)) {
            std::vector<std::unique_ptr<ast::Expr>> args;
            if (!check(TokenKind::SYM_RPAREN)) {
                do {
                    args.push_back(expression());
                } while (match(TokenKind::SYM_COMMA));
            }
            Token paren = consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
            Span span = span_from_tokens(expr->span, paren.span);
            expr = std::make_unique<ast::CallExpr>(span, std::move(expr), std::move(args));
        } else {
            break;
        }
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::primary() {
    if (match(TokenKind::BOOLEAN)) {
        Token token = previous();
        bool value = (token.value == "истина" || token.value == "true");
        return std::make_unique<ast::BooleanExpr>(token.span, value);
    }
    
    if (match(TokenKind::NUMBER)) {
        Token token = previous();
        double value = std::stod(token.value);
        return std::make_unique<ast::NumberExpr>(token.span, value);
    }
    
    if (match(TokenKind::STRING)) {
        Token token = previous();
        return std::make_unique<ast::StringExpr>(token.span, token.value);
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
        "Неочакван токен при парсиране на primary"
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

Error Parser::error(const Token& token, const std::string& message) {
    return Error(ErrorCode::PARSE_UNEXPECTED_TOKEN, token.span, message);
}

void Parser::synchronize() {
    advance();
    
    while (!is_at_end()) {
        if (previous().kind == TokenKind::SYM_SEMICOLON) return;
        
        switch (peek().kind) {
            case TokenKind::KW_ФУНКЦИЯ:
            case TokenKind::KW_НЕКА:
            case TokenKind::KW_АКО:
            case TokenKind::KW_ДОКАТО:
            case TokenKind::KW_ВРЪЩАЙ:
                return;
            default:
                break;
        }
        
        advance();
    }
}

Span Parser::span_from_tokens(const Token& start, const Token& end) const {
    return Span(
        start.span.start_line, start.span.start_col,
        end.span.end_line, end.span.end_col,
        start.span.start_pos, end.span.end_pos
    );
}

} // namespace frontend
} // namespace zhar

