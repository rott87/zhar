# ЖАР Standard Library ABI Версиониране

**Версия:** 2.2.11  
**Дата:** ноември 2025

## Обзор

Стандартната библиотека поддържа версиониран ABI (Application Binary Interface) за обратна съвместимост и стабилност. Всяка ABI версия е стабилна и не се променя след публикуване.

## ABI Версии

### ABI v1.0

**Статус:** Стабилен  
**Файл:** `std/ffi/v1/zhar_std_ffi_v1.h`

Основни функции:
- Runtime контекст управление
- Зареждане и освобождаване на модули
- Извикване на функции
- Управление на стойности
- Обработка на грешки

**Функции:**
- `zhar_runtime_create_v1()`
- `zhar_runtime_destroy_v1()`
- `zhar_std_load_module_v1()`
- `zhar_std_call_function_v1()`
- `zhar_value_*_v1()`

### ABI v2.0

**Статус:** Стабилен  
**Файл:** `std/ffi/v2/zhar_std_ffi_v2.h`

Разширения над v1:
- Опции за зареждане на модули
- Статистики за модули
- Презареждане на модули
- Кеширане на модули
- Списък с заредени модули

**Нови функции:**
- `zhar_std_load_module_v2()` - Зареждане с опции
- `zhar_std_module_get_stats_v2()` - Статистики
- `zhar_std_module_reload_v2()` - Презареждане
- `zhar_std_get_loaded_modules_v2()` - Списък модули
- `zhar_std_clear_module_cache_v2()` - Изчистване на кеш

## Обратна съвместимост

- **v2 е обратно съвместим с v1** - Всички v1 функции работят с v2
- **v1 функции остават достъпни** - Можете да използвате v1 или v2 функции
- **Нови функции са само в v2** - За нови функции използвайте v2

## Използване

### Използване на v1

```c
#include "zhar_std_ffi/v1/zhar_std_ffi_v1.h"

zhar_runtime_context_t* ctx = zhar_runtime_create_v1(
    malloc, free, NULL, NULL
);

zhar_std_module_t* module;
zhar_std_load_module_v1(ctx, "math", &module);
```

### Използване на v2

```c
#include "zhar_std_ffi/v2/zhar_std_ffi_v2.h"

zhar_runtime_context_t* ctx = zhar_runtime_create_v1(
    malloc, free, NULL, NULL
);

// Можете да използвате v1 функции
zhar_std_module_t* module;
zhar_std_load_module_v1(ctx, "math", &module);

// Или v2 функции с опции
zhar_module_load_options_t options = {
    .lazy_load = false,
    .cache_enabled = true,
    .timeout_ms = 5000
};
zhar_std_load_module_v2(ctx, "math", &options, &module);

// Нови v2 функции
zhar_module_stats_t stats;
zhar_std_module_get_stats_v2(module, &stats);
```

## Компилация

### Компилация с v1

```bash
cd std
cargo build --features abi-v1
```

### Компилация с v2

```bash
cd std
cargo build --features abi-v2
```

### Компилация с всички версии

```bash
cd std
cargo build --features abi-v1,abi-v2
```

## Отделена компилация

Стандартната библиотека може да се компилира отделно:

```bash
cd std
cargo build --release

# Или с конкретна ABI версия
cargo build --release --features abi-v2
```

## Версиониране

### Правила за версиониране

1. **Major версия (v1 → v2)** - Промени в ABI структури или функции
2. **Minor версия (v2.0 → v2.1)** - Нови функции без промени в съществуващи
3. **Patch версия** - Само bug fixes, без промени в ABI

### Добавяне на нова ABI версия

1. Създайте нова директория `std/ffi/v3/`
2. Копирайте `zhar_std_ffi_v2.h` като база
3. Добавете нови функции с `_v3` суфикс
4. Обновете `ABI_VERSIONING.md`
5. Добавете feature flag в `Cargo.toml`

## Стабилност

- **ABI версиите са стабилни** - Не се променят след публикуване
- **Обратна съвместимост** - Стари версии продължават да работят
- **Документация** - Всяка версия има пълна документация

---

**🇧🇬 Версиониран ABI - стабилност и обратна съвместимост! 🇧🇬**

