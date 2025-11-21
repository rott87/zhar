/**
 * ЖАР C++ Core v3 - C ABI Interface (нови функции)
 * 
 * НЕ променяме старите сигнатури!
 * Добавяме нови функции с нови имена за v3
 */

#ifndef ZHAR_C_ABI_V3_H
#define ZHAR_C_ABI_V3_H

#ifdef __cplusplus
extern "C" {
#endif

#include <stdint.h>
#include <stddef.h>

// Opaque handles (нови за v3)
typedef struct ZharV3Compiler* ZharV3CompilerHandle;
typedef struct ZharV3ZirProgram* ZharV3ZirProgramHandle;
typedef void* ZharV3ResultHandle;  // Opaque pointer

// Error structure (същият като v2, но с ново име за яснота)
typedef struct {
    uint32_t code;
    uint32_t start_line;
    uint32_t start_col;
    uint32_t end_line;
    uint32_t end_col;
    const char* message;
    size_t note_count;
    const char** note_messages;
} ZharV3Error;

// Result structure (ново име)
typedef struct {
    int success;  // 1 = success, 0 = error
    ZharV3ZirProgramHandle zir_program;  // Valid if success == 1
    ZharV3Error error;                    // Valid if success == 0
} ZharV3Result;

// v3 Compiler API (нови функции)
ZharV3CompilerHandle zhar_v3_compiler_create(void);
void zhar_v3_compiler_destroy(ZharV3CompilerHandle compiler);

// Compile source code to ZIR (v3)
ZharV3ResultHandle zhar_v3_compile_to_zir(ZharV3CompilerHandle compiler, const char* source);
void zhar_v3_result_destroy(ZharV3ResultHandle result);

// Get result
ZharV3Result zhar_v3_result_get(ZharV3ResultHandle result);

// ZIR Program API (v3)
void zhar_v3_zir_program_destroy(ZharV3ZirProgramHandle program);

// Serialization (v3 ZIR format)
size_t zhar_v3_zir_serialize(ZharV3ZirProgramHandle program, uint8_t* buffer, size_t buffer_size);
ZharV3ZirProgramHandle zhar_v3_zir_deserialize(const uint8_t* data, size_t data_size);
int zhar_v3_zir_validate_format(const uint8_t* data, size_t data_size);

// Execution (v3)
int zhar_v3_zir_execute(ZharV3ZirProgramHandle program);

// Version
const char* zhar_v3_version(void);

// Frontend API (C wrapper for C++ frontend functions)
// Opaque handle for AST Program
typedef struct ZharV3ASTProgram* ZharV3ASTProgramHandle;

// Frontend result structure
typedef struct {
    int success;  // 1 = success, 0 = error
    ZharV3ASTProgramHandle ast_program;  // Valid if success == 1
    ZharV3Error error;                    // Valid if success == 0
} ZharV3FrontendResult;

// Parse source code to AST (C wrapper)
ZharV3FrontendResult zhar_v3_parse(const char* source);

// Destroy AST program handle
void zhar_v3_ast_program_destroy(ZharV3ASTProgramHandle program);

#ifdef __cplusplus
}
#endif

#endif // ZHAR_C_ABI_V3_H

