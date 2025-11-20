/**
 * ЖАР C++ Core v2 - Lexer Implementation
 * 
 * Unicode-first, правилен и устойчив лексер с пълно сканиране
 * Не разчита на isalpha/isalnum - използва Unicode утилити
 */

#include "token.h"
#include "../unicode_utils.h"
#include <algorithm>
#include <stdexcept>
#include <locale>
#include <codecvt>
#include <string_view>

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

// Използвай Unicode утилити от unicode_utils.h
// Не разчита на std::isalpha/isalnum - използва Unicode категории (ICU или fallback)
// Функциите са в namespace zhar::unicode

// Helper to read UTF-8 character and advance
static char32_t read_utf8_char(const std::string& str, size_t& pos) {
    if (pos >= str.length()) return 0;
    
    unsigned char first = static_cast<unsigned char>(str[pos]);
    
    // ASCII
    if (first < 0x80) {
        pos++;
        return first;
    }
    
    // UTF-8 multi-byte
    char32_t code_point = 0;
    size_t bytes = 0;
    
    if ((first & 0xE0) == 0xC0) {
        bytes = 2;
        code_point = first & 0x1F;
    } else if ((first & 0xF0) == 0xE0) {
        bytes = 3;
        code_point = first & 0x0F;
    } else if ((first & 0xF8) == 0xF0) {
        bytes = 4;
        code_point = first & 0x07;
    } else {
        // Invalid UTF-8, treat as single byte
        pos++;
        return first;
    }
    
    for (size_t i = 1; i < bytes && pos + i < str.length(); ++i) {
        unsigned char b = static_cast<unsigned char>(str[pos + i]);
        if ((b & 0xC0) != 0x80) {
            // Invalid continuation byte
            pos++;
            return first;
        }
        code_point = (code_point << 6) | (b & 0x3F);
    }
    
    pos += bytes;
    return code_point;
}

// Lexer implementation
Lexer::Lexer(const std::string& source)
    : source(source), pos(0), line(1), col(1) {
}

std::vector<Token> Lexer::tokenize() {
    std::vector<Token> tokens;
    errors.clear();
    
    while (!is_at_end()) {
        skip_whitespace_and_comments();
        if (is_at_end()) break;
        
        size_t token_start_pos = pos;
        uint32_t token_start_line = line;
        uint32_t token_start_col = col;
        
        Token token = next_token();
        
        if (token.kind != TokenKind::ERROR_TOKEN) {
            tokens.push_back(token);
        } else {
            // Error recovery: skip to next safe point
            recover_from_error();
        }
    }
    
    tokens.push_back(Token(TokenKind::EOF_TOKEN, "", current_span()));
    return tokens;
}

Token Lexer::next_token() {
    if (is_at_end()) {
        return Token(TokenKind::EOF_TOKEN, "", current_span());
    }
    
    size_t start_pos = pos;
    uint32_t start_line = line;
    uint32_t start_col = col;
    
    char c = current();
    
    // Numbers
    if (std::isdigit(c)) {
        return scan_number();
    }
    
    // Strings
    if (c == '"' || c == '\'') {
        return scan_string();
    }
    
    // Identifiers and keywords (Unicode-first)
    // Не разчита на std::isalpha() - използва Unicode утилити
    // Конвертирай char до char32_t за Unicode функции
    char32_t c32 = static_cast<unsigned char>(c);
    if (c >= 0x80) {
        // UTF-8 multi-byte character - прочети пълния UTF-8 char
        size_t temp_pos = pos - 1;
        c32 = read_utf8_char(source, temp_pos);
    }
    if (zhar::unicode::is_unicode_identifier_start(c32) || c == '_') {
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
        return make_token(TokenKind::SYM_LPAREN, "(", start_pos, start_line, start_col);
    }
    if (c == ')') {
        advance();
        return make_token(TokenKind::SYM_RPAREN, ")", start_pos, start_line, start_col);
    }
    if (c == '{') {
        advance();
        return make_token(TokenKind::SYM_LBRACE, "{", start_pos, start_line, start_col);
    }
    if (c == '}') {
        advance();
        return make_token(TokenKind::SYM_RBRACE, "}", start_pos, start_line, start_col);
    }
    if (c == '[') {
        advance();
        return make_token(TokenKind::SYM_LBRACKET, "[", start_pos, start_line, start_col);
    }
    if (c == ']') {
        advance();
        return make_token(TokenKind::SYM_RBRACKET, "]", start_pos, start_line, start_col);
    }
    if (c == ',') {
        advance();
        return make_token(TokenKind::SYM_COMMA, ",", start_pos, start_line, start_col);
    }
    if (c == ';') {
        advance();
        return make_token(TokenKind::SYM_SEMICOLON, ";", start_pos, start_line, start_col);
    }
    if (c == ':') {
        advance();
        return make_token(TokenKind::SYM_COLON, ":", start_pos, start_line, start_col);
    }
    if (c == '.') {
        advance();
        return make_token(TokenKind::SYM_DOT, ".", start_pos, start_line, start_col);
    }
    
    // Unknown character
    errors.push_back(Error(
        ErrorCode::LEX_UNEXPECTED_CHAR,
        current_span(),
        std::string("Неочакван символ: '") + c + "' (0x" + 
        std::to_string(static_cast<unsigned char>(c)) + ")"
    ));
    return error_token(ErrorCode::LEX_UNEXPECTED_CHAR, 
                      std::string("Неочакван символ: ") + c);
}

void Lexer::skip_whitespace() {
    while (!is_at_end()) {
        char c = current();
        if (c == ' ' || c == '\r' || c == '\t') {
            advance();
        } else if (c == '\n') {
            advance(); // advance() ще увеличи line и reset col
        } else {
            break;
        }
    }
}

void Lexer::skip_whitespace_and_comments() {
    while (!is_at_end()) {
        skip_whitespace();
        if (is_at_end()) break;
        
        char c = current();
        if (c == '#') {
            skip_line_comment();
        } else if (c == '(' && peek(1) == '*') {
            skip_block_comment();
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

void Lexer::skip_line_comment() {
    // Single-line comment (# ...)
    while (!is_at_end() && current() != '\n') {
        advance();
    }
    // Пропускаме новия ред (ако има такъв)
    if (!is_at_end() && current() == '\n') {
        advance();
    }
}

void Lexer::skip_block_comment() {
    // Block comment (* ... *)
    size_t start_line = line;
    size_t start_col = col;
    size_t start_pos = pos;
    
    advance(); // consume '('
    advance(); // consume '*'
    
    int depth = 1;
    while (!is_at_end() && depth > 0) {
        if (current() == '(' && peek(1) == '*') {
            depth++;
            advance(); // consume '('
            advance(); // consume '*'
        } else if (current() == '*' && peek(1) == ')') {
            depth--;
            advance(); // consume '*'
            advance(); // consume ')'
        } else {
            advance(); // advance() ще обновява line и col правилно
        }
    }
    
    if (depth > 0) {
        // Unterminated block comment
        errors.push_back(Error(
            ErrorCode::LEX_UNTERMINATED_STRING, // Reuse error code
            span_from_to(start_pos, pos),
            "Незавършен блоков коментар"
        ));
    }
}

Token Lexer::scan_number() {
    size_t start = pos;
    uint32_t start_line = line;
    uint32_t start_col = col;
    
    // Integer part
    while (std::isdigit(current())) {
        advance();
    }
    
    // Float part
    bool is_float = false;
    if (current() == '.' && std::isdigit(peek(1))) {
        is_float = true;
        advance(); // consume '.'
        while (std::isdigit(current())) {
            advance();
        }
    }
    
    // Exponent (optional)
    if (current() == 'e' || current() == 'E') {
        is_float = true;
        advance(); // consume 'e' or 'E'
        if (current() == '+' || current() == '-') {
            advance();
        }
        if (!std::isdigit(current())) {
            errors.push_back(Error(
                ErrorCode::LEX_INVALID_NUMBER,
                current_span(),
                "Очаквах цифра след експонента"
            ));
            return error_token(ErrorCode::LEX_INVALID_NUMBER, "Невалидно число");
        }
        while (std::isdigit(current())) {
            advance();
        }
    }
    
    std::string value = source.substr(start, pos - start);
    return make_token(TokenKind::NUMBER, value, start, start_line, start_col);
}

Token Lexer::scan_string() {
    size_t start = pos;
    uint32_t start_line = line;
    uint32_t start_col = col;
    char quote = current();
    advance(); // consume opening quote
    
    std::string value;
    while (!is_at_end() && current() != quote) {
        if (current() == '\n' && quote != '\'') {
            errors.push_back(Error(
                ErrorCode::LEX_UNTERMINATED_STRING,
                span_from_to(start, pos),
                "Незавършен низ (нов ред в низ)"
            ));
            return error_token(ErrorCode::LEX_UNTERMINATED_STRING, "Незавършен низ");
        }
        
        if (current() == '\\') {
            advance(); // consume '\'
            if (is_at_end()) break;
            
            char esc = current();
            switch (esc) {
                case 'n': value += '\n'; break;
                case 't': value += '\t'; break;
                case 'r': value += '\r'; break;
                case '\\': value += '\\'; break;
                case '"': value += '"'; break;
                case '\'': value += '\''; break;
                case '0': value += '\0'; break;
                case 'u': {
                    // Unicode escape \uXXXX
                    advance(); // consume 'u'
                    if (pos + 4 > source.length()) {
                        errors.push_back(Error(
                            ErrorCode::LEX_UNTERMINATED_STRING,
                            span_from_to(start, pos),
                            "Незавършена Unicode escape последователност"
                        ));
                        return error_token(ErrorCode::LEX_UNTERMINATED_STRING, "Невалидна escape последователност");
                    }
                    // Parse hex digits (simplified)
                    value += esc; // For now, just include the escape
                    break;
                }
                default: 
                    value += esc; // Include unknown escape as-is
                    break;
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
            "Незавършен низ (край на файла)"
        ));
        return error_token(ErrorCode::LEX_UNTERMINATED_STRING, "Незавършен низ");
    }
    
    advance(); // consume closing quote
    return make_token(TokenKind::STRING, value, start, start_line, start_col);
}

Token Lexer::scan_identifier() {
    size_t start = pos;
    uint32_t start_line = line;
    uint32_t start_col = col;
    
    // Read identifier with Unicode support
    std::string value;
    
    // Read first character (must be letter or _)
    // Не разчита на локални функции - използва Unicode утилити
    size_t temp_pos = pos;
    char32_t first = read_utf8_char(source, temp_pos);
    if (zhar::unicode::is_unicode_identifier_start(first) || first == U'_') {
        // Convert back to UTF-8 for storage
        if (first < 0x80) {
            value += static_cast<char>(first);
            // Обновяваме pos чрез advance() за правилно следене на line/col
            while (pos < temp_pos) {
                advance();
            }
        } else {
            // Include original UTF-8 bytes
            while (pos < temp_pos && pos < source.length()) {
                value += source[pos];
                advance(); // Използваме advance() за правилно следене на line/col
            }
        }
    } else {
        // Fallback to ASCII
        value += current();
        advance();
    }
    
    // Read rest of identifier
    while (!is_at_end()) {
        temp_pos = pos;
        char32_t c = read_utf8_char(source, temp_pos);
        
        // Не разчита на локални функции - използва Unicode утилити
        if (zhar::unicode::is_unicode_identifier_continue(c) || c == U'_') {
            if (c < 0x80) {
                value += static_cast<char>(c);
                // Обновяваме pos чрез advance() за правилно следене на line/col
                while (pos < temp_pos) {
                    advance();
                }
            } else {
                // Include UTF-8 bytes
                while (pos < temp_pos && pos < source.length()) {
                    value += source[pos];
                    advance(); // Използваме advance() за правилно следене на line/col
                }
            }
        } else {
            break;
        }
    }
    
    // Normalize to NFC and check for keywords (including phrasal keywords)
    // Нормализирай до NFC преди проверка за ключова дума
    std::string normalized_value = zhar::unicode::normalize_to_nfc(value);
    TokenKind kind = normalize_keyword(normalized_value);
    
    return make_token(kind, value, start, start_line, start_col);
}

// Normalize keyword - matches Python KEYWORDS map including phrasal keywords
// Стойността вече е нормализирана до NFC преди извикването на тази функция
TokenKind Lexer::normalize_keyword(const std::string& value) {
    // Single-word keywords (нормализирани до NFC)
    if (value == "ако" || value == "когато" || value == "щом") return TokenKind::KW_АКО;
    if (value == "иначе" || value == "инак" || value == "другояче") return TokenKind::KW_ИНАЧЕ;
    if (value == "иначе_ако") return TokenKind::KW_ИНАЧЕ_АКО;
    // Забележка: Фразовите ключови думи с интервали се обработват на по-високо ниво
    if (value == "тогава") return TokenKind::KW_ТОГАВА;
    if (value == "докато" || value == "повтаряй") return TokenKind::KW_ДОКАТО;
    if (value == "за") return TokenKind::KW_ЗА;
    if (value == "в" || value == "във") return TokenKind::KW_В;
    if (value == "край") return TokenKind::KW_КРАЙ;
    
    // Логически оператори
    if (value == "и") return TokenKind::KW_И;
    if (value == "или") return TokenKind::KW_ИЛИ;
    if (value == "не") return TokenKind::KW_НЕ;
    
    // Функции
    if (value == "функция" || value == "процедура" || value == "подпрограма") return TokenKind::KW_ФУНКЦИЯ;
    if (value == "метод") return TokenKind::KW_МЕТОД;
    if (value == "връщай") return TokenKind::KW_ВРЪЩАЙ;
    if (value == "крайфункция") return TokenKind::KW_КРАЙФУНКЦИЯ;
    if (value == "крайако") return TokenKind::KW_КРАЙАКО;
    if (value == "крайдокато") return TokenKind::KW_КРАЙДОКАТО;
    
    // Декларации
    if (value == "нека") return TokenKind::KW_НЕКА;
    if (value == "стойност") return TokenKind::KW_СТОЙНОСТ;
    if (value == "константа") return TokenKind::KW_КОНСТАНТА;
    if (value == "статична") return TokenKind::KW_СТАТИЧНА;
    
    // Видимост
    if (value == "публичен") return TokenKind::KW_ПУБЛИЧЕН;
    if (value == "частен") return TokenKind::KW_ЧАСТЕН;
    if (value == "защитен") return TokenKind::KW_ЗАЩИТЕН;
    if (value == "видимост") return TokenKind::KW_ВИДИМОСТ;
    
    // Булеви и null
    if (value == "истина" || value == "true") return TokenKind::BOOLEAN;
    if (value == "лъжа" || value == "false") return TokenKind::BOOLEAN;
    if (value == "неопределено") return TokenKind::KW_НЕОПРЕДЕЛЕНО;
    if (value == "нищо" || value == "null" || value == "None") return TokenKind::KW_НИЩО;
    if (value == "празно") return TokenKind::KW_ПРАЗНО;
    
    // Контролни структури
    if (value == "прекъсни") return TokenKind::KW_ПРЕКЪСНИ;
    if (value == "продължи") return TokenKind::KW_ПРОДЪЛЖИ;
    if (value == "излез") return TokenKind::KW_ИЗЛЕЗ;
    if (value == "спри") return TokenKind::KW_СПРИ;
    if (value == "опитай") return TokenKind::KW_ОПИТАЙ;
    if (value == "хвани") return TokenKind::KW_ХВАНИ;
    if (value == "накрая") return TokenKind::KW_НАКРАЯ;
    if (value == "хвърли") return TokenKind::KW_ХВЪРЛИ;
    
    // Модули
    if (value == "модул") return TokenKind::KW_МОДУЛ;
    if (value == "импортирай") return TokenKind::KW_ИМПОРТИРАЙ;
    if (value == "като") return TokenKind::KW_КАТО;
    if (value == "всички") return TokenKind::KW_ВСИЧКИ;
    if (value == "експортирай") return TokenKind::KW_ЕКСПОРТИРАЙ;
    if (value == "краймодул") return TokenKind::KW_КРАЙМОДУЛ;
    
    // Типове данни
    if (value == "цяло") return TokenKind::KW_ЦЯЛО;
    if (value == "реално") return TokenKind::KW_РЕАЛНО;
    if (value == "низ") return TokenKind::KW_НИЗ;
    if (value == "булев") return TokenKind::KW_БУЛЕВ;
    if (value == "списък") return TokenKind::KW_СПИСЪК;
    if (value == "речник") return TokenKind::KW_РЕЧНИК;
    if (value == "множество") return TokenKind::KW_МНОЖЕСТВО;
    if (value == "кортеж") return TokenKind::KW_КОРТЕЖ;
    if (value == "обект") return TokenKind::KW_ОБЕКТ;
    
    // Цикли
    if (value == "цикъл") return TokenKind::KW_ЦИКЪЛ;
    if (value == "от") return TokenKind::KW_ОТ;
    if (value == "до") return TokenKind::KW_ДО;
    if (value == "със_стъпка") return TokenKind::KW_СЪС_СТЪПКА;
    if (value == "всеки") return TokenKind::KW_ВСЕКИ;
    
    // Класове
    if (value == "клас" || value == "класа") return TokenKind::KW_КЛАС;
    if (value == "наследи") return TokenKind::KW_НАСЛЕДИ;
    
    // I/O
    if (value == "печат" || value == "Печат" || value == "изпиши") return TokenKind::KW_ПЕЧАТ;
    if (value == "покажи") return TokenKind::KW_ПОКАЖИ;
    if (value == "прочети") return TokenKind::KW_ПРОЧЕТИ;
    if (value == "запиши") return TokenKind::KW_ЗАПИШИ;
    
    // Специални
    if (value == "кажи") return TokenKind::KW_КАЖИ;
    if (value == "провери") return TokenKind::KW_ПРОВЕРИ;
    if (value == "валидирай") return TokenKind::KW_ВАЛИДИРАЙ;
    
    return TokenKind::IDENTIFIER;
}

Token Lexer::scan_operator() {
    size_t start = pos;
    uint32_t start_line = line;
    uint32_t start_col = col;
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
    
    return make_token(kind, value, start, start_line, start_col);
}

void Lexer::recover_from_error() {
    // Skip to next safe point: ;, }, or newline
    while (!is_at_end()) {
        char c = current();
        if (c == ';' || c == '}') {
            advance(); // Consume the safe character
            break;
        } else if (c == '\n') {
            advance(); // Consume newline - advance() will update line/col
            break;
        }
        advance();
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

Token Lexer::make_token(TokenKind kind, const std::string& value, 
                        size_t start_pos, uint32_t start_line, uint32_t start_col) {
    // Използваме подадените start_line и start_col вместо да ги преизчисляваме
    // Това гарантира правилни позиции дори когато има нови редове в token-а
    Span span;
    span.start_line = start_line;
    span.start_col = start_col;
    span.end_line = line;
    span.end_col = col;
    span.start_pos = start_pos;
    span.end_pos = pos;
    return Token(kind, value, span);
}

Token Lexer::error_token(ErrorCode code, const std::string& message) {
    return Token(TokenKind::ERROR_TOKEN, message, current_span());
}

Span Lexer::current_span() const {
    return Span(line, col, pos);
}

Span Lexer::span_from_to(size_t start_pos, size_t end_pos) const {
    // Calculate line/col from positions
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
