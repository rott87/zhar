/**
 * ЖАР C++ Core v2 - Структурирани грешки
 * 
 * Диагностика с код, диапазон, съобщение и нотки
 */

#ifndef ZHAR_ERROR_H
#define ZHAR_ERROR_H

#include <cstdint>
#include <string>
#include <vector>
#include <memory>

namespace zhar {

// Source location (span) - Унифицирана за диагностика
struct Span {
    uint32_t start_line;
    uint32_t start_col;
    uint32_t end_line;
    uint32_t end_col;
    uint32_t start_pos;  // Byte offset
    uint32_t end_pos;    // Byte offset
    
    Span() : start_line(0), start_col(0), end_line(0), end_col(0), start_pos(0), end_pos(0) {}
    
    Span(uint32_t line, uint32_t col, uint32_t pos)
        : start_line(line), start_col(col), end_line(line), end_col(col), start_pos(pos), end_pos(pos) {}
    
    Span(uint32_t sl, uint32_t sc, uint32_t el, uint32_t ec, uint32_t sp, uint32_t ep)
        : start_line(sl), start_col(sc), end_line(el), end_col(ec), start_pos(sp), end_pos(ep) {}
    
    // Helper methods
    bool is_valid() const {
        return start_line > 0 && start_col > 0;
    }
    
    bool contains(const Span& other) const {
        return start_line <= other.start_line && end_line >= other.end_line &&
               start_col <= other.start_col && end_col >= other.end_col;
    }
    
    uint32_t length() const {
        return end_pos > start_pos ? end_pos - start_pos : 0;
    }
    
    std::string to_string() const {
        if (start_line == end_line) {
            return std::to_string(start_line) + ":" + std::to_string(start_col) + 
                   (start_col != end_col ? "-" + std::to_string(end_col) : "");
        }
        return std::to_string(start_line) + ":" + std::to_string(start_col) + 
               "-" + std::to_string(end_line) + ":" + std::to_string(end_col);
    }
};

// Error codes
enum class ErrorCode : uint32_t {
    // Lexer errors (0x0000-0x0FFF)
    LEX_UNEXPECTED_CHAR = 0x0001,
    LEX_UNTERMINATED_STRING = 0x0002,
    LEX_INVALID_NUMBER = 0x0003,
    
    // Parser errors (0x1000-0x1FFF)
    PARSE_UNEXPECTED_TOKEN = 0x1001,
    PARSE_UNEXPECTED_EOF = 0x1002,
    PARSE_MISSING_SEMICOLON = 0x1003,
    PARSE_MISSING_BRACE = 0x1004,
    PARSE_INVALID_EXPRESSION = 0x1005,
    
    // Type errors (0x2000-0x2FFF)
    TYPE_MISMATCH = 0x2001,
    TYPE_UNKNOWN = 0x2002,
    TYPE_NOT_CALLABLE = 0x2003,
    TYPE_UNDEFINED_VAR = 0x2004,
    
    // Resolver errors (0x3000-0x3FFF)
    RESOLVE_UNDEFINED_NAME = 0x3001,
    RESOLVE_DUPLICATE_DECL = 0x3002,
    RESOLVE_SCOPE_ERROR = 0x3003,
    
    // Runtime errors (0x4000-0x4FFF)
    RUNTIME_DIVISION_BY_ZERO = 0x4001,
    RUNTIME_INDEX_OUT_OF_BOUNDS = 0x4002,
    RUNTIME_NULL_REFERENCE = 0x4003,
    
    // IR errors (0x5000-0x5FFF)
    IR_SERIALIZATION_ERROR = 0x5001,
    IR_DESERIALIZATION_ERROR = 0x5002,
    
    // General
    UNKNOWN_ERROR = 0xFFFF
};

// Note (допълнителна информация за грешка)
struct Note {
    Span span;
    std::string message;
    
    Note(const Span& s, const std::string& msg) : span(s), message(msg) {}
};

// Structured error - Унифицирано за диагностични съобщения
class Error {
public:
    ErrorCode code;
    Span range;
    std::string message;
    std::vector<Note> notes;
    
    Error(ErrorCode c, const Span& r, const std::string& msg)
        : code(c), range(r), message(msg) {}
    
    Error& add_note(const Span& span, const std::string& msg) {
        notes.emplace_back(span, msg);
        return *this;
    }
    
    // String representations
    std::string to_string() const;
    std::string format_with_source(const std::string& source, const std::string& filename = "") const;
    std::string format_compact() const;
    
    // Error code helpers
    static const char* code_to_string(ErrorCode code);
    static const char* code_to_category(ErrorCode code);
    
    // Validation
    bool is_valid() const {
        return range.is_valid() && !message.empty();
    }
};

// Error result type (може да се използва с std::expected)
using ErrorResult = std::pair<Error, bool>;  // (error, is_error)

} // namespace zhar

#endif // ZHAR_ERROR_H


