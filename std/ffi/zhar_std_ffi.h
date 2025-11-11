/**
 * ЖАР Standard Library FFI ABI
 * 
 * Стабилен Foreign Function Interface за комуникация между runtime и std.
 * Версия: 2.2.6
 * 
 * Този интерфейс осигурява стабилен ABI контракт между различни runtime
 * имплементации (Python, Rust, C++) и стандартната библиотека.
 */

#ifndef ZHAR_STD_FFI_H
#define ZHAR_STD_FFI_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* ============================================================================
 * Версия и ABI
 * ============================================================================ */

/* FFI версия (интерфейс версия) */
#define ZHAR_STD_FFI_VERSION_MAJOR 2
#define ZHAR_STD_FFI_VERSION_MINOR 2
#define ZHAR_STD_FFI_VERSION_PATCH 6
#define ZHAR_STD_FFI_VERSION ((ZHAR_STD_FFI_VERSION_MAJOR << 16) | \
                              (ZHAR_STD_FFI_VERSION_MINOR << 8) | \
                              (ZHAR_STD_FFI_VERSION_PATCH))

/* ABI версия (бинарна съвместимост) */
#define ZHAR_STD_ABI_VERSION_MAJOR 1
#define ZHAR_STD_ABI_VERSION_MINOR 0
#define ZHAR_STD_ABI_VERSION_PATCH 0
#define ZHAR_STD_ABI_VERSION ((ZHAR_STD_ABI_VERSION_MAJOR << 16) | \
                              (ZHAR_STD_ABI_VERSION_MINOR << 8) | \
                              (ZHAR_STD_ABI_VERSION_PATCH))

/* ============================================================================
 * Типове
 * ============================================================================ */

/**
 * Тип на стойност в ЖАР
 */
typedef enum {
    ZHAR_TYPE_NULL = 0,
    ZHAR_TYPE_BOOL,
    ZHAR_TYPE_INT,
    ZHAR_TYPE_FLOAT,
    ZHAR_TYPE_STRING,
    ZHAR_TYPE_LIST,
    ZHAR_TYPE_DICT,
    ZHAR_TYPE_FUNCTION,
    ZHAR_TYPE_OBJECT,
} zhar_value_type_t;

/**
 * ЖАР стойност (value)
 */
typedef struct {
    zhar_value_type_t type;
    union {
        bool bool_val;
        int64_t int_val;
        double float_val;
        struct {
            const char* data;
            size_t length;
        } string_val;
        struct {
            void* items;
            size_t count;
        } list_val;
        void* dict_val;
        void* function_val;
        void* object_val;
    } as;
} zhar_value_t;

/**
 * Резултат от операция
 */
typedef enum {
    ZHAR_RESULT_OK = 0,
    ZHAR_RESULT_ERROR,
    ZHAR_RESULT_NOT_FOUND,
    ZHAR_RESULT_TYPE_ERROR,
    ZHAR_RESULT_MEMORY_ERROR,
} zhar_result_t;

/**
 * Контекст на runtime
 */
typedef struct zhar_runtime_context zhar_runtime_context_t;

/**
 * Модул от стандартната библиотека
 */
typedef struct zhar_std_module zhar_std_module_t;

/* ============================================================================
 * Callback функции
 * ============================================================================ */

/**
 * Callback за алокация на памет
 */
typedef void* (*zhar_alloc_fn)(size_t size, void* user_data);

/**
 * Callback за освобождаване на памет
 */
typedef void (*zhar_free_fn)(void* ptr, void* user_data);

/**
 * Callback за логване
 */
typedef void (*zhar_log_fn)(const char* message, size_t length, void* user_data);

/* ============================================================================
 * Runtime контекст
 * ============================================================================ */

/**
 * Създава runtime контекст
 */
zhar_runtime_context_t* zhar_runtime_create(
    zhar_alloc_fn alloc_fn,
    zhar_free_fn free_fn,
    zhar_log_fn log_fn,
    void* user_data
);

/**
 * Унищожава runtime контекст
 */
void zhar_runtime_destroy(zhar_runtime_context_t* ctx);

/**
 * Задава път към стандартната библиотека
 */
zhar_result_t zhar_runtime_set_std_path(
    zhar_runtime_context_t* ctx,
    const char* path
);

/* ============================================================================
 * Модули от стандартната библиотека
 * ============================================================================ */

/**
 * Зарежда модул от стандартната библиотека
 */
zhar_result_t zhar_std_load_module(
    zhar_runtime_context_t* ctx,
    const char* module_name,
    zhar_std_module_t** out_module
);

/**
 * Освобождава модул
 */
void zhar_std_unload_module(zhar_std_module_t* module);

/**
 * Връща име на модул
 */
const char* zhar_std_module_get_name(zhar_std_module_t* module);

/**
 * Връща версия на модул
 */
uint32_t zhar_std_module_get_version(zhar_std_module_t* module);

/**
 * Взима експорт от модул по име
 */
zhar_result_t zhar_std_module_get_export(
    zhar_std_module_t* module,
    const char* export_name,
    zhar_value_t* out_value
);

/**
 * Взима всички експорти от модул
 */
zhar_result_t zhar_std_module_get_all_exports(
    zhar_std_module_t* module,
    const char*** out_names,
    zhar_value_t** out_values,
    size_t* out_count
);

/* ============================================================================
 * Извикване на функции
 * ============================================================================ */

/**
 * Извиква функция от модул
 */
zhar_result_t zhar_std_call_function(
    zhar_runtime_context_t* ctx,
    zhar_std_module_t* module,
    const char* function_name,
    const zhar_value_t* args,
    size_t arg_count,
    zhar_value_t* out_result
);

/* ============================================================================
 * Управление на стойности
 * ============================================================================ */

/**
 * Създава null стойност
 */
zhar_value_t zhar_value_null(void);

/**
 * Създава bool стойност
 */
zhar_value_t zhar_value_bool(bool val);

/**
 * Създава int стойност
 */
zhar_value_t zhar_value_int(int64_t val);

/**
 * Създава float стойност
 */
zhar_value_t zhar_value_float(double val);

/**
 * Създава string стойност
 * 
 * Забележка: string данните се копират
 */
zhar_value_t zhar_value_string(
    zhar_runtime_context_t* ctx,
    const char* data,
    size_t length
);

/**
 * Освобождава стойност
 */
void zhar_value_free(zhar_runtime_context_t* ctx, zhar_value_t* value);

/* ============================================================================
 * Грешки
 * ============================================================================ */

/**
 * Връща последното съобщение за грешка
 */
const char* zhar_get_last_error(zhar_runtime_context_t* ctx);

/**
 * Изчиства последната грешка
 */
void zhar_clear_error(zhar_runtime_context_t* ctx);

/* ============================================================================
 * Версия
 * ============================================================================ */

/**
 * Връща версия на FFI интерфейса
 */
uint32_t zhar_std_ffi_get_version(void);

/**
 * Връща ABI версия на стандартната библиотека
 */
uint32_t zhar_std_abi_get_version(void);

#ifdef __cplusplus
}
#endif

#endif /* ZHAR_STD_FFI_H */

