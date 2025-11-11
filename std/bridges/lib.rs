//! Bridges - Интеграция с външни езици
//!
//! Съдържа:
//! - Python bridge - Импорт на NumPy, pandas
//! - C/Rust bridge - Директен достъп до OS ниво
//! - WASM bridge - Работа в браузър или sandbox (планирано)

/// Python bridge
pub mod python;

/// C/Rust bridge (native)
pub mod native;

/// WASM bridge (планирано)
pub mod wasm;

// Реекспортиране
pub use python::*;
pub use native::*;
pub use wasm::*;

