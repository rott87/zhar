//! ABI версиониране за стандартната библиотека
//!
//! Позволява независима компилация на stdlib с версиониран ABI

/// ABI версия - Major
pub const ABI_VERSION_MAJOR: u32 = 1;

/// ABI версия - Minor
pub const ABI_VERSION_MINOR: u32 = 0;

/// ABI версия - Patch
pub const ABI_VERSION_PATCH: u32 = 0;

/// Пълна ABI версия като u32
/// Формат: (MAJOR << 16) | (MINOR << 8) | PATCH
pub const ABI_VERSION: u32 = (ABI_VERSION_MAJOR << 16) | (ABI_VERSION_MINOR << 8) | ABI_VERSION_PATCH;

/// Връща ABI версия като tuple
///
/// # Пример
/// ```rust
/// let (major, minor, patch) = abi_version();
/// assert_eq!((major, minor, patch), (1, 0, 0));
/// ```
pub fn abi_version() -> (u32, u32, u32) {
    (ABI_VERSION_MAJOR, ABI_VERSION_MINOR, ABI_VERSION_PATCH)
}

/// Връща ABI версия като u32
///
/// # Пример
/// ```rust
/// let version = abi_version_u32();
/// assert_eq!(version, 0x010000); // 1.0.0
/// ```
pub fn abi_version_u32() -> u32 {
    ABI_VERSION
}

/// Проверява дали ABI версията е съвместима
///
/// # Аргументи
/// - `required_major`: Задължителна major версия
/// - `required_minor`: Минимална minor версия (опционално)
///
/// # Пример
/// ```rust
/// assert!(is_abi_compatible(1, Some(0)));  // v1.0.0+
/// assert!(!is_abi_compatible(2, None));   // v2.x.x не е съвместима
/// ```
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
///
/// # Пример
/// ```rust
/// assert_eq!(abi_version_string(), "1.0.0");
/// ```
pub fn abi_version_string() -> String {
    format!("{}.{}.{}", ABI_VERSION_MAJOR, ABI_VERSION_MINOR, ABI_VERSION_PATCH)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_abi_version() {
        assert_eq!(abi_version(), (1, 0, 0));
        assert_eq!(abi_version_u32(), 0x010000);
        assert_eq!(abi_version_string(), "1.0.0");
    }

    #[test]
    fn test_abi_compatibility() {
        assert!(is_abi_compatible(1, None));
        assert!(is_abi_compatible(1, Some(0)));
        assert!(!is_abi_compatible(2, None));
        assert!(!is_abi_compatible(1, Some(1)));
    }
}

