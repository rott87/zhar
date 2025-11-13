//! Sandbox система за сигурност и капсулиране
//!
//! Изолира опасни функции и поддържа capability-based imports.
//! По подразбиране е в строг sandbox режим (без файлов достъп/мрежа).
//! Capabilities се подават експлицитно.

use std::collections::{HashMap, HashSet};

/// Режим на изпълнение
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ExecutionMode {
    /// Safe режим - само безопасни операции
    Safe,
    /// Trusted режим - всички операции са разрешени
    Trusted,
    /// Sandbox режим - ограничени разрешения (по подразбиране)
    Sandbox,
}

impl Default for ExecutionMode {
    fn default() -> Self {
        ExecutionMode::Sandbox
    }
}

/// Разрешение за операция (capability)
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Permission {
    /// Памет
    Памет,
    /// Изпълнение
    Изпълнение,
    /// Записване
    Записване,
    /// Четене
    Четене,
    /// Мрежа
    Мрежа,
    /// Система
    Система,
    /// Криптография
    Криптография,
    /// Импорт - Capability за импортиране на модули
    Импорт,
}

impl Permission {
    /// Парсира permission от низ
    pub fn from_str(s: &str) -> Option<Self> {
        match s.to_lowercase().as_str() {
            "памет" | "memory" => Some(Permission::Памет),
            "изпълнение" | "execution" => Some(Permission::Изпълнение),
            "записване" | "write" => Some(Permission::Записване),
            "четене" | "read" => Some(Permission::Четене),
            "мрежа" | "network" => Some(Permission::Мрежа),
            "система" | "system" => Some(Permission::Система),
            "криптография" | "crypto" => Some(Permission::Криптография),
            "импорт" | "import" => Some(Permission::Импорт),
            _ => None,
        }
    }
}

/// Контекст за разрешения (capabilities)
pub struct PermissionsContext {
    mode: ExecutionMode,
    allowed: HashSet<Permission>,
    denied: HashSet<Permission>,
    #[allow(dead_code)]
    explicit_capabilities: Vec<Permission>,
}

impl PermissionsContext {
    /// Създава нов контекст
    pub fn new(mode: ExecutionMode, explicit_capabilities: Option<Vec<Permission>>) -> Self {
        let mut allowed = HashSet::new();
        let denied = HashSet::new();
        let explicit_caps = explicit_capabilities.unwrap_or_default();

        // Инициализация според режима
        match mode {
            ExecutionMode::Trusted => {
                // Trusted режим - всички разрешения
                allowed.extend([
                    Permission::Памет,
                    Permission::Изпълнение,
                    Permission::Записване,
                    Permission::Четене,
                    Permission::Мрежа,
                    Permission::Система,
                    Permission::Криптография,
                    Permission::Импорт,
                ]);
            }
            ExecutionMode::Safe => {
                // Safe режим - само безопасни операции (без файлове/мрежа)
                allowed.insert(Permission::Памет);
            }
            ExecutionMode::Sandbox => {
                // Sandbox режим - по подразбиране БЕЗ файлов достъп/мрежа
                // Само памет и основни операции
                allowed.insert(Permission::Памет);
            }
        }

        // Добави експлицитни capabilities
        for cap in &explicit_caps {
            allowed.insert(*cap);
        }

        Self {
            mode,
            allowed,
            denied,
            explicit_capabilities: explicit_caps,
        }
    }

    /// Проверява дали има разрешение
    pub fn has_permission(&self, permission: Permission) -> bool {
        if self.denied.contains(&permission) {
            return false;
        }

        if self.mode == ExecutionMode::Trusted {
            return true;
        }

        if self.mode == ExecutionMode::Safe {
            return permission == Permission::Памет;
        }

        // Sandbox режим
        self.allowed.contains(&permission)
    }

    /// Добавя разрешение
    pub fn add_permission(&mut self, permission: Permission) {
        self.allowed.insert(permission);
        self.denied.remove(&permission);
    }

    /// Премахва разрешение
    pub fn remove_permission(&mut self, permission: Permission) {
        self.allowed.remove(&permission);
        self.denied.insert(permission);
    }
}

/// Мениджър за sandbox режим - строг gate за VM init
pub struct SandboxManager {
    context: PermissionsContext,
    dangerous_functions: HashMap<String, Permission>,
    module_capabilities: HashMap<String, Vec<Permission>>,
}

impl SandboxManager {
    /// Създава нов sandbox мениджър
    pub fn new(mode: ExecutionMode, explicit_capabilities: Option<Vec<Permission>>) -> Self {
        let context = PermissionsContext::new(mode, explicit_capabilities);

        let mut dangerous_functions = HashMap::new();
        // System operations
        dangerous_functions.insert("system.exec".to_string(), Permission::Изпълнение);
        dangerous_functions.insert("system.изпълни".to_string(), Permission::Изпълнение);
        dangerous_functions.insert("os.system".to_string(), Permission::Система);
        dangerous_functions.insert("os.exec".to_string(), Permission::Система);
        dangerous_functions.insert("subprocess".to_string(), Permission::Система);
        // File operations
        dangerous_functions.insert("fs.write".to_string(), Permission::Записване);
        dangerous_functions.insert("fs.запиши".to_string(), Permission::Записване);
        dangerous_functions.insert("fs.запиши_файл".to_string(), Permission::Записване);
        dangerous_functions.insert("fs.read".to_string(), Permission::Четене);
        dangerous_functions.insert("fs.прочети".to_string(), Permission::Четене);
        dangerous_functions.insert("io.запиши_файл".to_string(), Permission::Записване);
        dangerous_functions.insert("io.прочети_файл".to_string(), Permission::Четене);
        dangerous_functions.insert("open".to_string(), Permission::Четене);
        // Network operations
        dangerous_functions.insert("net.http_get".to_string(), Permission::Мрежа);
        dangerous_functions.insert("net.http_post".to_string(), Permission::Мрежа);
        dangerous_functions.insert("net.socket".to_string(), Permission::Мрежа);
        dangerous_functions.insert("urllib".to_string(), Permission::Мрежа);
        dangerous_functions.insert("requests".to_string(), Permission::Мрежа);
        dangerous_functions.insert("socket".to_string(), Permission::Мрежа);
        // Crypto operations
        dangerous_functions.insert("crypto.sign".to_string(), Permission::Криптография);
        dangerous_functions.insert("crypto.verify".to_string(), Permission::Криптография);
        // Import operations
        dangerous_functions.insert("импортирай".to_string(), Permission::Импорт);
        dangerous_functions.insert("__import__".to_string(), Permission::Импорт);

        let mut module_capabilities = HashMap::new();
        module_capabilities.insert("os".to_string(), vec![Permission::Система]);
        module_capabilities.insert("sys".to_string(), vec![Permission::Система]);
        module_capabilities.insert("subprocess".to_string(), vec![Permission::Система]);
        module_capabilities.insert("socket".to_string(), vec![Permission::Мрежа]);
        module_capabilities.insert("urllib".to_string(), vec![Permission::Мрежа]);
        module_capabilities.insert("requests".to_string(), vec![Permission::Мрежа]);
        module_capabilities.insert("http".to_string(), vec![Permission::Мрежа]);
        module_capabilities.insert("crypto".to_string(), vec![Permission::Криптография]);
        module_capabilities.insert("hashlib".to_string(), vec![Permission::Криптография]);

        Self {
            context,
            dangerous_functions,
            module_capabilities,
        }
    }

    /// Проверява дали функцията е разрешена (строга проверка)
    pub fn check_function(&self, function_name: &str) -> bool {
        if let Some(permission) = self.dangerous_functions.get(function_name) {
            if !self.context.has_permission(*permission) {
                return false;
            }
        }
        true // Неопасни функции са винаги разрешени
    }

    /// Проверява дали модулът може да бъде импортиран (capability-based)
    pub fn check_import(&self, module_name: &str) -> bool {
        // Проверка за capability за импортиране
        if !self.context.has_permission(Permission::Импорт) {
            return false;
        }

        // Проверка за специфични модулни capabilities
        if let Some(required_caps) = self.module_capabilities.get(module_name) {
            for cap in required_caps {
                if !self.context.has_permission(*cap) {
                    return false;
                }
            }
        }

        true
    }

    /// Проверява дали има разрешение
    pub fn check_permission(&self, permission_name: &str) -> bool {
        if let Some(permission) = Permission::from_str(permission_name) {
            self.context.has_permission(permission)
        } else {
            false
        }
    }

    /// Добавя разрешение
    pub fn add_permission(&mut self, permission_name: &str) {
        if let Some(permission) = Permission::from_str(permission_name) {
            self.context.add_permission(permission);
        }
    }

    /// Премахва разрешение
    pub fn remove_permission(&mut self, permission_name: &str) {
        if let Some(permission) = Permission::from_str(permission_name) {
            self.context.remove_permission(permission);
        }
    }

    /// Връща текущия режим
    pub fn mode(&self) -> ExecutionMode {
        self.context.mode
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_sandbox_default_mode() {
        let manager = SandboxManager::new(ExecutionMode::Sandbox, None);
        assert_eq!(manager.mode(), ExecutionMode::Sandbox);
        assert!(!manager.check_import("os")); // Няма capability за импорт
    }

    #[test]
    fn test_sandbox_with_capabilities() {
        let caps = vec![Permission::Импорт, Permission::Четене];
        let manager = SandboxManager::new(ExecutionMode::Sandbox, Some(caps));
        assert!(manager.check_import("math")); // Math не изисква специфични capabilities
        assert!(!manager.check_import("os")); // OS изисква Система capability
    }

    #[test]
    fn test_trusted_mode() {
        let manager = SandboxManager::new(ExecutionMode::Trusted, None);
        assert!(manager.check_import("os"));
        assert!(manager.check_import("socket"));
        assert!(manager.check_function("system.exec"));
    }
}

