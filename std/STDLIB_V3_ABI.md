# ЖАР v3 - Stdlib ABI Версиониране

**Версия:** v3.0.0-abi  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - Референция за ABI версиониране

## Преглед

Този документ финализира ABI (Application Binary Interface) версионирането на стандартната библиотека за ЖАР v3 с стабилни ABI контракти и обратна съвместимост.

## 1. ABI Версии

### 1.1 ABI v1.0.0 (Текуща)

**Статус:** ✅ Стабилен  
**Версия:** v1.0.0  
**FFI версия:** v2.2.6  
**Дата:** 2024-11-12

**Основни функции:**
- Runtime контекст управление
- Зареждане и освобождаване на модули
- Извикване на функции
- Управление на стойности
- Обработка на грешки

**Файлове:**
- `std/ffi/v1/zhar_std_ffi_v1.h` - C ABI header
- `std/stdlib/abi.rs` - Rust ABI implementation

### 1.2 ABI v2.0.0 (Бъдеща)

**Статус:** Планирана  
**Версия:** v2.0.0  
**FFI версия:** v3.0.0  
**Дата:** TBD

**Разширения:**
- Опции за зареждане на модули
- Статистики за модули
- Презареждане на модули
- Кеширане на модули
- Списък с заредени модули

**Файлове:**
- `std/ffi/v2/zhar_std_ffi_v2.h` - C ABI header
- `std/stdlib/abi.rs` - Rust ABI implementation (разширен)

## 2. ABI Структура

### 2.1 C ABI Header

```c
// std/ffi/v1/zhar_std_ffi_v1.h
#ifndef ZHAR_STD_FFI_V1_H
#define ZHAR_STD_FFI_V1_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* ABI версия */
#define ZHAR_STD_ABI_VERSION_MAJOR 1
#define ZHAR_STD_ABI_VERSION_MINOR 0
#define ZHAR_STD_ABI_VERSION_PATCH 0
#define ZHAR_STD_ABI_VERSION ((ZHAR_STD_ABI_VERSION_MAJOR << 16) | \
                              (ZHAR_STD_ABI_VERSION_MINOR << 8) | \
                              (ZHAR_STD_ABI_VERSION_PATCH))

/* Типове */
typedef enum {
    ZHAR_TYPE_NULL = 0,
    ZHAR_TYPE_BOOL,
    ZHAR_TYPE_INT,
    ZHAR_TYPE_FLOAT,
    ZHAR_TYPE_STRING,
    ZHAR_TYPE_LIST,
    ZHAR_TYPE_DICT,
} zhar_type_t;

/* Стойност */
typedef struct {
    zhar_type_t type;
    union {
        bool bool_value;
        int64_t int_value;
        double float_value;
        char* string_value;
        void* list_value;
        void* dict_value;
    } data;
} zhar_value_t;

/* Runtime контекст */
typedef struct zhar_runtime_context zhar_runtime_context_t;

/* Модул */
typedef struct zhar_std_module zhar_std_module_t;

/* Функции */
uint32_t zhar_std_abi_get_version(void);
zhar_runtime_context_t* zhar_runtime_create_v1(
    void* (*malloc_fn)(size_t),
    void (*free_fn)(void*),
    void* user_data,
    void* (*error_handler)(const char*)
);
void zhar_runtime_destroy_v1(zhar_runtime_context_t* ctx);
int zhar_std_load_module_v1(
    zhar_runtime_context_t* ctx,
    const char* module_name,
    zhar_std_module_t** module
);
int zhar_std_call_function_v1(
    zhar_std_module_t* module,
    const char* function_name,
    const zhar_value_t* args,
    size_t args_count,
    zhar_value_t* result
);
void zhar_std_unload_module_v1(zhar_std_module_t* module);

#ifdef __cplusplus
}
#endif

#endif /* ZHAR_STD_FFI_V1_H */
```

### 2.2 Rust ABI Implementation

```rust
// std/stdlib/abi.rs
//! ABI версиониране за стандартната библиотека

/// ABI версия - Major
pub const ABI_VERSION_MAJOR: u32 = 1;

/// ABI версия - Minor
pub const ABI_VERSION_MINOR: u32 = 0;

/// ABI версия - Patch
pub const ABI_VERSION_PATCH: u32 = 0;

/// Пълна ABI версия като u32
pub const ABI_VERSION: u32 = (ABI_VERSION_MAJOR << 16) | (ABI_VERSION_MINOR << 8) | ABI_VERSION_PATCH;

/// Връща ABI версия като tuple
pub fn abi_version() -> (u32, u32, u32) {
    (ABI_VERSION_MAJOR, ABI_VERSION_MINOR, ABI_VERSION_PATCH)
}

/// Връща ABI версия като u32
pub fn abi_version_u32() -> u32 {
    ABI_VERSION
}

/// Проверява дали ABI версията е съвместима
pub fn is_abi_compatible(required_major: u32, required_minor: Option<u32>) -> bool {
    if ABI_VERSION_MAJOR != required_major {
        return false;
    }
    
    if let Some(minor) = required_minor {
        ABI_VERSION_MINOR >= minor
    } else {
        true
    }
}

/// Връща ABI версия като низ
pub fn abi_version_string() -> String {
    format!("{}.{}.{}", ABI_VERSION_MAJOR, ABI_VERSION_MINOR, ABI_VERSION_PATCH)
}
```

## 3. ABI Проверка

### 3.1 Rust

```rust
use zhar_stdlib::abi_version;

let (major, minor, patch) = abi_version();
assert_eq!((major, minor, patch), (1, 0, 0));

let is_compatible = is_abi_compatible(1, Some(0));
assert!(is_compatible);
```

### 3.2 C/C++

```c
#include "zhar_std_ffi/v1/zhar_std_ffi_v1.h"

uint32_t abi_version = zhar_std_abi_get_version();
if (abi_version != ZHAR_STD_ABI_VERSION) {
    fprintf(stderr, "ABI версия несъвместима: очаквана %d, получена %d\n",
            ZHAR_STD_ABI_VERSION, abi_version);
    exit(1);
}
```

### 3.3 Python

```python
from zhar_stdlib import abi_version

version = abi_version()
assert version == (1, 0, 0)

is_compatible = is_abi_compatible(1, 0)
assert is_compatible
```

## 4. Обратна Съвместимост

### 4.1 Правила

- **ABI v2 е обратно съвместим с v1** - Всички v1 функции работят с v2
- **v1 функции остават достъпни** - Можете да използвате v1 или v2 функции
- **Нови функции са само в v2** - За нови функции използвайте v2

### 4.2 Миграция

#### От v1 към v2

1. Проверка на текущата версия
2. Обновяване на зависимости
3. Прекомпилиране на stdlib
4. Тестване на съвместимост

## 5. Стабилност

### 5.1 Правила за Стабилност

- **Major ABI версия** (v1 → v2): Промени в структури, нови задължителни функции
- **Minor ABI версия** (v1.0 → v1.1): Нови опционални функции, обратно съвместими
- **Patch ABI версия** (v1.0.0 → v1.0.1): Bug fixes, без промени в ABI

### 5.2 Гаранции

- **ABI версиите са стабилни** - Не се променят след публикуване
- **Обратна съвместимост** - Стари версии продължават да работят
- **Документация** - Всяка версия има пълна документация

## 6. Компилация

### 6.1 Като част от workspace

```bash
cd std/
cargo build
```

### 6.2 Отделно (standalone)

```bash
cd std/stdlib/
cargo build --release
```

### 6.3 С конкретна ABI версия

```bash
# ABI v1
cargo build --features abi-v1

# ABI v2 (когато е налична)
cargo build --features abi-v2
```

## 7. Версия

- **ABI Version:** v3.0.0-abi
- **ЖАР Version:** v3.0.0
- **Git Tag:** `stdlib-v3-stabilization`

## 8. Референции

- **Stdlib v3 Stabilization:** `docs/STDLIB_V3_STABILIZATION.md`
- **Layers v3:** `std/LAYERS_V3_STABILIZED.md`
- **ABI Versioning:** `std/ABI_VERSIONING.md`
- **FFI ABI:** `std/ffi/ABI_VERSIONING.md`
- **ABI Rust:** `std/stdlib/abi.rs`
- **FFI Header:** `std/ffi/v1/zhar_std_ffi_v1.h`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-abi

