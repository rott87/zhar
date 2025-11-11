/**
 * ЖАР C++ Core v2 - Error Implementation
 */

#include "error.h"
#include <cstdint>
#include <cstdio>
#include <cstring>

namespace zhar {

std::string Error::to_string() const {
    char buffer[1024];
    const char* category = code_to_category(code);
    const char* code_str = code_to_string(code);
    
    if (range.is_valid()) {
        std::snprintf(buffer, sizeof(buffer), "[%s] %s: %s at %s", 
                     category, code_str, message.c_str(), range.to_string().c_str());
    } else {
        std::snprintf(buffer, sizeof(buffer), "[%s] %s: %s", 
                     category, code_str, message.c_str());
    }
    return std::string(buffer);
}

std::string Error::format_compact() const {
    if (range.is_valid()) {
        return message + " (" + range.to_string() + ")";
    }
    return message;
}

std::string Error::format_with_source(const std::string& source, const std::string& filename) const {
    std::string result;
    
    // Header with filename if provided
    if (!filename.empty()) {
        result += filename;
        if (range.is_valid()) {
            result += ":" + range.to_string();
        }
        result += "\n";
    }
    
    // Error message
    result += to_string() + "\n";
    
    if (range.is_valid() && range.start_line > 0 && range.start_line <= range.end_line) {
        // Extract source lines
        size_t line_start = 0;
        uint32_t current_line = 1;
        
        // Find start line
        while (current_line < range.start_line && line_start < source.length()) {
            size_t next = source.find('\n', line_start);
            if (next == std::string::npos) break;
            line_start = next + 1;
            current_line++;
        }
        
        if (line_start < source.length()) {
            // Extract the line(s)
            size_t line_end = source.find('\n', line_start);
            if (line_end == std::string::npos) line_end = source.length();
            
            std::string line_content = source.substr(line_start, line_end - line_start);
            result += "  " + line_content + "\n";
            
            // Add pointer with proper indentation
            result += "  ";
            // Calculate proper column position (account for tabs)
            uint32_t display_col = 1;
            for (size_t i = 0; i < line_content.length() && i < static_cast<size_t>(range.start_col - 1); ++i) {
                if (line_content[i] == '\t') {
                    display_col = ((display_col - 1) / 8 + 1) * 8 + 1;
                } else {
                    display_col++;
                }
                result += " ";
            }
            
            // Draw pointer
            result += "^";
            if (range.end_col > range.start_col) {
                uint32_t end_display_col = display_col;
                for (size_t i = range.start_col - 1; i < line_content.length() && i < static_cast<size_t>(range.end_col - 1); ++i) {
                    if (line_content[i] == '\t') {
                        end_display_col = ((end_display_col - 1) / 8 + 1) * 8 + 1;
                    } else {
                        end_display_col++;
                    }
                }
                for (uint32_t i = display_col; i < end_display_col; ++i) {
                    result += "~";
                }
            }
            result += "\n";
        }
    }
    
    // Add notes
    for (const auto& note : notes) {
        result += "  Note: " + note.message;
        if (note.span.is_valid()) {
            result += " (" + note.span.to_string() + ")";
        }
        result += "\n";
    }
    
    return result;
}

const char* Error::code_to_string(ErrorCode code) {
    switch (code) {
        // Lexer errors
        case ErrorCode::LEX_UNEXPECTED_CHAR: return "LEX_UNEXPECTED_CHAR";
        case ErrorCode::LEX_UNTERMINATED_STRING: return "LEX_UNTERMINATED_STRING";
        case ErrorCode::LEX_INVALID_NUMBER: return "LEX_INVALID_NUMBER";
        
        // Parser errors
        case ErrorCode::PARSE_UNEXPECTED_TOKEN: return "PARSE_UNEXPECTED_TOKEN";
        case ErrorCode::PARSE_UNEXPECTED_EOF: return "PARSE_UNEXPECTED_EOF";
        case ErrorCode::PARSE_MISSING_SEMICOLON: return "PARSE_MISSING_SEMICOLON";
        case ErrorCode::PARSE_MISSING_BRACE: return "PARSE_MISSING_BRACE";
        case ErrorCode::PARSE_INVALID_EXPRESSION: return "PARSE_INVALID_EXPRESSION";
        
        // Type errors
        case ErrorCode::TYPE_MISMATCH: return "TYPE_MISMATCH";
        case ErrorCode::TYPE_UNKNOWN: return "TYPE_UNKNOWN";
        case ErrorCode::TYPE_NOT_CALLABLE: return "TYPE_NOT_CALLABLE";
        case ErrorCode::TYPE_UNDEFINED_VAR: return "TYPE_UNDEFINED_VAR";
        
        // Resolver errors
        case ErrorCode::RESOLVE_UNDEFINED_NAME: return "RESOLVE_UNDEFINED_NAME";
        case ErrorCode::RESOLVE_DUPLICATE_DECL: return "RESOLVE_DUPLICATE_DECL";
        case ErrorCode::RESOLVE_SCOPE_ERROR: return "RESOLVE_SCOPE_ERROR";
        
        // Runtime errors
        case ErrorCode::RUNTIME_DIVISION_BY_ZERO: return "RUNTIME_DIVISION_BY_ZERO";
        case ErrorCode::RUNTIME_INDEX_OUT_OF_BOUNDS: return "RUNTIME_INDEX_OUT_OF_BOUNDS";
        case ErrorCode::RUNTIME_NULL_REFERENCE: return "RUNTIME_NULL_REFERENCE";
        
        // IR errors
        case ErrorCode::IR_SERIALIZATION_ERROR: return "IR_SERIALIZATION_ERROR";
        case ErrorCode::IR_DESERIALIZATION_ERROR: return "IR_DESERIALIZATION_ERROR";
        
        default: return "UNKNOWN_ERROR";
    }
}

const char* Error::code_to_category(ErrorCode code) {
    uint32_t code_val = static_cast<uint32_t>(code);
    
    if (code_val >= 0x0000 && code_val <= 0x0FFF) {
        return "Lexer";
    } else if (code_val >= 0x1000 && code_val <= 0x1FFF) {
        return "Parser";
    } else if (code_val >= 0x2000 && code_val <= 0x2FFF) {
        return "Type";
    } else if (code_val >= 0x3000 && code_val <= 0x3FFF) {
        return "Resolver";
    } else if (code_val >= 0x4000 && code_val <= 0x4FFF) {
        return "Runtime";
    } else if (code_val >= 0x5000 && code_val <= 0x5FFF) {
        return "IR";
    } else {
        return "General";
    }
}

} // namespace zhar

