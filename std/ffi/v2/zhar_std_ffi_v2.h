/**
 * ЖАР Standard Library FFI ABI v2
 * 
 * Стабилен Foreign Function Interface за комуникация между runtime и std.
 * ABI Версия: v2.0
 * 
 * Този интерфейс разширява v1 с нови функции и подобрения.
 * 
 * ABI v2 е обратно съвместим с v1 за основните операции.
 */

#ifndef ZHAR_STD_FFI_V2_H
#define ZHAR_STD_FFI_V2_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

// Включва v1 за обратна съвместимост
#include "../v1/zhar_std_ffi_v1.h"

#ifdef __cplusplus
extern "C" {
#endif

/* ============================================================================
 * ABI Версия
 * ============================================================================ */

#define ZHAR_STD_FFI_ABI_V2_MAJOR 2
#define ZHAR_STD_FFI_ABI_V2_MINOR 0
#define ZHAR_STD_FFI_ABI_V2_VERSION ((ZHAR_STD_FFI_ABI_V2_MAJOR << 8) | \
                                      ZHAR_STD_FFI_ABI_V2_MINOR)

/* ============================================================================
 * Нови типове в v2
 * ============================================================================ */

/**
 * Опции за зареждане на модул
 */
typedef struct {
    bool lazy_load;           // Зареждане при първо използване
    bool cache_enabled;       // Кеширане на модули
    uint32_t timeout_ms;      // Timeout за зареждане (0 = без timeout)
} zhar_module_load_options_t;

/**
 * Статистики за модул
 */
typedef struct {
    uint64_t load_count;       // Брой зареждания
    uint64_t call_count;      // Брой извиквания на функции
    uint64_t error_count;     // Брой грешки
    uint64_t memory_used;     // Използвана памет в байтове
} zhar_module_stats_t;

/* ============================================================================
 * Разширени функции в v2
 * ============================================================================ */

/**
 * Зарежда модул с опции (v2)
 */
zhar_result_t zhar_std_load_module_v2(
    zhar_runtime_context_t* ctx,
    const char* module_name,
    const zhar_module_load_options_t* options,
    zhar_std_module_t** out_module
);

/**
 * Връща статистики за модул (v2)
 */
zhar_result_t zhar_std_module_get_stats_v2(
    zhar_std_module_t* module,
    zhar_module_stats_t* out_stats
);

/**
 * Презарежда модул (v2)
 */
zhar_result_t zhar_std_module_reload_v2(
    zhar_runtime_context_t* ctx,
    zhar_std_module_t* module
);

/**
 * Проверява дали модул е зареден (v2)
 */
bool zhar_std_module_is_loaded_v2(
    zhar_runtime_context_t* ctx,
    const char* module_name
);

/**
 * Връща списък с всички заредени модули (v2)
 */
zhar_result_t zhar_std_get_loaded_modules_v2(
    zhar_runtime_context_t* ctx,
    const char*** out_names,
    size_t* out_count
);

/**
 * Изчиства кеша на модули (v2)
 */
void zhar_std_clear_module_cache_v2(zhar_runtime_context_t* ctx);

/**
 * Връща ABI версия
 */
uint32_t zhar_std_ffi_get_abi_version_v2(void);

#ifdef __cplusplus
}
#endif

#endif /* ZHAR_STD_FFI_V2_H */

