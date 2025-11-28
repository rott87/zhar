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

// Token kinds - Унифицирани според TOKENS_REFERENCE.md
enum class TokenKind : uint16_t {
    // Literals (0x00-0x0F)
    NUMBER = 0x00,
    STRING = 0x01,
    IDENTIFIER = 0x02,
    BOOLEAN = 0x03,
    
    // Keywords - Контролни структури (0x10-0x1F)
    KW_АКО = 0x10,      // ако (алтернативи: когато, щом)
    KW_ИНАЧЕ = 0x11,    // иначе (алтернативи: инак, другояче)
    KW_ИНАЧЕ_АКО = 0x12, // иначе_ако
    KW_ТОГАВА = 0x13,   // тогава
    KW_ДОКАТО = 0x14,   // докато (алтернатив: повтаряй)
    KW_ЗА = 0x15,       // за
    KW_В = 0x16,        // в (алтернатив: във)
    KW_КРАЙ = 0x17,     // край
    
    // Keywords - Логически оператори (0x20-0x2F)
    KW_И = 0x20,        // и
    KW_ИЛИ = 0x21,      // или
    KW_НЕ = 0x22,       // не
    
    // Keywords - Функции и процедури (0x30-0x3F)
    KW_ФУНКЦИЯ = 0x30,  // функция (алтернативи: процедура, подпрограма)
    KW_МЕТОД = 0x31,    // метод
    KW_ВРЪЩАЙ = 0x32,   // връщай
    KW_КРАЙФУНКЦИЯ = 0x33, // крайфункция
    KW_КРАЙАКО = 0x34,  // крайако
    KW_КРАЙДОКАТО = 0x35, // крайдокато
    
    // Keywords - Променливи и декларации (0x40-0x4F)
    KW_НЕКА = 0x40,     // нека
    KW_СТОЙНОСТ = 0x41, // стойност
    KW_КОНСТАНТА = 0x42, // константа
    KW_СТАТИЧНА = 0x43, // статична
    
    // Keywords - Видимост (0x50-0x5F)
    KW_ПУБЛИЧЕН = 0x50, // публичен
    KW_ЧАСТЕН = 0x51,   // частен
    KW_ЗАЩИТЕН = 0x52,  // защитен
    KW_ВИДИМОСТ = 0x53, // видимост
    
    // Keywords - Булеви и null (0x60-0x6F)
    KW_ИСТИНА = 0x60,   // истина (също BOOLEAN)
    KW_ЛЪЖА = 0x61,     // лъжа (също BOOLEAN)
    KW_НЕОПРЕДЕЛЕНО = 0x62, // неопределено
    KW_НИЩО = 0x63,     // нищо
    KW_ПРАЗНО = 0x64,   // празно
    
    // Keywords - Контролни структури (0x70-0x7F)
    KW_ПРЕКЪСНИ = 0x70, // прекъсни
    KW_ПРОДЪЛЖИ = 0x71, // продължи
    KW_ИЗЛЕЗ = 0x72,    // излез
    KW_СПРИ = 0x73,     // спри
    KW_ОПИТАЙ = 0x74,   // опитай
    KW_ХВАНИ = 0x75,    // хвани
    KW_НАКРАЯ = 0x76,   // накрая
    KW_ХВЪРЛИ = 0x77,   // хвърли
    
    // Keywords - Модули (0x80-0x8F)
    KW_МОДУЛ = 0x80,    // модул
    KW_ИМПОРТИРАЙ = 0x81, // импортирай
    KW_КАТО = 0x82,     // като
    KW_ВСИЧКИ = 0x83,   // всички
    KW_ЕКСПОРТИРАЙ = 0x84, // експортирай
    KW_КРАЙМОДУЛ = 0x85, // краймодул
    
    // Keywords - Типове данни (0x90-0x9F)
    KW_ЦЯЛО = 0x90,     // цяло
    KW_РЕАЛНО = 0x91,   // реално
    KW_НИЗ = 0x92,      // низ
    KW_БУЛЕВ = 0x93,    // булев
    KW_СПИСЪК = 0x94,   // списък
    KW_РЕЧНИК = 0x95,   // речник
    KW_МНОЖЕСТВО = 0x96, // множество
    KW_КОРТЕЖ = 0x97,   // кортеж
    KW_ОБЕКТ = 0x98,    // обект
    
    // Keywords - Цикли (0xA0-0xAF)
    KW_ЦИКЪЛ = 0xA0,   // цикъл
    KW_ОТ = 0xA1,      // от
    KW_ДО = 0xA2,      // до
    KW_СЪС_СТЪПКА = 0xA3, // със_стъпка
    KW_ВСЕКИ = 0xA4,   // всеки
    
    // Keywords - Класове (0xB0-0xBF)
    KW_КЛАС = 0xB0,    // клас (алтернатив: класа)
    KW_НАСЛЕДИ = 0xB1, // наследи
    KW_НОВ = 0xB2,     // нов
    KW_СЕБЕ_СИ = 0xB3, // себе_си, моя
    
    // Keywords - I/O (0xC0-0xCF)
    KW_ПЕЧАТ = 0xC0,   // печат (алтернативи: Печат, изпиши)
    KW_ПОКАЖИ = 0xC1,  // покажи
    KW_ПРОЧЕТИ = 0xC2, // прочети
    KW_ЗАПИШИ = 0xC3,  // запиши
    
    // Keywords - Специални (0xD0-0xDF)
    KW_КАЖИ = 0xD0,    // кажи
    KW_ПРОВЕРИ = 0xD1, // провери
    KW_ВАЛИДИРАЙ = 0xD2, // валидирай
    
    // Operators - Аритметични (0xE0-0xE7)
    OP_PLUS = 0xE0,     // +
    OP_MINUS = 0xE1,    // -
    OP_MULTIPLY = 0xE2, // *
    OP_DIVIDE = 0xE3,   // /
    OP_MODULO = 0xE4,   // %
    
    // Operators - Присвояване (0xE8-0xED)
    OP_ASSIGN = 0xE8,   // =
    OP_ADD_ASSIGN = 0xE9,  // +=
    OP_SUB_ASSIGN = 0xEA,  // -=
    OP_MULTIPLY_ASSIGN = 0xEB, // *=
    OP_DIVIDE_ASSIGN = 0xEC,   // /=
    OP_MOD_ASSIGN = 0xED,     // %=
    
    // Operators - Сравнение (0xEE-0xF3)
    OP_EQ = 0xEE,       // ==
    OP_NE = 0xEF,       // !=
    OP_LT = 0xF0,       // <
    OP_LE = 0xF1,       // <=
    OP_GT = 0xF2,       // >
    OP_GE = 0xF3,       // >=
    
    // Operators - Логически (0xF4-0xF6)
    OP_AND = 0xF4,      // &&
    OP_OR = 0xF5,       // ||
    OP_NOT = 0xF6,      // !
    
    // Symbols (0xF7-0xFE)
    SYM_LPAREN = 0xF7,  // (
    SYM_RPAREN = 0xF8,  // )
    SYM_LBRACE = 0xF9,  // {
    SYM_RBRACE = 0xFA,  // }
    SYM_LBRACKET = 0xFB, // [
    SYM_RBRACKET = 0xFC, // ]
    SYM_COMMA = 0xFD,   // ,
    SYM_SEMICOLON = 0xFE, // ;
    SYM_COLON = 0xFF,   // :
    SYM_DOT = 0x100,    // .
    SYM_ARROW = 0x101,  // ->
    
    // Special (0x1FF+)
    EOF_TOKEN = 0x1FF,
    ERROR_TOKEN = 0x1FE
};

// Token - Унифицирана структура за диагностика
struct Token {
    TokenKind kind;
    std::string value;
    Span span;
    
    Token() : kind(TokenKind::ERROR_TOKEN), value(""), span() {}
    Token(TokenKind k, const std::string& v, const Span& s) : kind(k), value(v), span(s) {}
    
    // Query methods
    bool is_keyword() const;
    bool is_operator() const;
    bool is_literal() const;
    bool is_symbol() const;
    bool is_special() const;
    
    // String representation
    std::string to_string() const;
    static const char* kind_to_string(TokenKind kind);
    static std::string kind_to_display_string(TokenKind kind);
    
    // Comparison
    bool operator==(const Token& other) const {
        return kind == other.kind && value == other.value;
    }
    bool operator!=(const Token& other) const {
        return !(*this == other);
    }
};

// Lexer
class __attribute__((visibility("default"))) Lexer {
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
    
    bool is_at_end() const;
    char current() const;
    char peek(size_t offset = 1) const;
    void advance();
    void skip_whitespace();
    void skip_whitespace_and_comments();
    void skip_comment();
    void skip_line_comment();
    void skip_block_comment();
    
    Token scan_number();
    Token scan_string();
    Token scan_identifier();
    Token scan_operator();
    
    TokenKind normalize_keyword(const std::string& value);
    void recover_from_error();
    
    Token make_token(TokenKind kind, const std::string& value, 
                    size_t start_pos, uint32_t start_line, uint32_t start_col);
    Token error_token(ErrorCode code, const std::string& message);
    
    Span current_span() const;
    Span span_from_to(size_t start_pos, size_t end_pos) const;
};

} // namespace frontend
} // namespace zhar

#endif // ZHAR_TOKEN_H


