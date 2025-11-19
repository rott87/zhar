/**
 * ЖАР C++ Core - Frontend C ABI Implementation
 * 
 * Минимален C ABI слой за lexer и parser
 */

#include "c_abi_frontend.h"
#include "../frontend/lexer/token.h"
#include "../frontend/parser/parser.h"
#include "../diagnostics/error.h"
#include <memory>
#include <vector>
#include <string>
#include <cstring>

// Opaque handle implementations
struct ZharLexer {
    zhar::frontend::Lexer lexer;
    std::vector<zhar::frontend::Token> tokens;
    std::vector<std::string> token_values;  // Own token values
    
    ZharLexer(const std::string& source) : lexer(source) {}
};

struct ZharParser {
    zhar::frontend::Parser parser;
    std::unique_ptr<zhar::frontend::ast::Program> program;
    
    ZharParser(const std::vector<zhar::frontend::Token>& tokens) : parser(tokens) {}
};

struct ZharTokenArray {
    std::vector<ZharToken> tokens;
    std::vector<std::string> values;  // Own token values
};

struct ZharAST {
    std::unique_ptr<zhar::frontend::ast::Program> program;
    
    explicit ZharAST(std::unique_ptr<zhar::frontend::ast::Program> p) : program(std::move(p)) {}
};

extern "C" {

// Helper: Convert C++ Error to C ZharError
static ZharError convert_error(const zhar::Error& err) {
    ZharError c_error = {};
    c_error.code = static_cast<uint32_t>(err.code);
    c_error.start_line = err.range.start_line;
    c_error.start_col = err.range.start_col;
    c_error.end_line = err.range.end_line;
    c_error.end_col = err.range.end_col;
    c_error.note_count = err.notes.size();
    // Планирано за v2.3.0: конверсия на note съобщения за по-подробна error информация
    c_error.note_messages = nullptr;
    return c_error;
}

// Helper: Convert C++ Token to C ZharToken
static ZharToken convert_token(const zhar::frontend::Token& token, std::string& owned_value) {
    owned_value = token.value;  // Own the value
    ZharToken c_token = {};
    c_token.kind = static_cast<uint16_t>(token.kind);
    c_token.value = owned_value.c_str();
    c_token.start_line = token.span.start_line;
    c_token.start_col = token.span.start_col;
    c_token.end_line = token.span.end_line;
    c_token.end_col = token.span.end_col;
    c_token.start_pos = token.span.start_pos;
    c_token.end_pos = token.span.end_pos;
    return c_token;
}

// Lexer API
ZharLexerHandle zhar_lexer_create(const char* source) {
    if (!source) return nullptr;
    try {
        return new ZharLexer(std::string(source));
    } catch (...) {
        return nullptr;
    }
}

void zhar_lexer_destroy(ZharLexerHandle lexer) {
    if (lexer) {
        delete lexer;
    }
}

ZharFrontendResult zhar_lex(const char* source) {
    ZharFrontendResult result = {};
    
    if (!source) {
        result.success = 0;
        result.error.code = 0x0001;  // LEX_UNEXPECTED_CHAR
        result.error.message = "Source is null";
        return result;
    }
    
    try {
        zhar::frontend::Lexer lexer(std::string(source));
        auto tokens = lexer.tokenize();
        
        if (lexer.has_errors()) {
            result.success = 0;
            auto errors = lexer.get_errors();
            if (!errors.empty()) {
                result.error = convert_error(errors[0]);
                // Own the error message
                static std::string error_msg_storage;
                error_msg_storage = errors[0].message;
                result.error.message = error_msg_storage.c_str();
            }
            return result;
        }
        
        // Convert tokens to C format
        auto* token_array = new ZharTokenArray();
        token_array->tokens.reserve(tokens.size());
        
        for (const auto& token : tokens) {
            std::string owned_value;
            token_array->tokens.push_back(convert_token(token, owned_value));
            token_array->values.push_back(std::move(owned_value));
        }
        
        // Update pointers after vector resize
        for (size_t i = 0; i < token_array->tokens.size(); ++i) {
            token_array->tokens[i].value = token_array->values[i].c_str();
        }
        
        token_array->tokens[0].value = token_array->values[0].c_str();  // Ensure first token pointer is valid
        
        result.success = 1;
        result.tokens = reinterpret_cast<ZharTokenArrayHandle>(token_array);
        
        return result;
    } catch (...) {
        result.success = 0;
        result.error.code = 0xFFFF;  // UNKNOWN_ERROR
        result.error.message = "Exception during lexing";
        return result;
    }
}

ZharTokenArrayHandle zhar_result_get_tokens(ZharFrontendResult result) {
    if (result.success == 1) {
        return result.tokens;
    }
    return nullptr;
}

void zhar_token_array_destroy(ZharTokenArrayHandle tokens) {
    if (tokens) {
        delete static_cast<ZharTokenArray*>(tokens);
    }
}

// Parser API
ZharParserHandle zhar_parser_create(ZharTokenArrayHandle tokens) {
    if (!tokens) return nullptr;
    
    try {
        auto* token_array = static_cast<ZharTokenArray*>(tokens);
        
        // Convert C tokens back to C++ tokens
        std::vector<zhar::frontend::Token> cpp_tokens;
        cpp_tokens.reserve(token_array->count);
        
        for (size_t i = 0; i < token_array->count; ++i) {
            const ZharToken& c_token = token_array->tokens[i];
            zhar::Span span(
                c_token.start_line, c_token.start_col,
                c_token.end_line, c_token.end_col,
                c_token.start_pos, c_token.end_pos
            );
            zhar::frontend::Token token(
                static_cast<zhar::frontend::TokenKind>(c_token.kind),
                c_token.value ? std::string(c_token.value) : "",
                span
            );
            cpp_tokens.push_back(token);
        }
        
        return new ZharParser(cpp_tokens);
    } catch (...) {
        return nullptr;
    }
}

void zhar_parser_destroy(ZharParserHandle parser) {
    if (parser) {
        delete parser;
    }
}

ZharFrontendResult zhar_parse(const char* source) {
    ZharFrontendResult result = {};
    
    if (!source) {
        result.success = 0;
        result.error.code = 0x1001;  // PARSE_UNEXPECTED_TOKEN
        result.error.message = "Source is null";
        return result;
    }
    
    try {
        // First lex
        zhar::frontend::Lexer lexer(std::string(source));
        auto tokens = lexer.tokenize();
        
        if (lexer.has_errors()) {
            result.success = 0;
            auto errors = lexer.get_errors();
            if (!errors.empty()) {
                result.error = convert_error(errors[0]);
                static std::string error_msg_storage;
                error_msg_storage = errors[0].message;
                result.error.message = error_msg_storage.c_str();
            }
            return result;
        }
        
        // Then parse
        zhar::frontend::Parser parser(tokens);
        auto program = parser.parse();
        
        if (parser.has_errors()) {
            result.success = 0;
            auto errors = parser.get_errors();
            if (!errors.empty()) {
                result.error = convert_error(errors[0]);
                static std::string error_msg_storage;
                error_msg_storage = errors[0].message;
                result.error.message = error_msg_storage.c_str();
            }
            return result;
        }
        
        if (!program) {
            result.success = 0;
            result.error.code = 0x1005;  // PARSE_INVALID_EXPRESSION
            result.error.message = "Parse returned null";
            return result;
        }
        
        // Create AST handle
        auto* ast = new ZharAST(std::move(program));
        
        result.success = 1;
        result.ast = reinterpret_cast<ZharASTHandle>(ast);
        
        return result;
    } catch (...) {
        result.success = 0;
        result.error.code = 0xFFFF;  // UNKNOWN_ERROR
        result.error.message = "Exception during parsing";
        return result;
    }
}

ZharASTHandle zhar_result_get_ast(ZharFrontendResult result) {
    if (result.success == 1) {
        return result.ast;
    }
    return nullptr;
}

void zhar_ast_destroy(ZharASTHandle ast) {
    if (ast) {
        delete static_cast<ZharAST*>(ast);
    }
}

// Error reporting
int zhar_lexer_has_errors(ZharLexerHandle lexer) {
    if (!lexer) return 0;
    return lexer->lexer.has_errors() ? 1 : 0;
}

size_t zhar_lexer_get_error_count(ZharLexerHandle lexer) {
    if (!lexer) return 0;
    return lexer->lexer.get_errors().size();
}

ZharError zhar_lexer_get_error(ZharLexerHandle lexer, size_t index) {
    ZharError error = {};
    if (!lexer) return error;
    
    auto errors = lexer->lexer.get_errors();
    if (index < errors.size()) {
        error = convert_error(errors[index]);
        // Store message in lexer for lifetime
        static thread_local std::string error_msg_storage;
        error_msg_storage = errors[index].message;
        error.message = error_msg_storage.c_str();
    }
    return error;
}

int zhar_parser_has_errors(ZharParserHandle parser) {
    if (!parser) return 0;
    return parser->parser.has_errors() ? 1 : 0;
}

size_t zhar_parser_get_error_count(ZharParserHandle parser) {
    if (!parser) return 0;
    return parser->parser.get_errors().size();
}

ZharError zhar_parser_get_error(ZharParserHandle parser, size_t index) {
    ZharError error = {};
    if (!parser) return error;
    
    auto errors = parser->parser.get_errors();
    if (index < errors.size()) {
        error = convert_error(errors[index]);
        static thread_local std::string error_msg_storage;
        error_msg_storage = errors[index].message;
        error.message = error_msg_storage.c_str();
    }
    return error;
}

} // extern "C"

