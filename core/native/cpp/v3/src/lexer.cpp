/**
 * ЖАР C++ Core v3 - Lexer Implementation
 * Cyrillic Core Hardening 3.0.2
 * 
 * UTF-8 поддръжка и XID идентификатори за кирилица.
 */

#include "zhar/v3/lexer.h"
#include "zhar/v3/unicode.h"
#include <cctype>
#include <algorithm>

namespace zhar {
namespace v3 {
namespace frontend {

using namespace zhar::v3::unicode;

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
    advance();
    
    // Numbers
    if (std::isdigit(c) || c == '.') {
        return scan_number(c);
    }
    
    // Strings
    if (c == '"' || c == '\'') {
        return scan_string(c);
    }
    
    // Identifiers and keywords
    if (std::isalpha(c) || c == '_' || (c >= 0x80)) { // Support Unicode
        return scan_identifier(c);
    }
    
    // Operators
    if (c == '+') return Token(TokenKind::OP_PLUS, "+", previous_span());
    if (c == '-') return Token(TokenKind::OP_MINUS, "-", previous_span());
    if (c == '*') return Token(TokenKind::OP_MULTIPLY, "*", previous_span());
    if (c == '/') return Token(TokenKind::OP_DIVIDE, "/", previous_span());
    if (c == '%') return Token(TokenKind::OP_MODULO, "%", previous_span());
    if (c == '=') {
        if (match('=')) {
            return Token(TokenKind::OP_EQ, "==", span_from_to(pos - 2, pos));
        }
        return Token(TokenKind::OP_ASSIGN, "=", previous_span());
    }
    if (c == '!') {
        if (match('=')) {
            return Token(TokenKind::OP_NE, "!=", span_from_to(pos - 2, pos));
        }
        return Token(TokenKind::OP_NOT, "!", previous_span());
    }
    if (c == '<') {
        if (match('=')) {
            return Token(TokenKind::OP_LE, "<=", span_from_to(pos - 2, pos));
        }
        return Token(TokenKind::OP_LT, "<", previous_span());
    }
    if (c == '>') {
        if (match('=')) {
            return Token(TokenKind::OP_GE, ">=", span_from_to(pos - 2, pos));
        }
        return Token(TokenKind::OP_GT, ">", previous_span());
    }
    
    // Symbols
    if (c == '(') return Token(TokenKind::SYM_LPAREN, "(", previous_span());
    if (c == ')') return Token(TokenKind::SYM_RPAREN, ")", previous_span());
    if (c == '{') return Token(TokenKind::SYM_LBRACE, "{", previous_span());
    if (c == '}') return Token(TokenKind::SYM_RBRACE, "}", previous_span());
    if (c == '[') return Token(TokenKind::SYM_LBRACKET, "[", previous_span());
    if (c == ']') return Token(TokenKind::SYM_RBRACKET, "]", previous_span());
    if (c == ',') return Token(TokenKind::SYM_COMMA, ",", previous_span());
    if (c == ';') return Token(TokenKind::SYM_SEMICOLON, ";", previous_span());
    if (c == ':') return Token(TokenKind::SYM_COLON, ":", previous_span());
    if (c == '.') return Token(TokenKind::SYM_DOT, ".", previous_span());
    
    return Token(TokenKind::ERROR_TOKEN, std::string(1, c), previous_span());
}

Token Lexer::scan_number(char first) {
    size_t start = pos - 1;
    std::string value;
    value += first;
    
    bool has_dot = (first == '.');
    
    while (!is_at_end()) {
        char c = current();
        if (std::isdigit(c)) {
            value += c;
            advance();
        } else if (c == '.' && !has_dot) {
            value += c;
            has_dot = true;
            advance();
        } else {
            break;
        }
    }
    
    return Token(TokenKind::NUMBER, value, span_from_to(start, pos));
}

Token Lexer::scan_string(char quote) {
    size_t start = pos - 1;
    std::string value;
    
    while (!is_at_end() && current() != quote) {
        if (current() == '\\' && peek() != '\0') {
            advance(); // Skip backslash
            char esc = current();
            if (esc == 'n') value += '\n';
            else if (esc == 't') value += '\t';
            else if (esc == 'r') value += '\r';
            else if (esc == '\\') value += '\\';
            else if (esc == quote) value += quote;
            else value += esc;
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
            "Незатворен string"
        ));
        return Token(TokenKind::ERROR_TOKEN, value, span_from_to(start, pos));
    }
    
    advance(); // Skip closing quote
    return Token(TokenKind::STRING, value, span_from_to(start, pos));
}

Token Lexer::scan_identifier(char first) {
    size_t start = pos - 1;
    std::string value;
    
    // UTF-8 декодиране: консумирай първия символ като UTF-8
    // Ако е мултибайтов, трябва да консумираме всички байтове
    if (static_cast<uint8_t>(first) >= 0x80) {
        // Мултибайтов UTF-8 символ - върни се назад и декодирай
        pos = start;
        auto decoded = decode_utf8(source.data() + pos, source.length() - pos);
        if (decoded && is_xid_start(decoded->first)) {
            value = source.substr(pos, decoded->second);
            pos += decoded->second;
            col += 1; // UTF-8 символът е 1 колона
        } else {
            // Невалиден UTF-8 или не може да започне идентификатор
            pos = start + 1;
            return Token(TokenKind::ERROR_TOKEN, std::string(1, first), previous_span());
        }
    } else {
        value += first;
    }
    
    // Продължи да събираш символи
    while (!is_at_end()) {
        char c = current();
        
        if (static_cast<uint8_t>(c) >= 0x80) {
            // Мултибайтов UTF-8 символ
            auto decoded = decode_utf8(source.data() + pos, source.length() - pos);
            if (decoded && is_xid_continue(decoded->first)) {
                value += source.substr(pos, decoded->second);
                pos += decoded->second;
                col += 1;
            } else {
                break;
            }
        } else if (std::isalnum(c) || c == '_') {
            value += c;
            advance();
        } else {
            break;
        }
    }
    
    // Проверка за ключови думи (български)
    TokenKind kind = TokenKind::IDENTIFIER;
    if (value == "нека") kind = TokenKind::KW_НЕКА;
    else if (value == "печат") kind = TokenKind::KW_ПЕЧАТ;
    else if (value == "покажи") kind = TokenKind::KW_ПЕЧАТ;  // Alias
    else if (value == "ако") kind = TokenKind::KW_АКО;
    else if (value == "когато") kind = TokenKind::KW_АКО;    // Alias
    else if (value == "тогава") kind = TokenKind::KW_ТОГАВА;
    else if (value == "иначе") kind = TokenKind::KW_ИНАЧЕ;
    else if (value == "иначе_ако") kind = TokenKind::KW_ИНАЧЕ_АКО;
    else if (value == "докато") kind = TokenKind::KW_ДОКАТО;
    else if (value == "за") kind = TokenKind::KW_ЗА;
    else if (value == "в") kind = TokenKind::KW_В;
    else if (value == "функция") kind = TokenKind::KW_ФУНКЦИЯ;
    else if (value == "процедура") kind = TokenKind::KW_ФУНКЦИЯ;  // Alias
    else if (value == "връщай") kind = TokenKind::KW_ВРЪЩАЙ;
    else if (value == "край") kind = TokenKind::KW_КРАЙ;
    else if (value == "крайфункция") kind = TokenKind::KW_КРАЙ;
    else if (value == "крайако") kind = TokenKind::KW_КРАЙ;
    else if (value == "и") kind = TokenKind::KW_И;
    else if (value == "или") kind = TokenKind::KW_ИЛИ;
    else if (value == "не") kind = TokenKind::KW_НЕ;
    else if (value == "истина") kind = TokenKind::BOOLEAN;
    else if (value == "вярно") kind = TokenKind::BOOLEAN;
    else if (value == "лъжа") kind = TokenKind::BOOLEAN;
    else if (value == "невярно") kind = TokenKind::BOOLEAN;
    else if (value == "клас") kind = TokenKind::KW_КЛАС;
    else if (value == "нов") kind = TokenKind::KW_НОВ;
    else if (value == "моя") kind = TokenKind::KW_СЕБЕ_СИ;
    else if (value == "себе_си") kind = TokenKind::KW_СЕБЕ_СИ;
    else if (value == "константа") kind = TokenKind::KW_КОНСТАНТА;
    else if (value == "импортирай") kind = TokenKind::KW_ИМПОРТИРАЙ;
    else if (value == "от") kind = TokenKind::KW_ОТ;
    else if (value == "до") kind = TokenKind::KW_ДО;
    else if (value == "прекъсни") kind = TokenKind::KW_ПРЕКЪСНИ;
    else if (value == "продължи") kind = TokenKind::KW_ПРОДЪЛЖИ;
    else if (value == "опитай") kind = TokenKind::KW_ОПИТАЙ;
    else if (value == "хвани") kind = TokenKind::KW_ХВАНИ;
    else if (value == "накрая") kind = TokenKind::KW_НАКРАЯ;
    else if (value == "неопределено") kind = TokenKind::KW_НЕОПРЕДЕЛЕНО;
    else if (value == "нищо") kind = TokenKind::KW_НИЩО;
    
    return Token(kind, value, span_from_to(start, pos));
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
            // Comment
            while (!is_at_end() && current() != '\n') {
                advance();
            }
        } else {
            break;
        }
    }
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
    if (!is_at_end()) {
        if (current() == '\n') {
            line++;
            col = 1;
        } else {
            col++;
        }
        pos++;
    }
}

bool Lexer::match(char expected) {
    if (is_at_end()) return false;
    if (current() != expected) return false;
    advance();
    return true;
}

bool Lexer::is_at_end() const {
    return pos >= source.length();
}

Span Lexer::current_span() const {
    return Span(line, col, line, col, pos, pos);
}

Span Lexer::previous_span() const {
    size_t prev_pos = pos > 0 ? pos - 1 : 0;
    uint32_t prev_col = col > 1 ? col - 1 : 1;
    return Span(line, prev_col, line, prev_col, prev_pos, prev_pos);
}

Span Lexer::span_from_to(size_t start_pos, size_t end_pos) const {
    // Simplified - в реална имплементация трябва да се изчислява line/col
    return Span(line, 1, line, 1, static_cast<uint32_t>(start_pos), static_cast<uint32_t>(end_pos));
}

} // namespace frontend
} // namespace v3
} // namespace zhar

