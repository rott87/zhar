/**
 * ЖАР C++ Core v2 - Parser Implementation
 * 
 * Рекурсивен десцент парсър с error recovery според EBNF граматиката
 */

#include "parser.h"
#include "../lexer/token.h"
#include "../ast/node.h"
#include "../../diagnostics/error.h"
#include <stdexcept>
#include <algorithm>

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
            auto stmt = declaration();
            if (stmt) {
                program->statements.push_back(std::move(stmt));
            }
        } catch (...) {
            // Error recovery: synchronize and continue
            synchronize();
        }
    }
    
    // Update program span
    if (!program->statements.empty()) {
        program->span = span_from_tokens(tokens[0], previous());
    }
    
    return program;
}

std::unique_ptr<ast::Stmt> Parser::statement() {
    if (match(TokenKind::KW_НЕКА)) {
        return let_declaration();
    }
    if (match(TokenKind::KW_КОНСТАНТА)) {
        return const_declaration();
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
    if (match(TokenKind::KW_ЗА)) {
        return for_statement();
    }
    if (match(TokenKind::KW_ВРЪЩАЙ)) {
        return return_statement();
    }
    if (match(TokenKind::KW_ИМПОРТИРАЙ)) {
        return import_statement();
    }
    if (match(TokenKind::SYM_LBRACE)) {
        return block_statement();
    }
    return expression_statement();
}

std::unique_ptr<ast::Stmt> Parser::declaration() {
    if (match(TokenKind::KW_НЕКА)) {
        return let_declaration();
    }
    if (match(TokenKind::KW_КОНСТАНТА)) {
        return const_declaration();
    }
    if (match(TokenKind::KW_ФУНКЦИЯ)) {
        return function_declaration();
    }
    return statement();
}

std::unique_ptr<ast::Stmt> Parser::let_declaration() {
    Token name_token = consume(TokenKind::IDENTIFIER, "Очаквах идентификатор");
    if (name_token.kind == TokenKind::ERROR_TOKEN) {
        synchronize();
        return nullptr;
    }
    
    consume(TokenKind::OP_ASSIGN, "Очаквах '='");
    auto value = expression();
    if (!value) {
        synchronize();
        return nullptr;
    }
    
    Span span = span_from_tokens(name_token, previous());
    return std::make_unique<ast::LetStmt>(span, name_token.value, std::move(value));
}

std::unique_ptr<ast::Stmt> Parser::const_declaration() {
    Token name_token = consume(TokenKind::IDENTIFIER, "Очаквах идентификатор");
    if (name_token.kind == TokenKind::ERROR_TOKEN) {
        synchronize();
        return nullptr;
    }
    
    consume(TokenKind::OP_ASSIGN, "Очаквах '='");
    auto value = expression();
    if (!value) {
        synchronize();
        return nullptr;
    }
    
    Span span = span_from_tokens(name_token, previous());
    return std::make_unique<ast::ConstStmt>(span, name_token.value, std::move(value));
}

std::unique_ptr<ast::Stmt> Parser::function_declaration() {
    Token name_token = consume(TokenKind::IDENTIFIER, "Очаквах име на функция");
    if (name_token.kind == TokenKind::ERROR_TOKEN) {
        synchronize();
        return nullptr;
    }
    
    consume(TokenKind::SYM_LPAREN, "Очаквах '('");
    
    std::vector<std::string> params;
    if (!check(TokenKind::SYM_RPAREN)) {
        do {
            Token param = consume(TokenKind::IDENTIFIER, "Очаквах параметър");
            if (param.kind != TokenKind::ERROR_TOKEN) {
                params.push_back(param.value);
            }
        } while (match(TokenKind::SYM_COMMA));
    }
    
    consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
    
    std::vector<std::unique_ptr<ast::Stmt>> body;
    while (!check(TokenKind::KW_КРАЙ) && !is_at_end()) {
        auto stmt = statement();
        if (stmt) {
            body.push_back(std::move(stmt));
        } else {
            synchronize();
        }
    }
    
    consume(TokenKind::KW_КРАЙ, "Очаквах 'край'");
    Span span = span_from_tokens(name_token, previous());
    return std::make_unique<ast::FunctionStmt>(span, name_token.value, params, std::move(body));
}

std::unique_ptr<ast::Stmt> Parser::print_statement() {
    Token print_token = previous();
    consume(TokenKind::SYM_LPAREN, "Очаквах '('");
    auto expr = expression();
    if (!expr) {
        synchronize();
        return nullptr;
    }
    consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
    Span span = span_from_tokens(print_token, previous());
    return std::make_unique<ast::PrintStmt>(span, std::move(expr));
}

std::unique_ptr<ast::Stmt> Parser::if_statement() {
    Token if_token = previous();
    auto condition = expression();
    if (!condition) {
        synchronize();
        return nullptr;
    }
    
    // Check for "тогава" keyword (optional in some dialects)
    if (match(TokenKind::KW_ТОГАВА)) {
        // Explicit "тогава" keyword
    }
    
    std::vector<std::unique_ptr<ast::Stmt>> then_branch;
    while (!check(TokenKind::KW_ИНАЧЕ) && !check(TokenKind::KW_ИНАЧЕ_АКО) && 
           !check(TokenKind::KW_КРАЙ) && !check(TokenKind::KW_КРАЙАКО) && !is_at_end()) {
        auto stmt = statement();
        if (stmt) {
            then_branch.push_back(std::move(stmt));
        } else {
            synchronize();
        }
    }
    
    std::vector<std::unique_ptr<ast::Stmt>> else_branch;
    if (match(TokenKind::KW_ИНАЧЕ_АКО)) {
        // else-if chain (simplified - treat as else for now)
        auto else_if_condition = expression();
        if (else_if_condition) {
            std::vector<std::unique_ptr<ast::Stmt>> else_if_body;
            while (!check(TokenKind::KW_ИНАЧЕ) && !check(TokenKind::KW_КРАЙ) && !is_at_end()) {
                auto stmt = statement();
                if (stmt) {
                    else_if_body.push_back(std::move(stmt));
                } else {
                    synchronize();
                }
            }
            // For now, add else-if as else branch (can be extended later)
            else_branch = std::move(else_if_body);
        }
    }
    
    if (match(TokenKind::KW_ИНАЧЕ)) {
        while (!check(TokenKind::KW_КРАЙ) && !check(TokenKind::KW_КРАЙАКО) && !is_at_end()) {
            auto stmt = statement();
            if (stmt) {
                else_branch.push_back(std::move(stmt));
            } else {
                synchronize();
            }
        }
    }
    
    // Consume "край" or "крайако"
    if (match(TokenKind::KW_КРАЙАКО) || match(TokenKind::KW_КРАЙ)) {
        // Consumed
    }
    
    Span span = span_from_tokens(if_token, previous());
    return std::make_unique<ast::IfStmt>(span, std::move(condition), std::move(then_branch), std::move(else_branch));
}

std::unique_ptr<ast::Stmt> Parser::while_statement() {
    Token while_token = previous();
    auto condition = expression();
    if (!condition) {
        synchronize();
        return nullptr;
    }
    
    // Optional "направи" keyword
    if (match(TokenKind::IDENTIFIER)) {
        // Check if it's "направи" (not a keyword in our enum, treat as identifier)
        if (previous().value != "направи") {
            // Put it back
            current--;
        }
    }
    
    std::vector<std::unique_ptr<ast::Stmt>> body;
    while (!check(TokenKind::KW_КРАЙ) && !check(TokenKind::KW_КРАЙДОКАТО) && !is_at_end()) {
        auto stmt = statement();
        if (stmt) {
            body.push_back(std::move(stmt));
        } else {
            synchronize();
        }
    }
    
    // Consume "край" or "крайдокато"
    if (match(TokenKind::KW_КРАЙДОКАТО) || match(TokenKind::KW_КРАЙ)) {
        // Consumed
    }
    
    Span span = span_from_tokens(while_token, previous());
    return std::make_unique<ast::WhileStmt>(span, std::move(condition), std::move(body));
}

std::unique_ptr<ast::Stmt> Parser::for_statement() {
    Token for_token = previous();
    Token var_token = consume(TokenKind::IDENTIFIER, "Очаквах идентификатор");
    if (var_token.kind == TokenKind::ERROR_TOKEN) {
        synchronize();
        return nullptr;
    }
    
    consume(TokenKind::KW_В, "Очаквах 'в'");
    auto iterable = expression();
    if (!iterable) {
        synchronize();
        return nullptr;
    }
    
    // Optional "направи" keyword
    if (match(TokenKind::IDENTIFIER)) {
        if (previous().value != "направи") {
            current--;
        }
    }
    
    std::vector<std::unique_ptr<ast::Stmt>> body;
    while (!check(TokenKind::KW_КРАЙ) && !is_at_end()) {
        auto stmt = statement();
        if (stmt) {
            body.push_back(std::move(stmt));
        } else {
            synchronize();
        }
    }
    
    consume(TokenKind::KW_КРАЙ, "Очаквах 'край'");
    Span span = span_from_tokens(for_token, previous());
    return std::make_unique<ast::ForStmt>(span, var_token.value, std::move(iterable), std::move(body));
}

std::unique_ptr<ast::Stmt> Parser::return_statement() {
    Token return_token = previous();
    auto value = check(TokenKind::KW_КРАЙ) || is_at_end() 
        ? nullptr 
        : expression();
    Span span = span_from_tokens(return_token, previous());
    return std::make_unique<ast::ReturnStmt>(span, std::move(value));
}

std::unique_ptr<ast::Stmt> Parser::import_statement() {
    Token import_token = previous();
    auto module_expr = expression();
    if (!module_expr) {
        synchronize();
        return nullptr;
    }
    
    // Extract string from expression (should be StringExpr)
    std::string module_name;
    if (auto* str_expr = dynamic_cast<ast::StringExpr*>(module_expr.get())) {
        module_name = str_expr->value;
    }
    
    std::string alias;
    if (match(TokenKind::KW_КАТО)) {
        Token alias_token = consume(TokenKind::IDENTIFIER, "Очаквах име след 'като'");
        if (alias_token.kind != TokenKind::ERROR_TOKEN) {
            alias = alias_token.value;
        }
    }
    
    Span span = span_from_tokens(import_token, previous());
    return std::make_unique<ast::ImportStmt>(span, module_name, alias);
}

std::unique_ptr<ast::Stmt> Parser::block_statement() {
    Token brace_token = previous();
    std::vector<std::unique_ptr<ast::Stmt>> statements;
    
    while (!check(TokenKind::SYM_RBRACE) && !is_at_end()) {
        auto stmt = statement();
        if (stmt) {
            statements.push_back(std::move(stmt));
        } else {
            synchronize();
        }
    }
    
    consume(TokenKind::SYM_RBRACE, "Очаквах '}'");
    Span span = span_from_tokens(brace_token, previous());
    return std::make_unique<ast::BlockStmt>(span, std::move(statements));
}

std::unique_ptr<ast::Stmt> Parser::expression_statement() {
    auto expr = expression();
    if (!expr) {
        synchronize();
        return nullptr;
    }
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
        
        if (!value) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                equals.span,
                "Очаквах израз след '='"
            ));
            return expr;
        }
        
        if (auto* name = dynamic_cast<ast::IdentifierExpr*>(expr.get())) {
            Span span = span_from_spans(name->span, value->span);
            return std::make_unique<ast::AssignmentExpr>(span, name->name, std::move(value));
        }
        
        errors.push_back(Error(
            ErrorCode::PARSE_INVALID_EXPRESSION,
            equals.span,
            "Невалидна цел за присвояване"
        ));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::logical_or() {
    auto expr = logical_and();
    
    while (match(TokenKind::KW_ИЛИ)) {
        Token op = previous();
        auto right = logical_and();
        if (!right) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                op.span,
                "Очаквах израз след 'или'"
            ));
            break;
        }
        Span span = span_from_spans(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), "или", std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::logical_and() {
    auto expr = equality();
    
    while (match(TokenKind::KW_И)) {
        Token op = previous();
        auto right = equality();
        if (!right) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                op.span,
                "Очаквах израз след 'и'"
            ));
            break;
        }
        Span span = span_from_spans(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), "и", std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::equality() {
    auto expr = comparison();
    
    while (match(TokenKind::OP_EQ) || match(TokenKind::OP_NE)) {
        Token op = previous();
        auto right = comparison();
        if (!right) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                op.span,
                "Очаквах израз след оператор за сравнение"
            ));
            break;
        }
        Span span = span_from_spans(expr->span, right->span);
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
        if (!right) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                op.span,
                "Очаквах израз след оператор за сравнение"
            ));
            break;
        }
        Span span = span_from_spans(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), op.value, std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::term() {
    auto expr = factor();
    
    while (match(TokenKind::OP_PLUS) || match(TokenKind::OP_MINUS)) {
        Token op = previous();
        auto right = factor();
        if (!right) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                op.span,
                "Очаквах израз след оператор"
            ));
            break;
        }
        Span span = span_from_spans(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), op.value, std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::factor() {
    auto expr = unary();
    
    while (match(TokenKind::OP_MULTIPLY) || match(TokenKind::OP_DIVIDE) || match(TokenKind::OP_MODULO)) {
        Token op = previous();
        auto right = unary();
        if (!right) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                op.span,
                "Очаквах израз след оператор"
            ));
            break;
        }
        Span span = span_from_spans(expr->span, right->span);
        expr = std::make_unique<ast::BinaryExpr>(span, std::move(expr), op.value, std::move(right));
    }
    
    return expr;
}

std::unique_ptr<ast::Expr> Parser::unary() {
    if (match(TokenKind::OP_MINUS) || match(TokenKind::OP_NOT) || match(TokenKind::KW_НЕ)) {
        Token op = previous();
        auto right = unary();
        if (!right) {
            errors.push_back(Error(
                ErrorCode::PARSE_INVALID_EXPRESSION,
                op.span,
                "Очаквах израз след унарен оператор"
            ));
            // Return dummy expression
            return std::make_unique<ast::NumberExpr>(op.span, 0.0);
        }
        Span span = span_from_spans(op.span, right->span);
        return std::make_unique<ast::UnaryExpr>(span, op.value, std::move(right));
    }
    
    return call();
}

std::unique_ptr<ast::Expr> Parser::call() {
    auto expr = primary();
    
    while (true) {
        if (match(TokenKind::SYM_LPAREN)) {
            // Function call
            std::vector<std::unique_ptr<ast::Expr>> args;
            if (!check(TokenKind::SYM_RPAREN)) {
                do {
                    auto arg = expression();
                    if (arg) {
                        args.push_back(std::move(arg));
                    }
                } while (match(TokenKind::SYM_COMMA));
            }
            Token paren = consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
            Span span = span_from_spans(expr->span, paren.span);
            expr = std::make_unique<ast::CallExpr>(span, std::move(expr), std::move(args));
        } else if (match(TokenKind::SYM_LBRACKET)) {
            // Index or slice
            if (check(TokenKind::SYM_COLON) || (check(TokenKind::SYM_RBRACKET) && peek(1).kind == TokenKind::SYM_COLON)) {
                // Slice expression
                auto start = check(TokenKind::SYM_COLON) ? nullptr : expression();
                if (match(TokenKind::SYM_COLON)) {
                    auto end = check(TokenKind::SYM_COLON) || check(TokenKind::SYM_RBRACKET) ? nullptr : expression();
                    std::unique_ptr<ast::Expr> step = nullptr;
                    if (match(TokenKind::SYM_COLON)) {
                        step = check(TokenKind::SYM_RBRACKET) ? nullptr : expression();
                    }
                    consume(TokenKind::SYM_RBRACKET, "Очаквах ']'");
                    Span span = span_from_spans(expr->span, previous().span);
                    expr = std::make_unique<ast::SliceExpr>(span, std::move(expr), std::move(start), std::move(end), std::move(step));
                } else {
                    // Just index
                    consume(TokenKind::SYM_RBRACKET, "Очаквах ']'");
                    Span span = span_from_spans(expr->span, previous().span);
                    expr = std::make_unique<ast::IndexExpr>(span, std::move(expr), std::move(start));
                }
            } else {
                // Index expression
                auto index = expression();
                consume(TokenKind::SYM_RBRACKET, "Очаквах ']'");
                Span span = span_from_spans(expr->span, previous().span);
                expr = std::make_unique<ast::IndexExpr>(span, std::move(expr), std::move(index));
            }
        } else if (match(TokenKind::SYM_DOT)) {
            // Attribute access
            Token attr_token = consume(TokenKind::IDENTIFIER, "Очаквах идентификатор");
            if (attr_token.kind == TokenKind::ERROR_TOKEN) {
                break;
            }
            Span span = span_from_spans(expr->span, attr_token.span);
            expr = std::make_unique<ast::AttributeAccessExpr>(span, std::move(expr), attr_token.value);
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
    
    if (match(TokenKind::KW_НИЩО) || match(TokenKind::KW_НЕОПРЕДЕЛЕНО)) {
        Token token = previous();
        return std::make_unique<ast::NullExpr>(token.span);
    }
    
    if (match(TokenKind::IDENTIFIER)) {
        Token token = previous();
        return std::make_unique<ast::IdentifierExpr>(token.span, token.value);
    }
    
    if (match(TokenKind::SYM_LBRACKET)) {
        // List literal
        std::vector<std::unique_ptr<ast::Expr>> elements;
        if (!check(TokenKind::SYM_RBRACKET)) {
            do {
                auto elem = expression();
                if (elem) {
                    elements.push_back(std::move(elem));
                }
            } while (match(TokenKind::SYM_COMMA));
        }
        Token bracket = consume(TokenKind::SYM_RBRACKET, "Очаквах ']'");
        Span span = span_from_spans(previous().span, bracket.span);
        return std::make_unique<ast::ListExpr>(span, std::move(elements));
    }
    
    if (match(TokenKind::SYM_LBRACE)) {
        // Dict literal
        std::vector<std::pair<std::unique_ptr<ast::Expr>, std::unique_ptr<ast::Expr>>> pairs;
        if (!check(TokenKind::SYM_RBRACE)) {
            do {
                auto key = expression();
                consume(TokenKind::SYM_COLON, "Очаквах ':'");
                auto value = expression();
                if (key && value) {
                    pairs.emplace_back(std::move(key), std::move(value));
                }
            } while (match(TokenKind::SYM_COMMA));
        }
        Token brace = consume(TokenKind::SYM_RBRACE, "Очаквах '}'");
        Span span = span_from_spans(previous().span, brace.span);
        return std::make_unique<ast::DictExpr>(span, std::move(pairs));
    }
    
    if (match(TokenKind::SYM_LPAREN)) {
        auto expr = expression();
        consume(TokenKind::SYM_RPAREN, "Очаквах ')'");
        return expr;
    }
    
    // Error: unexpected token
    Span span = is_at_end() ? previous().span : peek().span;
    errors.push_back(Error(
        ErrorCode::PARSE_UNEXPECTED_TOKEN,
        span,
        "Неочакван токен при парсиране на primary израз"
    ));
    
    // Return dummy expression to allow parsing to continue
    return std::make_unique<ast::NumberExpr>(span, 0.0);
}

const Token& Parser::peek() const {
    return tokens[current];
}

const Token& Parser::peek(size_t offset) const {
    if (current + offset >= tokens.size()) {
        return tokens.back(); // Return last token (EOF) if out of bounds
    }
    return tokens[current + offset];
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
        message + " (получен: " + Token::kind_to_string(peek().kind) + ")"
    ));
    
    // Return a dummy token to allow parsing to continue
    static Token dummy(TokenKind::ERROR_TOKEN, "", Span());
    return dummy;
}

Error Parser::error(const Token& token, const std::string& message) {
    return Error(ErrorCode::PARSE_UNEXPECTED_TOKEN, token.span, message);
}

void Parser::synchronize() {
    // Skip tokens until we find a synchronization point
    advance();
    
    while (!is_at_end()) {
        // If we hit a semicolon, we're probably at the end of a statement
        if (previous().kind == TokenKind::SYM_SEMICOLON) return;
        
        // If we hit a closing brace, we're probably at the end of a block
        if (previous().kind == TokenKind::SYM_RBRACE) return;
        
        // If we hit a keyword that starts a statement, we can start parsing again
        switch (peek().kind) {
            case TokenKind::KW_ФУНКЦИЯ:
            case TokenKind::KW_НЕКА:
            case TokenKind::KW_КОНСТАНТА:
            case TokenKind::KW_АКО:
            case TokenKind::KW_ДОКАТО:
            case TokenKind::KW_ЗА:
            case TokenKind::KW_ВРЪЩАЙ:
            case TokenKind::KW_ПЕЧАТ:
            case TokenKind::KW_ИМПОРТИРАЙ:
            case TokenKind::KW_КРАЙ:
            case TokenKind::KW_КРАЙАКО:
            case TokenKind::KW_КРАЙДОКАТО:
            case TokenKind::KW_КРАЙФУНКЦИЯ:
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

Span Parser::span_from_spans(const Span& start, const Span& end) const {
    return Span(
        start.start_line, start.start_col,
        end.end_line, end.end_col,
        start.start_pos, end.end_pos
    );
}

} // namespace frontend
} // namespace zhar
