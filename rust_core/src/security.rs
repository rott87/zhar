/// Security Module for ЖАР VM
/// 
/// Provides cryptographic operations and security utilities
use crate::types::ZharValue;
use std::collections::HashMap;
use std::time::{SystemTime, UNIX_EPOCH};

/// Simple hash function implementation (not cryptographically secure)
pub struct SimpleHash;

impl SimpleHash {
    /// Simple hash using a custom algorithm
    pub fn hash_string(input: &str) -> u64 {
        let mut hash: u64 = 14695981039346656037; // FNV offset basis
        
        for byte in input.bytes() {
            hash ^= byte as u64;
            hash = hash.wrapping_mul(1099511628211); // FNV prime
        }
        
        hash
    }
    
    /// Hash with salt
    pub fn hash_with_salt(input: &str, salt: &str) -> u64 {
        let salted = format!("{}{}", salt, input);
        Self::hash_string(&salted)
    }
    
    /// Generate simple hash with hex output
    pub fn hash_hex(input: &str) -> String {
        let hash = Self::hash_string(input);
        format!("{:016x}", hash)
    }
}

/// Password hashing utilities (simplified implementation)
pub struct PasswordHash;

impl PasswordHash {
    /// Generate salt for password hashing
    pub fn generate_salt() -> String {
        let timestamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_nanos();
        
        format!("{:032x}", timestamp)
    }
    
    /// Hash password with salt (simplified implementation)
    pub fn hash_password(password: &str, salt: Option<&str>) -> (String, String) {
        let salt = salt.map(|s| s.to_string()).unwrap_or_else(Self::generate_salt);
        
        // Multiple rounds of hashing for better security
        let mut hash = password.to_string();
        for i in 0..1000 {
            hash = SimpleHash::hash_hex(&format!("{}{}{}", salt, hash, i));
        }
        
        (hash, salt)
    }
    
    /// Verify password against hash
    pub fn verify_password(password: &str, hash: &str, salt: &str) -> bool {
        let (computed_hash, _) = Self::hash_password(password, Some(salt));
        computed_hash == hash
    }
}

/// Basic encryption/decryption (NOT cryptographically secure - for educational purposes)
pub struct SimpleCrypto;

impl SimpleCrypto {
    /// Simple XOR cipher encryption
    pub fn encrypt_xor(plaintext: &str, key: &str) -> Vec<u8> {
        if key.is_empty() {
            return plaintext.bytes().collect();
        }
        
        plaintext
            .bytes()
            .enumerate()
            .map(|(i, byte)| byte ^ key.bytes().nth(i % key.len()).unwrap_or(0))
            .collect()
    }
    
    /// Simple XOR cipher decryption
    pub fn decrypt_xor(ciphertext: &[u8], key: &str) -> String {
        if key.is_empty() {
            return String::from_utf8_lossy(ciphertext).to_string();
        }
        
        let decrypted: Vec<u8> = ciphertext
            .iter()
            .enumerate()
            .map(|(i, &byte)| byte ^ key.bytes().nth(i % key.len()).unwrap_or(0))
            .collect();
        
        String::from_utf8_lossy(&decrypted).to_string()
    }
    
    /// Caesar cipher encryption
    pub fn encrypt_caesar(plaintext: &str, shift: u8) -> String {
        plaintext
            .chars()
            .map(|c| {
                if c.is_ascii_alphabetic() {
                    let base = if c.is_ascii_lowercase() { b'a' } else { b'A' };
                    let shifted = ((c as u8 - base + shift) % 26) + base;
                    shifted as char
                } else {
                    c
                }
            })
            .collect()
    }
    
    /// Caesar cipher decryption
    pub fn decrypt_caesar(ciphertext: &str, shift: u8) -> String {
        Self::encrypt_caesar(ciphertext, 26 - (shift % 26))
    }
    
    /// Base64-like encoding (simplified)
    pub fn encode_base64_simple(input: &[u8]) -> String {
        const CHARS: &[u8] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
        
        let mut result = String::new();
        let mut i = 0;
        
        while i < input.len() {
            let b1 = input[i];
            let b2 = if i + 1 < input.len() { input[i + 1] } else { 0 };
            let b3 = if i + 2 < input.len() { input[i + 2] } else { 0 };
            
            let concat = ((b1 as u32) << 16) | ((b2 as u32) << 8) | (b3 as u32);
            
            result.push(CHARS[((concat >> 18) & 63) as usize] as char);
            result.push(CHARS[((concat >> 12) & 63) as usize] as char);
            result.push(if i + 1 < input.len() { CHARS[((concat >> 6) & 63) as usize] as char } else { '=' });
            result.push(if i + 2 < input.len() { CHARS[(concat & 63) as usize] as char } else { '=' });
            
            i += 3;
        }
        
        result
    }
    
    /// Generate random-like data (not cryptographically secure)
    pub fn generate_random_bytes(count: usize) -> Vec<u8> {
        let mut bytes = Vec::with_capacity(count);
        let mut seed = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_nanos() as u64;
        
        for _ in 0..count {
            seed = seed.wrapping_mul(1103515245).wrapping_add(12345);
            bytes.push((seed >> 32) as u8);
        }
        
        bytes
    }
}

/// Token management for authentication
pub struct TokenManager {
    tokens: HashMap<String, TokenInfo>,
    secret_key: String,
}

/// Token information
#[derive(Debug, Clone)]
pub struct TokenInfo {
    pub user_id: String,
    pub issued_at: u64,
    pub expires_at: u64,
    pub permissions: Vec<String>,
}

impl TokenManager {
    pub fn new(secret_key: &str) -> Self {
        Self {
            tokens: HashMap::new(),
            secret_key: secret_key.to_string(),
        }
    }
    
    /// Generate a new token
    pub fn generate_token(&mut self, user_id: &str, permissions: Vec<String>, expires_in_seconds: u64) -> String {
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_secs();
        
        let token_data = format!("{}:{}:{}", user_id, now, expires_in_seconds);
        let signature = SimpleHash::hash_with_salt(&token_data, &self.secret_key);
        let token = format!("{}.{:016x}", token_data, signature);
        
        let token_info = TokenInfo {
            user_id: user_id.to_string(),
            issued_at: now,
            expires_at: now + expires_in_seconds,
            permissions,
        };
        
        self.tokens.insert(token.clone(), token_info);
        token
    }
    
    /// Verify and get token information
    pub fn verify_token(&self, token: &str) -> Option<&TokenInfo> {
        if let Some((data, signature_str)) = token.split_once('.') {
            if let Ok(signature) = u64::from_str_radix(signature_str, 16) {
                let expected_signature = SimpleHash::hash_with_salt(data, &self.secret_key);
                
                if signature == expected_signature {
                    if let Some(token_info) = self.tokens.get(token) {
                        let now = SystemTime::now()
                            .duration_since(UNIX_EPOCH)
                            .unwrap_or_default()
                            .as_secs();
                        
                        if now <= token_info.expires_at {
                            return Some(token_info);
                        }
                    }
                }
            }
        }
        
        None
    }
    
    /// Revoke a token
    pub fn revoke_token(&mut self, token: &str) -> bool {
        self.tokens.remove(token).is_some()
    }
    
    /// Clean up expired tokens
    pub fn cleanup_expired(&mut self) {
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_secs();
        
        self.tokens.retain(|_, info| now <= info.expires_at);
    }
    
    /// Get active token count
    pub fn active_token_count(&self) -> usize {
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_secs();
        
        self.tokens
            .values()
            .filter(|info| now <= info.expires_at)
            .count()
    }
}

/// Input validation and sanitization
pub struct InputValidator;

impl InputValidator {
    /// Validate string length
    pub fn validate_length(input: &str, min: usize, max: usize) -> bool {
        let len = input.len();
        len >= min && len <= max
    }
    
    /// Check if string contains only alphanumeric characters
    pub fn is_alphanumeric(input: &str) -> bool {
        input.chars().all(|c| c.is_ascii_alphanumeric())
    }
    
    /// Check if string is a valid email format (simplified)
    pub fn is_email(input: &str) -> bool {
        input.contains('@') && 
        input.split('@').count() == 2 &&
        !input.starts_with('@') &&
        !input.ends_with('@')
    }
    
    /// Sanitize HTML-like content (basic)
    pub fn sanitize_html(input: &str) -> String {
        input
            .replace('<', "&lt;")
            .replace('>', "&gt;")
            .replace('&', "&amp;")
            .replace('"', "&quot;")
            .replace('\'', "&#x27;")
    }
    
    /// Remove potentially dangerous characters
    pub fn sanitize_filename(input: &str) -> String {
        input
            .chars()
            .filter(|&c| c.is_ascii_alphanumeric() || c == '.' || c == '_' || c == '-')
            .collect()
    }
    
    /// Validate and sanitize SQL-like input (basic protection)
    pub fn sanitize_sql(input: &str) -> String {
        input
            .replace('\'', "''")
            .replace(';', "")
            .replace("--", "")
            .replace("/*", "")
            .replace("*/", "")
    }
}

/// Permission and role management
pub struct PermissionManager {
    roles: HashMap<String, Vec<String>>,
    user_roles: HashMap<String, Vec<String>>,
}

impl PermissionManager {
    pub fn new() -> Self {
        Self {
            roles: HashMap::new(),
            user_roles: HashMap::new(),
        }
    }
    
    /// Define a role with permissions
    pub fn define_role(&mut self, role: &str, permissions: Vec<String>) {
        self.roles.insert(role.to_string(), permissions);
    }
    
    /// Assign role to user
    pub fn assign_role(&mut self, user_id: &str, role: &str) {
        self.user_roles
            .entry(user_id.to_string())
            .or_insert_with(Vec::new)
            .push(role.to_string());
    }
    
    /// Check if user has permission
    pub fn has_permission(&self, user_id: &str, permission: &str) -> bool {
        if let Some(user_roles) = self.user_roles.get(user_id) {
            for role in user_roles {
                if let Some(role_permissions) = self.roles.get(role) {
                    if role_permissions.contains(&permission.to_string()) ||
                       role_permissions.contains(&"*".to_string()) {
                        return true;
                    }
                }
            }
        }
        false
    }
    
    /// Get all permissions for user
    pub fn get_user_permissions(&self, user_id: &str) -> Vec<String> {
        let mut permissions = Vec::new();
        
        if let Some(user_roles) = self.user_roles.get(user_id) {
            for role in user_roles {
                if let Some(role_permissions) = self.roles.get(role) {
                    permissions.extend(role_permissions.clone());
                }
            }
        }
        
        permissions.sort();
        permissions.dedup();
        permissions
    }
}

/// Security utilities for ZharValue integration
pub struct SecurityUtils;

impl SecurityUtils {
    /// Hash a ZharValue
    pub fn hash_zhar_value(value: &ZharValue) -> ZharValue {
        let string_repr = format!("{:?}", value);
        let hash = SimpleHash::hash_hex(&string_repr);
        ZharValue::String(hash)
    }
    
    /// Encrypt ZharValue to string
    pub fn encrypt_zhar_value(value: &ZharValue, key: &str) -> ZharValue {
        let json_str = format!("{:?}", value);
        let encrypted = SimpleCrypto::encrypt_xor(&json_str, key);
        let encoded = SimpleCrypto::encode_base64_simple(&encrypted);
        ZharValue::String(encoded)
    }
    
    /// Create security context for operations
    pub fn create_security_context(user_id: &str, permissions: Vec<String>) -> ZharValue {
        let mut context = HashMap::new();
        
        context.insert("user_id".to_string(), ZharValue::String(user_id.to_string()));
        context.insert("timestamp".to_string(), ZharValue::Int(
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap_or_default()
                .as_secs() as i64
        ));
        
        let perm_values: Vec<ZharValue> = permissions
            .into_iter()
            .map(ZharValue::String)
            .collect();
        context.insert("permissions".to_string(), ZharValue::List(perm_values));
        
        ZharValue::Dict(context)
    }
    
    /// Validate security context
    pub fn validate_security_context(context: &ZharValue, required_permission: &str) -> bool {
        if let ZharValue::Dict(dict) = context {
            if let Some(ZharValue::List(permissions)) = dict.get("permissions") {
                return permissions.iter().any(|perm| {
                    if let ZharValue::String(p) = perm {
                        p == required_permission || p == "*"
                    } else {
                        false
                    }
                });
            }
        }
        false
    }
}

impl Default for PermissionManager {
    fn default() -> Self {
        Self::new()
    }
}

/// Security configuration
pub struct SecurityConfig {
    pub max_password_length: usize,
    pub min_password_length: usize,
    pub token_expiry_seconds: u64,
    pub max_login_attempts: usize,
    pub rate_limit_requests: usize,
    pub rate_limit_window_seconds: u64,
}

impl Default for SecurityConfig {
    fn default() -> Self {
        Self {
            max_password_length: 128,
            min_password_length: 8,
            token_expiry_seconds: 3600, // 1 hour
            max_login_attempts: 5,
            rate_limit_requests: 100,
            rate_limit_window_seconds: 60, // 1 minute
        }
    }
}