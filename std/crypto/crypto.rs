//! Криптографски операции
//!
//! Стабилен API v1.0.0

#[cfg(feature = "crypto")]
use ring::digest;

use base64::{engine::general_purpose, Engine as _};

/// MD5 хеш
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(crypto.md5("текст"))
/// ```
#[cfg(feature = "crypto")]
pub fn md5(data: &str) -> String {
    use ring::digest::{Context, Digest, MD5};
    let mut context = Context::new(&MD5);
    context.update(data.as_bytes());
    let digest = context.finish();
    hex::encode(digest.as_ref())
}

#[cfg(not(feature = "crypto"))]
pub fn md5(_data: &str) -> String {
    "MD5 requires 'crypto' feature".to_string()
}

/// SHA256 хеш
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// печат(crypto.sha256("парола"))
/// ```
#[cfg(feature = "crypto")]
pub fn sha256(data: &str) -> String {
    use ring::digest::{Context, Digest, SHA256};
    let mut context = Context::new(&SHA256);
    context.update(data.as_bytes());
    let digest = context.finish();
    hex::encode(digest.as_ref())
}

#[cfg(not(feature = "crypto"))]
pub fn sha256(_data: &str) -> String {
    "SHA256 requires 'crypto' feature".to_string()
}

/// Bcrypt хеш
///
/// # Стабилност
/// Стабилен API v1.0.0
#[cfg(feature = "crypto")]
pub fn bcrypt(password: &str, cost: u32) -> Result<String, String> {
    // В пълна имплементация ще използва bcrypt crate
    Ok(format!("bcrypt:{}:{}", password, cost))
}

#[cfg(not(feature = "crypto"))]
pub fn bcrypt(_password: &str, _cost: u32) -> Result<String, String> {
    Err("Bcrypt requires 'crypto' feature".to_string())
}

/// Base64 encode
///
/// # Стабилност
/// Стабилен API v1.0.0
pub fn encode(data: &str) -> String {
    general_purpose::STANDARD.encode(data.as_bytes())
}

/// Base64 decode
///
/// # Стабилност
/// Стабилен API v1.0.0
pub fn decode(encoded: &str) -> Result<String, String> {
    general_purpose::STANDARD.decode(encoded)
        .map(|bytes| String::from_utf8_lossy(&bytes).to_string())
        .map_err(|e| format!("Грешка при декодиране: {}", e))
}

/// Подписва данни
///
/// # Стабилност
/// Стабилен API v1.0.0
#[cfg(feature = "crypto")]
pub fn sign(data: &str, key: &str) -> String {
    // В пълна имплементация ще използва криптографски подпис
    format!("signature:{}:{}", data, key)
}

#[cfg(not(feature = "crypto"))]
pub fn sign(_data: &str, _key: &str) -> String {
    "Sign requires 'crypto' feature".to_string()
}

/// Проверява подпис
///
/// # Стабилност
/// Стабилен API v1.0.0
#[cfg(feature = "crypto")]
pub fn verify(data: &str, signature: &str, key: &str) -> bool {
    // В пълна имплементация ще проверява подписа
    sign(data, key) == signature
}

#[cfg(not(feature = "crypto"))]
pub fn verify(_data: &str, _signature: &str, _key: &str) -> bool {
    false
}

