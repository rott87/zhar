# ABI Версиониране на Стандартната Библиотека

**Версия:** 2.2.11  
**Дата:** ноември 2025

## Обзор

Стандартната библиотека на ЖАР поддържа версиониран ABI (Application Binary Interface), което позволява:

- **Независима компилация** на stdlib отделно от runtime
- **Обратна съвместимост** между различни версии
- **Паралелно развитие** на runtime и stdlib
- **Стабилен ABI контракт** между версии

## ABI Версии

### ABI v1 (Текуща)
- **Версия:** 1.0.0
- **FFI версия:** 2.2.6
- **Статус:** Стабилен
- **Описание:** Първоначален ABI с базови функции

### ABI v2 (Бъдеща)
- **Версия:** 2.0.0
- **FFI версия:** 3.0.0
- **Статус:** Планирана
- **Описание:** Разширен ABI с допълнителни функции

## Структура

```
std/
├── Cargo.toml              # Workspace root
├── stdlib/
│   ├── Cargo.toml          # Главен модул (версиониран)
│   └── lib.rs
├── ffi/
│   ├── zhar_std_ffi.h      # C ABI header (версиониран)
│   ├── rust_bindings.rs    # Rust bindings
│   └── README.md
└── ABI_VERSIONING.md       # Този файл
```

## Компилация

### Като част от workspace

```bash
cd std/
cargo build
```

### Отделно (standalone)

```bash
cd std/stdlib/
cargo build --release
```

### С конкретна ABI версия

```bash
# ABI v1
cargo build --features abi-v1

# ABI v2 (когато е налична)
cargo build --features abi-v2
```

## Версиониране

### Cargo.toml

```toml
[package]
name = "zhar_stdlib"
version = "1.0.0"  # Семантично версиониране
abi-version = "1"   # ABI версия

[features]
default = ["abi-v1"]
abi-v1 = []  # ABI версия 1
abi-v2 = []  # ABI версия 2 (бъдеща)
```

### FFI Header

```c
// ABI версия
#define ZHAR_STD_ABI_VERSION_MAJOR 1
#define ZHAR_STD_ABI_VERSION_MINOR 0
#define ZHAR_STD_ABI_VERSION_PATCH 0
#define ZHAR_STD_ABI_VERSION ((ZHAR_STD_ABI_VERSION_MAJOR << 16) | \
                              (ZHAR_STD_ABI_VERSION_MINOR << 8) | \
                              (ZHAR_STD_ABI_VERSION_PATCH))

// Проверка на ABI версия
uint32_t zhar_std_abi_get_version(void);
```

## Проверка на ABI версия

### C/C++

```c
#include "zhar_std_ffi.h"

uint32_t abi_version = zhar_std_abi_get_version();
if (abi_version != ZHAR_STD_ABI_VERSION) {
    fprintf(stderr, "ABI версия несъвместима: очаквана %d, получена %d\n",
            ZHAR_STD_ABI_VERSION, abi_version);
    exit(1);
}
```

### Rust

```rust
use zhar_stdlib::abi_version;

let version = abi_version();
assert_eq!(version, (1, 0, 0));
```

### Python

```python
from zhar_stdlib import abi_version

version = abi_version()
assert version == (1, 0, 0)
```

## Миграция между ABI версии

### От v1 към v2

1. Проверка на текущата версия
2. Обновяване на зависимости
3. Прекомпилиране на stdlib
4. Тестване на съвместимост

### Обратна съвместимост

- ABI v2 runtime може да работи с ABI v1 stdlib (с ограничения)
- ABI v1 runtime **не може** да работи с ABI v2 stdlib

## Стабилност

- **Major ABI версия** (v1 → v2): Промени в структури, нови задължителни функции
- **Minor ABI версия** (v1.0 → v1.1): Нови опционални функции, обратно съвместими
- **Patch ABI версия** (v1.0.0 → v1.0.1): Bug fixes, без промени в ABI

## Best Practices

1. **Винаги проверявайте ABI версията** при зареждане на stdlib
2. **Използвайте feature flags** за избор на ABI версия
3. **Документирайте промените** в ABI между версии
4. **Тествайте съвместимостта** преди публикуване

## Пример: Standalone Build

```bash
# Създаване на standalone build
cd std/stdlib
cargo build --release --features abi-v1

# Резултат: target/release/libzhar_stdlib.a
# Може да се използва независимо от workspace
```

## Пример: Runtime Integration

```c
// Runtime зарежда stdlib с проверка на ABI версия
zhar_runtime_context_t* ctx = zhar_runtime_create(...);
zhar_std_module_t* stdlib_module;

zhar_result_t result = zhar_std_load_module(ctx, "stdlib", &stdlib_module);
if (result == ZHAR_RESULT_OK) {
    uint32_t abi_version = zhar_std_module_get_abi_version(stdlib_module);
    if (abi_version != ZHAR_STD_ABI_VERSION) {
        fprintf(stderr, "ABI несъвместимост!\n");
        zhar_std_unload_module(stdlib_module);
        return -1;
    }
    // Използване на stdlib...
}
```

---

**🇧🇬 Версиониран ABI - независима компилация и стабилност! 🇧🇬**

