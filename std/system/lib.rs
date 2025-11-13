//! System - Системни
//!
//! Съдържа:
//! - Управление на процеси
//! - Многопоточност
//! - Променливи на средата
//! - Аргументи от командния ред
//! - Permissions и сигурност

/// Системни операции
pub mod system;

/// Permissions система
pub mod permissions;

/// Безопасност и sandbox функции
#[path = "безопасност.rs"]
pub mod безопасност;

// Реекспортиране
pub use system::*;
pub use permissions::*;
pub use безопасност::*;

