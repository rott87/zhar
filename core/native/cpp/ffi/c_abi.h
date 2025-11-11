/**
 * ЖАР C++ Core v2 - C ABI Interface
 * 
 * Стабилен extern "C" слой за interop с Rust/Go/Python
 */

#ifndef ZHAR_C_ABI_H
#define ZHAR_C_ABI_H

#ifdef __cplusplus
extern "C" {
#endif

#include <stdint.h>
#include <stddef.h>

// Opaque handles
typedef struct ZharCompiler* ZharCompilerHandle;
typedef struct ZharProgram* ZharProgramHandle;
typedef struct ZharResult* ZharResultHandle;

// Error structure (C-compatible)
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

// Result structure
typedef struct {
    int success;  // 1 = success, 0 = error
    ZharProgramHandle program;  // Valid if success == 1
    ZharError error;            // Valid if success == 0
} ZharResult;

// Compiler API
ZharCompilerHandle zhar_compiler_create(void);
void zhar_compiler_destroy(ZharCompilerHandle compiler);

// Compile source code
ZharResultHandle zhar_compile(ZharCompilerHandle compiler, const char* source);
void zhar_result_destroy(ZharResultHandle result);

// Get result
ZharResult zhar_result_get(ZharResultHandle result);

// Program API
void zhar_program_destroy(ZharProgramHandle program);
int zhar_program_execute(ZharProgramHandle program);

// Serialization (v3 ZIR format)
size_t zhar_v3_zir_serialize(ZharProgramHandle program, uint8_t* buffer, size_t buffer_size);
int zhar_v3_zir_serialize_to_file(ZharProgramHandle program, const char* filepath);
ZharProgramHandle zhar_v3_zir_deserialize(const uint8_t* data, size_t data_size);
ZharProgramHandle zhar_v3_zir_deserialize_from_file(const char* filepath);
int zhar_v3_zir_validate_format(const uint8_t* data, size_t data_size);

// Version
const char* zhar_version(void);

#ifdef __cplusplus
}
#endif

#endif // ZHAR_C_ABI_H

