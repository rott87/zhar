# ЖАР Standard Library FFI ABI

**Версия:** 2.2.6  
**Дата:** ноември 2025

## Обзор

Стабилен Foreign Function Interface (FFI) ABI за комуникация между runtime и стандартната библиотека. Този интерфейс осигурява:

- **Стабилен ABI контракт** между различни runtime имплементации
- **Cross-language compatibility** (Python, Rust, C++, Go)
- **Type-safe интерфейс** за работа със стойности
- **Memory management** чрез callback функции
- **Error handling** с ясни резултати

## Архитектура

```
┌─────────────┐
│   Runtime   │ (Python/Rust/C++)
└──────┬──────┘
       │ FFI ABI
       ▼
┌─────────────┐
│  std/ffi/   │ (C ABI интерфейс)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  std/       │ (Стандартна библиотека)
└─────────────┘
```

## Използване

### C/C++

```c
#include "zhar_std_ffi.h"

// Създаване на runtime контекст
zhar_runtime_context_t* ctx = zhar_runtime_create(
    malloc, free, NULL, NULL
);

// Задаване на път към std
zhar_runtime_set_std_path(ctx, "/path/to/std");

// Зареждане на модул
zhar_std_module_t* math_module;
zhar_result_t result = zhar_std_load_module(
    ctx, "math", &math_module
);

if (result == ZHAR_RESULT_OK) {
    // Извикване на функция
    zhar_value_t args[2] = {
        zhar_value_int(5),
        zhar_value_int(3)
    };
    zhar_value_t result_val;
    zhar_std_call_function(
        ctx, math_module, "събери",
        args, 2, &result_val
    );
    
    // Освобождаване
    zhar_value_free(ctx, &result_val);
    zhar_std_unload_module(math_module);
}

zhar_runtime_destroy(ctx);
```

### Rust

```rust
use zhar_std_ffi::*;

let ctx = RuntimeContext::create(
    Box::new(|size| Box::new([0u8; size])),
    Box::new(|ptr| drop(ptr)),
    None,
    None,
);

ctx.set_std_path("/path/to/std")?;

let math_module = ctx.load_module("math")?;
let result = math_module.call_function(
    "събери",
    &[Value::Int(5), Value::Int(3)]
)?;

// Освобождаване се случва автоматично (Drop trait)
```

### Python

```python
from zhar_std_ffi import RuntimeContext, Value

ctx = RuntimeContext.create()
ctx.set_std_path("/path/to/std")

math_module = ctx.load_module("math")
result = math_module.call_function(
    "събери",
    [Value.int(5), Value.int(3)]
)
```

## API Референция

### Runtime контекст

- `zhar_runtime_create()` - Създава runtime контекст
- `zhar_runtime_destroy()` - Унищожава runtime контекст
- `zhar_runtime_set_std_path()` - Задава път към std

### Модули

- `zhar_std_load_module()` - Зарежда модул
- `zhar_std_unload_module()` - Освобождава модул
- `zhar_std_module_get_name()` - Връща име на модул
- `zhar_std_module_get_version()` - Връща версия на модул
- `zhar_std_module_get_export()` - Взима експорт по име
- `zhar_std_module_get_all_exports()` - Взима всички експорти

### Функции

- `zhar_std_call_function()` - Извиква функция от модул

### Стойности

- `zhar_value_null()` - Създава null стойност
- `zhar_value_bool()` - Създава bool стойност
- `zhar_value_int()` - Създава int стойност
- `zhar_value_float()` - Създава float стойност
- `zhar_value_string()` - Създава string стойност
- `zhar_value_free()` - Освобождава стойност

### Грешки

- `zhar_get_last_error()` - Връща последното съобщение за грешка
- `zhar_clear_error()` - Изчиства последната грешка

## Типове

### zhar_value_type_t

```c
typedef enum {
    ZHAR_TYPE_NULL,
    ZHAR_TYPE_BOOL,
    ZHAR_TYPE_INT,
    ZHAR_TYPE_FLOAT,
    ZHAR_TYPE_STRING,
    ZHAR_TYPE_LIST,
    ZHAR_TYPE_DICT,
    ZHAR_TYPE_FUNCTION,
    ZHAR_TYPE_OBJECT,
} zhar_value_type_t;
```

### zhar_result_t

```c
typedef enum {
    ZHAR_RESULT_OK = 0,
    ZHAR_RESULT_ERROR,
    ZHAR_RESULT_NOT_FOUND,
    ZHAR_RESULT_TYPE_ERROR,
    ZHAR_RESULT_MEMORY_ERROR,
} zhar_result_t;
```

## Версия

FFI интерфейсът има версия `2.2.6`, която се проверява с:

```c
uint32_t version = zhar_std_ffi_get_version();
// version == 0x020206 (2.2.6)
```

## Memory Management

Memory management се извършва чрез callback функции:

- `zhar_alloc_fn` - За алокация
- `zhar_free_fn` - За освобождаване

Това позволява на runtime да контролира паметта според своите нужди.

## Thread Safety

FFI интерфейсът не е thread-safe по подразбиране. За thread-safe използване, runtime трябва да осигури синхронизация.

## Стабилност

FFI ABI е стабилен и не се променя между patch версии (2.2.x). Промени в ABI се случват само при major версии.

---

**🇧🇬 Стабилен FFI ABI - мост между runtime и стандартната библиотека! 🇧🇬**

