/**
 * ЖАР C++ Core - Frontend C ABI Interface
 * 
 * Минимален C ABI слой за lexer и parser за бъдеща Rust/Go интеграция
 * 
 * Функции:
 * - zhar_lex(source) -> tokens
 * - zhar_parse(source) -> AST/IR
 */

#ifndef ZHAR_C_ABI_FRONTEND_H
#define ZHAR_C_ABI_FRONTEND_H

#ifdef __cplusplus
extern "C" {
#endif

#include <stdint.h>
#include <stddef.h>

// Opaque handles
typedef struct ZharLexer* ZharLexerHandle;
typedef struct ZharParser* ZharParserHandle;
typedef struct ZharTokenArray* ZharTokenArrayHandle;
typedef struct ZharAST* ZharASTHandle;

// Token structure (C-compatible)
typedef struct {
    uint16_t kind;          // TokenKind as uint16_t
    const char* value;       // Token value (owned by handle)
    uint32_t start_line;
    uint32_t start_col;
    uint32_t end_line;
    uint32_t end_col;
    uint32_t start_pos;     // Byte offset
    uint32_t end_pos;       // Byte offset
} ZharToken;

// Token array structure
typedef struct {
    size_t count;
    ZharToken* tokens;      // Array of tokens (owned by handle)
} ZharTokenArray;

// Error structure (reuse from c_abi_v3.h)
typedef struct {
    uint32_t code;
    uint32_t start_line;
    uint32_t start_col;
    uint32_t end_line;
    uint32_t end_col;
    const char* message;
    size_t note_count;
    const char** note_messages;
} ZharError;

// Result structure for lex/parse
typedef struct {
    int success;            // 1 = success, 0 = error
    union {
        ZharTokenArrayHandle tokens;  // Valid if success == 1 (lex)
        ZharASTHandle ast;            // Valid if success == 1 (parse)
    };
    ZharError error;        // Valid if success == 0
} ZharFrontendResult;

// Lexer API
ZharLexerHandle zhar_lexer_create(const char* source);
void zhar_lexer_destroy(ZharLexerHandle lexer);

// Tokenize source code
ZharFrontendResult zhar_lex(const char* source);

// Get tokens from result
ZharTokenArrayHandle zhar_result_get_tokens(ZharFrontendResult result);
void zhar_token_array_destroy(ZharTokenArrayHandle tokens);

// Parser API
ZharParserHandle zhar_parser_create(ZharTokenArrayHandle tokens);
void zhar_parser_destroy(ZharParserHandle parser);

// Parse tokens to AST
ZharFrontendResult zhar_parse(const char* source);

// Get AST from result (opaque handle for now)
ZharASTHandle zhar_result_get_ast(ZharFrontendResult result);
void zhar_ast_destroy(ZharASTHandle ast);

// Error reporting
int zhar_lexer_has_errors(ZharLexerHandle lexer);
size_t zhar_lexer_get_error_count(ZharLexerHandle lexer);
ZharError zhar_lexer_get_error(ZharLexerHandle lexer, size_t index);

int zhar_parser_has_errors(ZharParserHandle parser);
size_t zhar_parser_get_error_count(ZharParserHandle parser);
ZharError zhar_parser_get_error(ZharParserHandle parser, size_t index);

#ifdef __cplusplus
}
#endif

#endif // ZHAR_C_ABI_FRONTEND_H

