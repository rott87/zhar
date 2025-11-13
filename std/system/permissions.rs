//! Permissions система за сигурност и капсулиране
//!
//! Стабилен API v1.0.0

use std::collections::HashSet;
use std::sync::{Arc, RwLock};

/// Режим на изпълнение
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ExecutionMode {
    /// Safe режим - само безопасни операции
    Safe,
    /// Trusted режим - всички операции са разрешени
    Trusted,
    /// Sandbox режим - ограничени разрешения
    Sandbox,
}

/// Разрешение за операция
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Permission {
    /// Достъп до памет
    Памет,
    /// Изпълнение на команди
    Изпълнение,
    /// Записване на файлове
    Записване,
    /// Четене на файлове
    Четене,
    /// Мрежови операции
    Мрежа,
    /// Системни операции
    Система,
    /// Криптографски операции
    Криптография,
}

impl Permission {
    /// Връща име на разрешението като низ
    pub fn име(&self) -> &'static str {
        match self {
            Permission::Памет => "памет",
            Permission::Изпълнение => "изпълнение",
            Permission::Записване => "записване",
            Permission::Четене => "четене",
            Permission::Мрежа => "мрежа",
            Permission::Система => "система",
            Permission::Криптография => "криптография",
        }
    }
    
    /// Създава Permission от низ
    pub fn от_низ(име: &str) -> Option<Self> {
        match име {
            "памет" => Some(Permission::Памет),
            "изпълнение" => Some(Permission::Изпълнение),
            "записване" => Some(Permission::Записване),
            "четене" => Some(Permission::Четене),
            "мрежа" => Some(Permission::Мрежа),
            "система" => Some(Permission::Система),
            "криптография" => Some(Permission::Криптография),
            _ => None,
        }
    }
}

/// Контекст за разрешения
#[derive(Debug, Clone)]
pub struct PermissionsContext {
    mode: ExecutionMode,
    allowed: HashSet<Permission>,
    denied: HashSet<Permission>,
}

impl PermissionsContext {
    /// Създава нов контекст с режим
    pub fn нов(mode: ExecutionMode) -> Self {
        let mut allowed = HashSet::new();
        
        match mode {
            ExecutionMode::Trusted => {
                // Trusted режим - всички разрешения
                allowed.insert(Permission::Памет);
                allowed.insert(Permission::Изпълнение);
                allowed.insert(Permission::Записване);
                allowed.insert(Permission::Четене);
                allowed.insert(Permission::Мрежа);
                allowed.insert(Permission::Система);
                allowed.insert(Permission::Криптография);
            }
            ExecutionMode::Safe => {
                // Safe режим - само безопасни операции
                allowed.insert(Permission::Четене);
            }
            ExecutionMode::Sandbox => {
                // Sandbox режим - ограничени разрешения
                allowed.insert(Permission::Четене);
                allowed.insert(Permission::Памет);
            }
        }
        
        Self {
            mode,
            allowed,
            denied: HashSet::new(),
        }
    }
    
    /// Проверява дали има разрешение
    pub fn има_разрешение(&self, permission: Permission) -> bool {
        if self.denied.contains(&permission) {
            return false;
        }
        
        match self.mode {
            ExecutionMode::Trusted => true,
            ExecutionMode::Safe => {
                // Safe режим - само безопасни операции
                matches!(permission, Permission::Четене)
            }
            ExecutionMode::Sandbox => {
                self.allowed.contains(&permission)
            }
        }
    }
    
    /// Проверява дали има разрешение по име
    pub fn има_разрешение_име(&self, име: &str) -> bool {
        if let Some(permission) = Permission::от_низ(име) {
            self.има_разрешение(permission)
        } else {
            false
        }
    }
    
    /// Добавя разрешение
    pub fn добави_разрешение(&mut self, permission: Permission) {
        self.allowed.insert(permission);
        self.denied.remove(&permission);
    }
    
    /// Премахва разрешение
    pub fn премахни_разрешение(&mut self, permission: Permission) {
        self.allowed.remove(&permission);
        self.denied.insert(permission);
    }
    
    /// Връща режима
    pub fn режим(&self) -> ExecutionMode {
        self.mode
    }
}

/// Глобален контекст за разрешения
pub struct GlobalPermissions {
    context: Arc<RwLock<PermissionsContext>>,
}

impl GlobalPermissions {
    /// Създава нов глобален контекст
    pub fn нов(mode: ExecutionMode) -> Self {
        Self {
            context: Arc::new(RwLock::new(PermissionsContext::нов(mode))),
        }
    }
    
    /// Проверява дали има разрешение
    pub fn има_разрешение(&self, permission: Permission) -> bool {
        self.context.read().unwrap().има_разрешение(permission)
    }
    
    /// Проверява дали има разрешение по име
    pub fn има_разрешение_име(&self, име: &str) -> bool {
        self.context.read().unwrap().има_разрешение_име(име)
    }
    
    /// Добавя разрешение
    pub fn добави_разрешение(&self, permission: Permission) {
        self.context.write().unwrap().добави_разрешение(permission);
    }
    
    /// Премахва разрешение
    pub fn премахни_разрешение(&self, permission: Permission) {
        self.context.write().unwrap().премахни_разрешение(permission);
    }
    
    /// Връща режима
    pub fn режим(&self) -> ExecutionMode {
        self.context.read().unwrap().режим()
    }
}

/// Проверява дали има разрешение (публична функция)
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// ако system.има_разрешение("памет") {
///     печат("Има разрешение за достъп до памет")
/// }
/// ```
pub fn има_разрешение(_име: &str) -> bool {
    // В production това ще използва глобален контекст
    // За сега връщаме false за безопасност
    false
}

/// Проверява дали режимът е safe
///
/// # Стабилност
/// Стабилен API v1.0.0
pub fn е_safe_режим() -> bool {
    // В production това ще проверява глобален контекст
    false
}

/// Проверява дали режимът е trusted
///
/// # Стабилност
/// Стабилен API v1.0.0
pub fn е_trusted_режим() -> bool {
    // В production това ще проверява глобален контекст
    false
}

