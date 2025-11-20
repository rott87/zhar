//! Conditional compilation за логване и debug проверки
//! 
//! Този модул предоставя константи и макроси за conditional compilation
//! които се използват за оптимизация на release builds.

/// Дали логването е активирано
/// 
/// В debug builds: true
/// В release builds: false
#[cfg(debug_assertions)]
pub const ENABLE_LOGGING: bool = true;

#[cfg(not(debug_assertions))]
pub const ENABLE_LOGGING: bool = false;

/// Дали debug assertions са активирани в VM
/// 
/// Активира се само с feature flag "debug-vm"
#[cfg(feature = "debug-vm")]
pub const ENABLE_VM_DEBUG: bool = true;

#[cfg(not(feature = "debug-vm"))]
pub const ENABLE_VM_DEBUG: bool = false;

/// Macro за conditional logging в горещите пътеки
/// 
/// Използва се вместо директно log::debug! за да се избегне overhead в release
#[macro_export]
macro_rules! vm_log {
    ($($arg:tt)*) => {
        #[cfg(debug_assertions)]
        {
            log::debug!($($arg)*);
        }
    };
}

/// Macro за conditional debug assertions в VM
/// 
/// Използва се вместо debug_assert! за да се контролира чрез feature flag
#[macro_export]
macro_rules! vm_debug_assert {
    ($cond:expr) => {
        #[cfg(feature = "debug-vm")]
        {
            debug_assert!($cond);
        }
    };
    ($cond:expr, $($arg:tt)*) => {
        #[cfg(feature = "debug-vm")]
        {
            debug_assert!($cond, $($arg)*);
        }
    };
}

