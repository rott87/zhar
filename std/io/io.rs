//! Вход/Изход операции
//!
//! Стабилен API v1.0.0

use std::fs;
use std::io::{self, Read, Write};

/// Прочита файл и връща съдържанието
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(io.прочети_файл("test.txt"))
/// ```
pub fn прочети_файл(path: &str) -> Result<String, String> {
    fs::read_to_string(path).map_err(|e| format!("Грешка при четене: {}", e))
}

/// Записва данни във файл
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// io.запиши_файл("test.txt", "Здравей, свят!")
/// ```
pub fn запиши_файл(path: &str, content: &str) -> Result<(), String> {
    fs::write(path, content).map_err(|e| format!("Грешка при запис: {}", e))
}

/// Чете вход от конзолата
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека име = io.вход()
/// ```
pub fn вход() -> Result<String, String> {
    let mut buffer = String::new();
    io::stdin()
        .read_line(&mut buffer)
        .map_err(|e| format!("Грешка при четене: {}", e))?;
    Ok(buffer.trim().to_string())
}

/// Извежда данни на конзолата
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// io.изход("Здравей, свят!")
/// ```
pub fn изход(text: &str) {
    println!("{}", text);
}

