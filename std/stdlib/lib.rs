//! ЖАР Standard Library
//!
//! Главен модул който реекспортира всички слоеве на стандартната библиотека.
//!
//! Поддържа версиониран ABI за независима компилация

pub mod abi;

/// Фундамент - типове, грешки, време, низове
pub mod core;

/// Вход/Изход - файлове, потоци, буфери, мрежа
pub mod io;

/// Математика - аритметика, вектори, статистика
pub mod math;

/// Мрежа - TCP/UDP/HTTP, DNS, сокети
pub mod net;

/// Текст - Unicode, шаблони, regex, формат
pub mod text;

/// Криптография - хешове, криптография
pub mod crypto;

/// Данни - колекции, масиви, множества, речници
pub mod data;

/// Системни - OS достъп, процеси, нишки
pub mod system;

/// Асинхронност - актьори, канали, таймери
pub mod r#async;

/// Сериализация - JSON/TOML/YAML
pub mod json;

/// Файлова система - пътища, директории
pub mod fs;

/// Машинно обучение - ML, inference
pub mod ai;

// Реекспортиране на основните типове и функции
pub use abi::*;

pub use zhar_std_core;
pub use zhar_std_io;
pub use zhar_std_math;
pub use zhar_std_net;
pub use zhar_std_text;
pub use zhar_std_crypto;
pub use zhar_std_data;
pub use zhar_std_system;
pub use zhar_std_async as r#async;
pub use zhar_std_json;
pub use zhar_std_fs;
pub use zhar_std_ai;

