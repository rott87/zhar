# ЖАР v3 - Stdlib Versioning

**Версия:** v3.0.0-versioning  
**Дата:** 2024-11-12  
**Статус:** ✅ **ФИНАЛИЗИРАН** - Референция за версияция на stdlib

## Преглед

Този документ финализира версияцията на стандартната библиотека за ЖАР v3 с семантично версиониране и ABI версиониране.

## 1. Семантично Версиониране

**Статус:** ✅ Имплементирано  
**Референция:** `std/VERSIONING.md`

ЖАР stdlib използва [Semantic Versioning](https://semver.org/) (SemVer):

- **MAJOR** (X.0.0): Breaking changes в API
- **MINOR** (0.X.0): Нови функционалности, backward compatible
- **PATCH** (0.0.X): Bug fixes, backward compatible

### 1.1 Версии по Слоеве

| Слой | Версия | Статус |
|------|--------|--------|
| `core/` | v1.0.0 | ✅ Стабилен |
| `io/` | v1.0.0 | ✅ Стабилен |
| `strings/` | v1.0.0 | ✅ Стабилен |
| `math/` | v1.0.0 | ✅ Стабилен |
| `collections/` | v1.0.0 | ✅ Стабилен |
| `time/` | v1.0.0 | ✅ Стабилен |
| `async/` | v0.1.0 | ⚠️ Експериментално |
| `system/` | v1.0.0 | ✅ Стабилен |
| `errors/` | v1.0.0 | ✅ Стабилен |
| `logic/` | v1.0.0 | ✅ Стабилен |
| `bridges/` | v0.1.0 | ⚠️ Експериментално |

### 1.2 Обща Версия

- **Stdlib Version:** v3.0.0
- **ЖАР Version:** v3.0.0
- **Git Tag:** `stdlib-v3-stabilization`

## 2. ABI Версиониране

**Статус:** ✅ Имплементирано  
**Референция:** `std/ABI_VERSIONING.md`, `std/stdlib/abi.rs`

### 2.1 ABI Версии

#### ABI v1.0.0 (Текуща)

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

#### ABI v2.0.0 (Бъдеща)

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

### 2.2 ABI по Слоеве

| Слой | ABI | Статус |
|------|-----|--------|
| `core/` | v1.0.0 | ✅ Стабилен |
| `io/` | v1.0.0 | ✅ Стабилен |
| `strings/` | v1.0.0 | ✅ Стабилен |
| `math/` | v1.0.0 | ✅ Стабилен |
| `collections/` | v1.0.0 | ✅ Стабилен |
| `time/` | v1.0.0 | ✅ Стабилен |
| `async/` | v0.1.0 | ⚠️ Експериментално |
| `system/` | v1.0.0 | ✅ Стабилен |
| `errors/` | v1.0.0 | ✅ Стабилен |
| `logic/` | v1.0.0 | ✅ Стабилен |
| `bridges/` | v0.1.0 | ⚠️ Експериментално |

## 3. Версияция в Cargo.toml

### 3.1 Workspace Version

```toml
[workspace.package]
version = "1.0.0"  # Семантично версиониране: v1.0.0 за std
edition = "2021"
authors = ["ЖАР Team <dev@zhar.bg>"]
license = "MIT"
repository = "https://git.vi-lab.eu/orion/zhar"
```

### 3.2 Stdlib Version

```toml
[package]
name = "zhar_stdlib"
version.workspace = true
edition.workspace = true

# ABI версия за независима компилация
[package.metadata]
abi-version = "1"
abi-version-major = 1
abi-version-minor = 0
abi-version-patch = 0

[features]
default = ["abi-v1"]
# ABI версии
abi-v1 = []  # ABI версия 1 (текуща)
abi-v2 = []  # ABI версия 2 (бъдеща)
```

## 4. Версияция в Rust

### 4.1 ABI Version Constants

```rust
// std/stdlib/abi.rs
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
```

## 5. Версияция в C/C++

### 5.1 ABI Version Macros

```c
// std/ffi/v1/zhar_std_ffi_v1.h
#define ZHAR_STD_FFI_ABI_V1_MAJOR 1
#define ZHAR_STD_FFI_ABI_V1_MINOR 0
#define ZHAR_STD_FFI_ABI_V1_VERSION ((ZHAR_STD_FFI_ABI_V1_MAJOR << 8) | \
                                      ZHAR_STD_FFI_ABI_V1_MINOR)

uint32_t zhar_std_abi_get_version(void);
```

## 6. Версияция в Python

### 6.1 ABI Version Function

```python
# std/stdlib/__init__.py
def abi_version():
    """Връща ABI версия като tuple (major, minor, patch)."""
    return (1, 0, 0)

def is_abi_compatible(required_major, required_minor=None):
    """Проверява дали ABI версията е съвместима."""
    major, minor, patch = abi_version()
    if major != required_major:
        return False
    if required_minor is not None:
        return minor >= required_minor
    return True
```

## 7. Обратна Съвместимост

### 7.1 Правила

1. **Стабилни API** - Всички функции, които са маркирани като ✅ **Стабилен**, няма да променят сигнатурата си
2. **Нови функции** - Могат да се добавят в patch/minor версии
3. **Deprecation** - Минимум 2 версии преди премахване
4. **Breaking changes** - Само при major версия (v1.0.0 → v2.0.0)

### 7.2 Deprecation Policy

При deprecation на функция:

```zhar
// Deprecated функция
@deprecated(since = "1.0.0", note = "Използвай нова_функция()")
функция стара_функция()
    // ...
край
```

## 8. Версия

- **Versioning Version:** v3.0.0-versioning
- **ЖАР Version:** v3.0.0
- **Git Tag:** `stdlib-v3-stabilization`

## 9. Референции

- **Stdlib v3 Stabilization:** `docs/STDLIB_V3_STABILIZATION.md`
- **Layers v3:** `std/LAYERS_V3_STABILIZED.md`
- **ABI v3:** `std/STDLIB_V3_ABI.md`
- **API v3:** `std/STDLIB_V3_API.md`
- **Versioning:** `std/VERSIONING.md`
- **ABI Versioning:** `std/ABI_VERSIONING.md`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v3.0.0-versioning

