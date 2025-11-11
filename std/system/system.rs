//! Системни операции
//!
//! Стабилен API v1.0.0

use std::env;
use std::time::{SystemTime, UNIX_EPOCH};

/// Връща променлива на средата
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(system.env("PATH"))
/// ```
pub fn env(key: &str) -> Option<String> {
    env::var(key).ok()
}

/// Връща информация за операционната система
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(system.os())
/// ```
pub fn os() -> String {
    format!("{}", std::env::consts::OS)
}

/// Изпълнява команда
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(system.exec("ls"))
/// ```
pub fn exec(command: &str) -> Result<String, String> {
    use std::process::Command;
    let output = Command::new("sh")
        .arg("-c")
        .arg(command)
        .output()
        .map_err(|e| format!("Грешка при изпълнение: {}", e))?;
    
    if output.status.success() {
        Ok(String::from_utf8_lossy(&output.stdout).to_string())
    } else {
        Err(String::from_utf8_lossy(&output.stderr).to_string())
    }
}

/// Връща използваната памет
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(system.памет())
/// ```
pub fn памет() -> u64 {
    // Опростена версия - в пълна имплементация ще използва системни API
    0
}

/// Връща използването на CPU
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(system.cpu())
/// ```
pub fn cpu() -> f64 {
    // Опростена версия - в пълна имплементация ще използва системни API
    0.0
}

/// Връща текущото време
///
/// # Стабилност
/// Стабилен API v1.0.0
pub fn време() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_secs()
}

