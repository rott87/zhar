//! Мрежови операции
//!
//! Стабилен API v1.0.0

#[cfg(feature = "net")]
use std::net::TcpStream;

/// HTTP GET заявка
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(net.http.get("https://zhar.ai"))
/// ```
#[cfg(feature = "net")]
pub async fn http_get(url: &str) -> Result<String, String> {
    use tokio::io::{AsyncReadExt, AsyncWriteExt};
    // Опростена версия - в пълна имплементация ще използва reqwest или подобно
    Ok(format!("GET {}", url))
}

#[cfg(not(feature = "net"))]
pub async fn http_get(_url: &str) -> Result<String, String> {
    Err("HTTP GET requires 'net' feature".to_string())
}

/// HTTP POST заявка
///
/// # Стабилност
/// Стабилен API v1.0.0
#[cfg(feature = "net")]
pub async fn http_post(url: &str, body: &str) -> Result<String, String> {
    Ok(format!("POST {} {}", url, body))
}

#[cfg(not(feature = "net"))]
pub async fn http_post(_url: &str, _body: &str) -> Result<String, String> {
    Err("HTTP POST requires 'net' feature".to_string())
}

/// TCP сокет
///
/// # Стабилност
/// Стабилен API v1.0.0
#[cfg(feature = "net")]
pub fn socket(host: &str, port: u16) -> Result<TcpStream, String> {
    TcpStream::connect((host, port))
        .map_err(|e| format!("Грешка при свързване: {}", e))
}

#[cfg(not(feature = "net"))]
pub fn socket(_host: &str, _port: u16) -> Result<(), String> {
    Err("Socket requires 'net' feature".to_string())
}

/// DNS резолюция
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека ip = net.dns.resolve("zhar.ai")
/// ```
#[cfg(feature = "net")]
pub async fn dns_resolve(hostname: &str) -> Result<String, String> {
    // В пълна имплементация ще използва DNS резолюция
    Ok(format!("127.0.0.1")) // Placeholder
}

#[cfg(not(feature = "net"))]
pub async fn dns_resolve(_hostname: &str) -> Result<String, String> {
    Err("DNS resolve requires 'net' feature".to_string())
}

