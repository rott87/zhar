/**
 * ЖАР C++ Core v2 - Lexer Implementation
 */

#include "token.h"
#include <cctype>
#include <algorithm>
#include <stdexcept>

namespace zhar {
namespace frontend {

// Token helper methods - Унифицирани
bool Token::is_keyword() const {
    return (kind >= TokenKind::KW_АКО && kind <= TokenKind::KW_КРАЙ) ||
           (kind >= TokenKind::KW_И && kind <= TokenKind::KW_НЕ) ||
           (kind >= TokenKind::KW_ФУНКЦИЯ && kind <= TokenKind::KW_КРАЙДОКАТО) ||
           (kind >= TokenKind::KW_НЕКА && kind <= TokenKind::KW_СТАТИЧНА) ||
           (kind >= TokenKind::KW_ПУБЛИЧЕН && kind <= TokenKind::KW_ВАЛИДИРАЙ);
}

bool Token::is_operator() const {
    return (kind >= TokenKind::OP_PLUS && kind <= TokenKind::OP_NOT);
}

bool Token::is_literal() const {
    return kind == TokenKind::NUMBER || 
           kind == TokenKind::STRING || 
           kind == TokenKind::BOOLEAN ||
           kind == TokenKind::IDENTIFIER;
}

bool Token::is_symbol() const {
    return kind >= TokenKind::SYM_LPAREN && kind <= TokenKind::SYM_ARROW;
}

bool Token::is_special() const {
    return kind == TokenKind::EOF_TOKEN || kind == TokenKind::ERROR_TOKEN;
}

std::string Token::to_string() const {
    std::string result = kind_to_string(kind);
    if (!value.empty() && kind != TokenKind::IDENTIFIER) {
        result += "(" + value + ")";
    }
    if (span.is_valid()) {
        result += " at " + span.to_string();
    }
    return result;
}

std::string Token::kind_to_display_string(TokenKind kind) {
    switch (kind) {
        case TokenKind::KW_АКО: return "ако";
        case TokenKind::KW_ИНАЧЕ: return "иначе";
        case TokenKind::KW_ДОКАТО: return "докато";
        case TokenKind::KW_ЗА: return "за";
        case TokenKind::KW_В: return "в";
        case TokenKind::KW_ФУНКЦИЯ: return "функция";
        case TokenKind::KW_ВРЪЩАЙ: return "връщай";
        case TokenKind::KW_КРАЙ: return "край";
        case TokenKind::KW_НЕКА: return "нека";
        case TokenKind::KW_ПЕЧАТ: return "печат";
        case TokenKind::KW_И: return "и";
        case TokenKind::KW_ИЛИ: return "или";
        case TokenKind::KW_НЕ: return "не";
        case TokenKind::OP_PLUS: return "+";
        case TokenKind::OP_MINUS: return "-";
        case TokenKind::OP_MULTIPLY: return "*";
        case TokenKind::OP_DIVIDE: return "/";
        case TokenKind::OP_MODULO: return "%";
        case TokenKind::OP_ASSIGN: return "=";
        case TokenKind::OP_EQ: return "==";
        case TokenKind::OP_NE: return "!=";
        case TokenKind::OP_LT: return "<";
        case TokenKind::OP_LE: return "<=";
        case TokenKind::OP_GT: return ">";
        case TokenKind::OP_GE: return ">=";
        case TokenKind::OP_AND: return "&&";
        case TokenKind::OP_OR: return "||";
        case TokenKind::OP_NOT: return "!";
        case TokenKind::SYM_LPAREN: return "(";
        case TokenKind::SYM_RPAREN: return ")";
        case TokenKind::SYM_LBRACE: return "{";
        case TokenKind::SYM_RBRACE: return "}";
        case TokenKind::SYM_LBRACKET: return "[";
        case TokenKind::SYM_RBRACKET: return "]";
        case TokenKind::SYM_COMMA: return ",";
        case TokenKind::SYM_SEMICOLON: return ";";
        case TokenKind::SYM_COLON: return ":";
        case TokenKind::SYM_DOT: return ".";
        default: return kind_to_string(kind);
    }
}

const char* Token::kind_to_string(TokenKind kind) {
    switch (kind) {
        // Literals
        case TokenKind::NUMBER: return "NUMBER";
        case TokenKind::STRING: return "STRING";
        case TokenKind::IDENTIFIER: return "IDENTIFIER";
        case TokenKind::BOOLEAN: return "BOOLEAN";
        
        // Keywords - Контролни структури
        case TokenKind::KW_АКО: return "KW_АКО";
        case TokenKind::KW_ИНАЧЕ: return "KW_ИНАЧЕ";
        case TokenKind::KW_ИНАЧЕ_АКО: return "KW_ИНАЧЕ_АКО";
        case TokenKind::KW_ТОГАВА: return "KW_ТОГАВА";
        case TokenKind::KW_ДОКАТО: return "KW_ДОКАТО";
        case TokenKind::KW_ЗА: return "KW_ЗА";
        case TokenKind::KW_В: return "KW_В";
        case TokenKind::KW_КРАЙ: return "KW_КРАЙ";
        
        // Keywords - Логически
        case TokenKind::KW_И: return "KW_И";
        case TokenKind::KW_ИЛИ: return "KW_ИЛИ";
        case TokenKind::KW_НЕ: return "KW_НЕ";
        
        // Keywords - Функции
        case TokenKind::KW_ФУНКЦИЯ: return "KW_ФУНКЦИЯ";
        case TokenKind::KW_МЕТОД: return "KW_МЕТОД";
        case TokenKind::KW_ВРЪЩАЙ: return "KW_ВРЪЩАЙ";
        case TokenKind::KW_КРАЙФУНКЦИЯ: return "KW_КРАЙФУНКЦИЯ";
        case TokenKind::KW_КРАЙАКО: return "KW_КРАЙАКО";
        case TokenKind::KW_КРАЙДОКАТО: return "KW_КРАЙДОКАТО";
        
        // Keywords - Декларации
        case TokenKind::KW_НЕКА: return "KW_НЕКА";
        case TokenKind::KW_СТОЙНОСТ: return "KW_СТОЙНОСТ";
        case TokenKind::KW_КОНСТАНТА: return "KW_КОНСТАНТА";
        case TokenKind::KW_СТАТИЧНА: return "KW_СТАТИЧНА";
        
        // Keywords - Видимост
        case TokenKind::KW_ПУБЛИЧЕН: return "KW_ПУБЛИЧЕН";
        case TokenKind::KW_ЧАСТЕН: return "KW_ЧАСТЕН";
        case TokenKind::KW_ЗАЩИТЕН: return "KW_ЗАЩИТЕН";
        case TokenKind::KW_ВИДИМОСТ: return "KW_ВИДИМОСТ";
        
        // Keywords - Булеви
        case TokenKind::KW_ИСТИНА: return "KW_ИСТИНА";
        case TokenKind::KW_ЛЪЖА: return "KW_ЛЪЖА";
        case TokenKind::KW_НЕОПРЕДЕЛЕНО: return "KW_НЕОПРЕДЕЛЕНО";
        case TokenKind::KW_НИЩО: return "KW_НИЩО";
        case TokenKind::KW_ПРАЗНО: return "KW_ПРАЗНО";
        
        // Keywords - Контролни
        case TokenKind::KW_ПРЕКЪСНИ: return "KW_ПРЕКЪСНИ";
        case TokenKind::KW_ПРОДЪЛЖИ: return "KW_ПРОДЪЛЖИ";
        case TokenKind::KW_ИЗЛЕЗ: return "KW_ИЗЛЕЗ";
        case TokenKind::KW_СПРИ: return "KW_СПРИ";
        case TokenKind::KW_ОПИТАЙ: return "KW_ОПИТАЙ";
        case TokenKind::KW_ХВАНИ: return "KW_ХВАНИ";
        case TokenKind::KW_НАКРАЯ: return "KW_НАКРАЯ";
        case TokenKind::KW_ХВЪРЛИ: return "KW_ХВЪРЛИ";
        
        // Keywords - Модули
        case TokenKind::KW_МОДУЛ: return "KW_МОДУЛ";
        case TokenKind::KW_ИМПОРТИРАЙ: return "KW_ИМПОРТИРАЙ";
        case TokenKind::KW_КАТО: return "KW_КАТО";
        case TokenKind::KW_ВСИЧКИ: return "KW_ВСИЧКИ";
        case TokenKind::KW_ЕКСПОРТИРАЙ: return "KW_ЕКСПОРТИРАЙ";
        case TokenKind::KW_КРАЙМОДУЛ: return "KW_КРАЙМОДУЛ";
        
        // Keywords - Типове
        case TokenKind::KW_ЦЯЛО: return "KW_ЦЯЛО";
        case TokenKind::KW_РЕАЛНО: return "KW_РЕАЛНО";
        case TokenKind::KW_НИЗ: return "KW_НИЗ";
        case TokenKind::KW_БУЛЕВ: return "KW_БУЛЕВ";
        case TokenKind::KW_СПИСЪК: return "KW_СПИСЪК";
        case TokenKind::KW_РЕЧНИК: return "KW_РЕЧНИК";
        case TokenKind::KW_МНОЖЕСТВО: return "KW_МНОЖЕСТВО";
        case TokenKind::KW_КОРТЕЖ: return "KW_КОРТЕЖ";
        case TokenKind::KW_ОБЕКТ: return "KW_ОБЕКТ";
        
        // Keywords - Цикли
        case TokenKind::KW_ЦИКЪЛ: return "KW_ЦИКЪЛ";
        case TokenKind::KW_ОТ: return "KW_ОТ";
        case TokenKind::KW_ДО: return "KW_ДО";
        case TokenKind::KW_СЪС_СТЪПКА: return "KW_СЪС_СТЪПКА";
        case TokenKind::KW_ВСЕКИ: return "KW_ВСЕКИ";
        
        // Keywords - Класове
        case TokenKind::KW_КЛАС: return "KW_КЛАС";
        case TokenKind::KW_НАСЛЕДИ: return "KW_НАСЛЕДИ";
        
        // Keywords - I/O
        case TokenKind::KW_ПЕЧАТ: return "KW_ПЕЧАТ";
        case TokenKind::KW_ПОКАЖИ: return "KW_ПОКАЖИ";
        case TokenKind::KW_ПРОЧЕТИ: return "KW_ПРОЧЕТИ";
        case TokenKind::KW_ЗАПИШИ: return "KW_ЗАПИШИ";
        
        // Keywords - Специални
        case TokenKind::KW_КАЖИ: return "KW_КАЖИ";
        case TokenKind::KW_ПРОВЕРИ: return "KW_ПРОВЕРИ";
        case TokenKind::KW_ВАЛИДИРАЙ: return "KW_ВАЛИДИРАЙ";
        
        // Operators
        case TokenKind::OP_PLUS: return "OP_PLUS";
        case TokenKind::OP_MINUS: return "OP_MINUS";
        case TokenKind::OP_MULTIPLY: return "OP_MULTIPLY";
        case TokenKind::OP_DIVIDE: return "OP_DIVIDE";
        case TokenKind::OP_MODULO: return "OP_MODULO";
        case TokenKind::OP_ASSIGN: return "OP_ASSIGN";
        case TokenKind::OP_ADD_ASSIGN: return "OP_ADD_ASSIGN";
        case TokenKind::OP_SUB_ASSIGN: return "OP_SUB_ASSIGN";
        case TokenKind::OP_MULTIPLY_ASSIGN: return "OP_MULTIPLY_ASSIGN";
        case TokenKind::OP_DIVIDE_ASSIGN: return "OP_DIVIDE_ASSIGN";
        case TokenKind::OP_MOD_ASSIGN: return "OP_MOD_ASSIGN";
        case TokenKind::OP_EQ: return "OP_EQ";
        case TokenKind::OP_NE: return "OP_NE";
        case TokenKind::OP_LT: return "OP_LT";
        case TokenKind::OP_LE: return "OP_LE";
        case TokenKind::OP_GT: return "OP_GT";
        case TokenKind::OP_GE: return "OP_GE";
        case TokenKind::OP_AND: return "OP_AND";
        case TokenKind::OP_OR: return "OP_OR";
        case TokenKind::OP_NOT: return "OP_NOT";
        
        // Symbols
        case TokenKind::SYM_LPAREN: return "SYM_LPAREN";
        case TokenKind::SYM_RPAREN: return "SYM_RPAREN";
        case TokenKind::SYM_LBRACE: return "SYM_LBRACE";
        case TokenKind::SYM_RBRACE: return "SYM_RBRACE";
        case TokenKind::SYM_LBRACKET: return "SYM_LBRACKET";
        case TokenKind::SYM_RBRACKET: return "SYM_RBRACKET";
        case TokenKind::SYM_COMMA: return "SYM_COMMA";
        case TokenKind::SYM_SEMICOLON: return "SYM_SEMICOLON";
        case TokenKind::SYM_COLON: return "SYM_COLON";
        case TokenKind::SYM_DOT: return "SYM_DOT";
        case TokenKind::SYM_ARROW: return "SYM_ARROW";
        
        // Special
        case TokenKind::EOF_TOKEN: return "EOF_TOKEN";
        case TokenKind::ERROR_TOKEN: return "ERROR_TOKEN";
        default: return "UNKNOWN";
    }
}

// Lexer implementation
Lexer::Lexer(const std::string& source)
    : source(source), pos(0), line(1), col(1) {
}

std::vector<Token> Lexer::tokenize() {
    std::vector<Token> tokens;
    errors.clear();
    
    while (!is_at_end()) {
        skip_whitespace();
        if (is_at_end()) break;
        
        Token token = next_token();
        if (token.kind != TokenKind::ERROR_TOKEN) {
            tokens.push_back(token);
        } else {
            // Skip unknown character
            advance();
        }
    }
    
    tokens.push_back(Token(TokenKind::EOF_TOKEN, "", current_span()));
    return tokens;
}

Token Lexer::next_token() {
    if (is_at_end()) {
        return Token(TokenKind::EOF_TOKEN, "", current_span());
    }
    
    char c = current();
    
    // Numbers
    if (std::isdigit(c)) {
        return scan_number();
    }
    
    // Strings
    if (c == '"' || c == '\'') {
        return scan_string();
    }
    
    // Identifiers and keywords
    if (std::isalpha(c) || c == '_' || (c >= 0x80)) {
        return scan_identifier();
    }
    
    // Operators and symbols
    if (c == '+' || c == '-' || c == '*' || c == '/' || c == '%' ||
        c == '=' || c == '!' || c == '<' || c == '>' || c == '&' || c == '|') {
        return scan_operator();
    }
    
    // Symbols
    if (c == '(') {
        advance();
        return Token(TokenKind::SYM_LPAREN, "(", current_span());
    }
    if (c == ')') {
        advance();
        return Token(TokenKind::SYM_RPAREN, ")", current_span());
    }
    if (c == '{') {
        advance();
        return Token(TokenKind::SYM_LBRACE, "{", current_span());
    }
    if (c == '}') {
        advance();
        return Token(TokenKind::SYM_RBRACE, "}", current_span());
    }
    if (c == '[') {
        advance();
        return Token(TokenKind::SYM_LBRACKET, "[", current_span());
    }
    if (c == ']') {
        advance();
        return Token(TokenKind::SYM_RBRACKET, "]", current_span());
    }
    if (c == ',') {
        advance();
        return Token(TokenKind::SYM_COMMA, ",", current_span());
    }
    if (c == ';') {
        advance();
        return Token(TokenKind::SYM_SEMICOLON, ";", current_span());
    }
    if (c == ':') {
        advance();
        return Token(TokenKind::SYM_COLON, ":", current_span());
    }
    if (c == '.') {
        advance();
        return Token(TokenKind::SYM_DOT, ".", current_span());
    }
    
    // Unknown character
    errors.push_back(Error(
        ErrorCode::LEX_UNEXPECTED_CHAR,
        current_span(),
        std::string("Неочакван символ: ") + c
    ));
    return Token(TokenKind::ERROR_TOKEN, std::string(1, c), current_span());
}

void Lexer::skip_whitespace() {
    while (!is_at_end()) {
        char c = current();
        if (c == ' ' || c == '\r' || c == '\t') {
            advance();
        } else if (c == '\n') {
            line++;
            col = 1;
            advance();
        } else if (c == '#') {
            skip_comment();
        } else {
            break;
        }
    }
}

void Lexer::skip_comment() {
    // Single-line comment
    while (!is_at_end() && current() != '\n') {
        advance();
    }
}

Token Lexer::scan_number() {
    size_t start = pos;
    size_t start_line = line;
    size_t start_col = col;
    
    while (std::isdigit(current())) {
        advance();
    }
    
    // Float
    if (current() == '.' && std::isdigit(peek(1))) {
        advance(); // consume '.'
        while (std::isdigit(current())) {
            advance();
        }
    }
    
    std::string value = source.substr(start, pos - start);
    Span span = span_from_to(start, pos);
    span.start_line = start_line;
    span.start_col = start_col;
    
    return Token(TokenKind::NUMBER, value, span);
}

Token Lexer::scan_string() {
    size_t start = pos;
    size_t start_line = line;
    size_t start_col = col;
    char quote = current();
    advance(); // consume opening quote
    
    std::string value;
    while (!is_at_end() && current() != quote) {
        if (current() == '\n') {
            errors.push_back(Error(
                ErrorCode::LEX_UNTERMINATED_STRING,
                span_from_to(start, pos),
                "Незавършен низ"
            ));
            return Token(TokenKind::ERROR_TOKEN, value, span_from_to(start, pos));
        }
        
        if (current() == '\\') {
            advance();
            if (is_at_end()) break;
            char esc = current();
            switch (esc) {
                case 'n': value += '\n'; break;
                case 't': value += '\t'; break;
                case 'r': value += '\r'; break;
                case '\\': value += '\\'; break;
                case '"': value += '"'; break;
                case '\'': value += '\''; break;
                default: value += esc; break;
            }
            advance();
        } else {
            value += current();
            advance();
        }
    }
    
    if (is_at_end()) {
        errors.push_back(Error(
            ErrorCode::LEX_UNTERMINATED_STRING,
            span_from_to(start, pos),
            "Незавършен низ"
        ));
        return Token(TokenKind::ERROR_TOKEN, value, span_from_to(start, pos));
    }
    
    advance(); // consume closing quote
    Span span = span_from_to(start, pos);
    span.start_line = start_line;
    span.start_col = start_col;
    
    return Token(TokenKind::STRING, value, span);
}

Token Lexer::scan_identifier() {
    size_t start = pos;
    size_t start_line = line;
    size_t start_col = col;
    
    while (!is_at_end() && (std::isalnum(current()) || current() == '_' || (current() >= 0x80))) {
        advance();
    }
    
    std::string value = source.substr(start, pos - start);
    Span span = span_from_to(start, pos);
    span.start_line = start_line;
    span.start_col = start_col;
    
    // Check for keywords
    TokenKind kind = TokenKind::IDENTIFIER;
    if (value == "ако") kind = TokenKind::KW_АКО;
    else if (value == "иначе") kind = TokenKind::KW_ИНАЧЕ;
    else if (value == "докато") kind = TokenKind::KW_ДОКАТО;
    else if (value == "за") kind = TokenKind::KW_ЗА;
    else if (value == "в") kind = TokenKind::KW_В;
    else if (value == "функция") kind = TokenKind::KW_ФУНКЦИЯ;
    else if (value == "връщай") kind = TokenKind::KW_ВРЪЩАЙ;
    else if (value == "край") kind = TokenKind::KW_КРАЙ;
    else if (value == "нека") kind = TokenKind::KW_НЕКА;
    else if (value == "печат") kind = TokenKind::KW_ПЕЧАТ;
    else if (value == "и") kind = TokenKind::KW_И;
    else if (value == "или") kind = TokenKind::KW_ИЛИ;
    else if (value == "не") kind = TokenKind::KW_НЕ;
    else if (value == "истина" || value == "true") {
        kind = TokenKind::BOOLEAN;
    } else if (value == "лъжа" || value == "false") {
        kind = TokenKind::BOOLEAN;
    }
    
    return Token(kind, value, span);
}

Token Lexer::scan_operator() {
    size_t start = pos;
    size_t start_line = line;
    size_t start_col = col;
    char c = current();
    advance();
    
    TokenKind kind;
    std::string value(1, c);
    
    // Two-character operators
    if (c == '=' && current() == '=') {
        advance();
        kind = TokenKind::OP_EQ;
        value = "==";
    } else if (c == '+' && current() == '=') {
        advance();
        kind = TokenKind::OP_ADD_ASSIGN;
        value = "+=";
    } else if (c == '-' && current() == '=') {
        advance();
        kind = TokenKind::OP_SUB_ASSIGN;
        value = "-=";
    } else if (c == '*' && current() == '=') {
        advance();
        kind = TokenKind::OP_MULTIPLY_ASSIGN;
        value = "*=";
    } else if (c == '/' && current() == '=') {
        advance();
        kind = TokenKind::OP_DIVIDE_ASSIGN;
        value = "/=";
    } else if (c == '%' && current() == '=') {
        advance();
        kind = TokenKind::OP_MOD_ASSIGN;
        value = "%=";
    } else if (c == '!' && current() == '=') {
        advance();
        kind = TokenKind::OP_NE;
        value = "!=";
    } else if (c == '<' && current() == '=') {
        advance();
        kind = TokenKind::OP_LE;
        value = "<=";
    } else if (c == '>' && current() == '=') {
        advance();
        kind = TokenKind::OP_GE;
        value = ">=";
    } else if (c == '&' && current() == '&') {
        advance();
        kind = TokenKind::OP_AND;
        value = "&&";
    } else if (c == '|' && current() == '|') {
        advance();
        kind = TokenKind::OP_OR;
        value = "||";
    } else {
        // Single-character operators
        switch (c) {
            case '+': kind = TokenKind::OP_PLUS; break;
            case '-': kind = TokenKind::OP_MINUS; break;
            case '*': kind = TokenKind::OP_MULTIPLY; break;
            case '/': kind = TokenKind::OP_DIVIDE; break;
            case '%': kind = TokenKind::OP_MODULO; break;
            case '=': kind = TokenKind::OP_ASSIGN; break;
            case '<': kind = TokenKind::OP_LT; break;
            case '>': kind = TokenKind::OP_GT; break;
            case '!': kind = TokenKind::OP_NOT; break;
            default: kind = TokenKind::ERROR_TOKEN; break;
        }
    }
    
    Span span = span_from_to(start, pos);
    span.start_line = start_line;
    span.start_col = start_col;
    
    return Token(kind, value, span);
}

char Lexer::current() const {
    if (pos >= source.length()) return '\0';
    return source[pos];
}

char Lexer::peek(size_t offset) const {
    size_t p = pos + offset;
    if (p >= source.length()) return '\0';
    return source[p];
}

void Lexer::advance() {
    if (pos < source.length()) {
        if (source[pos] == '\n') {
            line++;
            col = 1;
        } else {
            col++;
        }
        pos++;
    }
}

bool Lexer::is_at_end() const {
    return pos >= source.length();
}

Span Lexer::current_span() const {
    return Span(line, col, pos);
}

Span Lexer::span_from_to(size_t start_pos, size_t end_pos) const {
    // Calculate line/col from positions (simplified)
    uint32_t start_line = 1;
    uint32_t start_col = 1;
    uint32_t end_line = 1;
    uint32_t end_col = 1;
    
    for (size_t i = 0; i < start_pos && i < source.length(); ++i) {
        if (source[i] == '\n') {
            start_line++;
            start_col = 1;
        } else {
            start_col++;
        }
    }
    
    for (size_t i = start_pos; i < end_pos && i < source.length(); ++i) {
        if (source[i] == '\n') {
            end_line++;
            end_col = 1;
        } else {
            end_col++;
        }
    }
    
    return Span(start_line, start_col, end_line, end_col, start_pos, end_pos);
}

} // namespace frontend
} // namespace zhar

