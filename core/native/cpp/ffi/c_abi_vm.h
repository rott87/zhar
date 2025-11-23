/**
 * ЖАР C++ Core - VM C ABI Interface
 * 
 * Стабилен C API за създаване и изпълнение на VM инстанции
 * 
 * Функции:
 * - zhar_vm_create() -> VM handle
 * - zhar_vm_destroy(handle)
 * - zhar_vm_eval_string(handle, source) -> result
 */

#ifndef ZHAR_C_ABI_VM_H
#define ZHAR_C_ABI_VM_H

#ifdef __cplusplus
extern "C" {
#endif

#include <stdint.h>
#include <stddef.h>

// Opaque VM handle
typedef struct ZharVM* ZharVMHandle;

// Value types
typedef enum {
    ZHAR_VALUE_NULL = 0,
    ZHAR_VALUE_NUMBER,
    ZHAR_VALUE_STRING,
    ZHAR_VALUE_BOOLEAN,
    ZHAR_VALUE_ERROR
} ZharValueType;

// Value structure (C-compatible)
typedef struct {
    ZharValueType type;
    union {
        double number;
        const char* string;  // Owned by VM, valid until next eval or destroy
        int boolean;  // 1 = true, 0 = false
    } data;
} ZharValue;

// Result structure
typedef struct {
    int success;  // 1 = success, 0 = error
    ZharValue value;  // Valid if success == 1
    const char* error_message;  // Valid if success == 0, owned by VM
    uint32_t error_line;
    uint32_t error_col;
} ZharVMResult;

// VM lifecycle
ZharVMHandle zhar_vm_create(void);
void zhar_vm_destroy(ZharVMHandle vm);

// Execute ЖАР source code
ZharVMResult zhar_vm_eval_string(ZharVMHandle vm, const char* source);

// Get last error (if any)
const char* zhar_vm_get_last_error(ZharVMHandle vm);

// Set/get global variable
int zhar_vm_set_global(ZharVMHandle vm, const char* name, const ZharValue* value);
int zhar_vm_get_global(ZharVMHandle vm, const char* name, ZharValue* out_value);

#ifdef __cplusplus
}
#endif

#endif // ZHAR_C_ABI_VM_H








