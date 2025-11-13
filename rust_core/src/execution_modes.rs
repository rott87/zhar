//! Режими на изпълнение в ЖАР
//!
//! ЖАР поддържа различни режими на изпълнение за различни use cases:
//! - Безопасен режим - строги проверки, по-бавен, за прототипиране
//! - Производителен режим - агресивни оптимизации, по-малко проверки, по-бърз
//! - Системен режим - почти чист Rust/C++ performance, без GC, RAII/ownership

use crate::error::ZharResult;

/// Режими на изпълнение
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ExecutionMode {
    /// Безопасен режим - строги проверки, по-бавен, за прототипиране
    Safe,
    
    /// Производителен режим - агресивни оптимизации, по-малко проверки, по-бърз
    Performance,
    
    /// Системен режим - почти чист Rust/C++ performance, без GC, RAII/ownership
    System,
}

impl ExecutionMode {
    /// Връща името на режима
    pub fn name(&self) -> &'static str {
        match self {
            ExecutionMode::Safe => "safe",
            ExecutionMode::Performance => "performance",
            ExecutionMode::System => "system",
        }
    }

    /// Връща описание на режима
    pub fn description(&self) -> &'static str {
        match self {
            ExecutionMode::Safe => "Безопасен режим - строги проверки, по-бавен, за прототипиране",
            ExecutionMode::Performance => "Производителен режим - агресивни оптимизации, по-малко проверки, по-бърз",
            ExecutionMode::System => "Системен режим - почти чист Rust/C++ performance, без GC, RAII/ownership",
        }
    }
}

/// Конфигурация за режим на изпълнение
#[derive(Debug, Clone)]
pub struct ExecutionModeConfig {
    pub mode: ExecutionMode,
    
    // Безопасност
    pub strict_type_checks: bool,
    pub bounds_checking: bool,
    pub null_pointer_checks: bool,
    pub overflow_checks: bool,
    
    // Производителност
    pub enable_optimizations: bool,
    pub aggressive_optimizations: bool,
    pub inline_functions: bool,
    pub remove_dead_code: bool,
    
    // Memory management
    pub enable_gc: bool,
    pub use_raii: bool,
    pub use_ownership: bool,
    
    // Debugging
    pub enable_debugging: bool,
    pub enable_profiling: bool,
    pub enable_tracing: bool,
}

impl ExecutionModeConfig {
    /// Създава конфигурация за безопасен режим
    pub fn safe() -> Self {
        Self {
            mode: ExecutionMode::Safe,
            strict_type_checks: true,
            bounds_checking: true,
            null_pointer_checks: true,
            overflow_checks: true,
            enable_optimizations: false,
            aggressive_optimizations: false,
            inline_functions: false,
            remove_dead_code: false,
            enable_gc: true,
            use_raii: false,
            use_ownership: false,
            enable_debugging: true,
            enable_profiling: false,
            enable_tracing: true,
        }
    }

    /// Създава конфигурация за производителен режим
    pub fn performance() -> Self {
        Self {
            mode: ExecutionMode::Performance,
            strict_type_checks: true,
            bounds_checking: false,  // По-малко проверки
            null_pointer_checks: false,
            overflow_checks: false,
            enable_optimizations: true,
            aggressive_optimizations: true,
            inline_functions: true,
            remove_dead_code: true,
            enable_gc: true,
            use_raii: true,
            use_ownership: true,
            enable_debugging: false,
            enable_profiling: true,
            enable_tracing: false,
        }
    }

    /// Създава конфигурация за системен режим
    pub fn system() -> Self {
        Self {
            mode: ExecutionMode::System,
            strict_type_checks: true,
            bounds_checking: false,  // Минимални проверки
            null_pointer_checks: false,
            overflow_checks: false,
            enable_optimizations: true,
            aggressive_optimizations: true,
            inline_functions: true,
            remove_dead_code: true,
            enable_gc: false,  // Без GC
            use_raii: true,  // RAII за управление на паметта
            use_ownership: true,  // Ownership системата
            enable_debugging: false,
            enable_profiling: false,
            enable_tracing: false,
        }
    }

    /// Създава конфигурация от режим
    pub fn from_mode(mode: ExecutionMode) -> Self {
        match mode {
            ExecutionMode::Safe => Self::safe(),
            ExecutionMode::Performance => Self::performance(),
            ExecutionMode::System => Self::system(),
        }
    }
}

impl Default for ExecutionModeConfig {
    fn default() -> Self {
        Self::safe()  // По подразбиране безопасен режим
    }
}

/// Управление на режимите на изпълнение
pub struct ExecutionModeManager {
    current_config: ExecutionModeConfig,
}

impl ExecutionModeManager {
    /// Създава нов manager с режим
    pub fn new(mode: ExecutionMode) -> Self {
        Self {
            current_config: ExecutionModeConfig::from_mode(mode),
        }
    }

    /// Създава manager с конфигурация
    pub fn with_config(config: ExecutionModeConfig) -> Self {
        Self {
            current_config: config,
        }
    }

    /// Връща текущата конфигурация
    pub fn config(&self) -> &ExecutionModeConfig {
        &self.current_config
    }

    /// Променя режима
    pub fn set_mode(&mut self, mode: ExecutionMode) {
        self.current_config = ExecutionModeConfig::from_mode(mode);
    }

    /// Променя конфигурацията
    pub fn set_config(&mut self, config: ExecutionModeConfig) {
        self.current_config = config;
    }

    /// Проверява дали е включена строга проверка на типове
    pub fn strict_type_checks(&self) -> bool {
        self.current_config.strict_type_checks
    }

    /// Проверява дали е включена проверка на граници
    pub fn bounds_checking(&self) -> bool {
        self.current_config.bounds_checking
    }

    /// Проверява дали е включена проверка на null указатели
    pub fn null_pointer_checks(&self) -> bool {
        self.current_config.null_pointer_checks
    }

    /// Проверява дали е включена проверка на overflow
    pub fn overflow_checks(&self) -> bool {
        self.current_config.overflow_checks
    }

    /// Проверява дали са включени оптимизации
    pub fn optimizations_enabled(&self) -> bool {
        self.current_config.enable_optimizations
    }

    /// Проверява дали са включени агресивни оптимизации
    pub fn aggressive_optimizations(&self) -> bool {
        self.current_config.aggressive_optimizations
    }

    /// Проверява дали е включен GC
    pub fn gc_enabled(&self) -> bool {
        self.current_config.enable_gc
    }

    /// Проверява дали се използва RAII
    pub fn use_raii(&self) -> bool {
        self.current_config.use_raii
    }

    /// Проверява дали се използва ownership
    pub fn use_ownership(&self) -> bool {
        self.current_config.use_ownership
    }
}

/// Демонстрация на режимите на изпълнение
pub fn demonstrate_execution_modes() -> ZharResult<()> {
    println!("{}", "=".repeat(60));
    println!("🎯 РЕЖИМИ НА ИЗПЪЛНЕНИЕ - ДЕМОНСТРАЦИЯ");
    println!("{}", "=".repeat(60));
    println!();

    // Безопасен режим
    println!("1️⃣  Безопасен режим:");
    let safe_config = ExecutionModeConfig::safe();
    println!("   Режим: {}", safe_config.mode.name());
    println!("   Описание: {}", safe_config.mode.description());
    println!("   Строги проверки: ✅");
    println!("   Проверка на граници: ✅");
    println!("   Проверка на null указатели: ✅");
    println!("   Проверка на overflow: ✅");
    println!("   Оптимизации: ❌");
    println!("   GC: ✅");
    println!("   RAII: ❌");
    println!("   Ownership: ❌");
    println!();

    // Производителен режим
    println!("2️⃣  Производителен режим:");
    let perf_config = ExecutionModeConfig::performance();
    println!("   Режим: {}", perf_config.mode.name());
    println!("   Описание: {}", perf_config.mode.description());
    println!("   Строги проверки: ✅");
    println!("   Проверка на граници: ❌");
    println!("   Проверка на null указатели: ❌");
    println!("   Проверка на overflow: ❌");
    println!("   Оптимизации: ✅");
    println!("   Агресивни оптимизации: ✅");
    println!("   GC: ✅");
    println!("   RAII: ✅");
    println!("   Ownership: ✅");
    println!();

    // Системен режим
    println!("3️⃣  Системен режим:");
    let system_config = ExecutionModeConfig::system();
    println!("   Режим: {}", system_config.mode.name());
    println!("   Описание: {}", system_config.mode.description());
    println!("   Строги проверки: ✅");
    println!("   Проверка на граници: ❌");
    println!("   Проверка на null указатели: ❌");
    println!("   Проверка на overflow: ❌");
    println!("   Оптимизации: ✅");
    println!("   Агресивни оптимизации: ✅");
    println!("   GC: ❌");
    println!("   RAII: ✅");
    println!("   Ownership: ✅");
    println!();

    println!("{}", "=".repeat(60));
    println!("✅✅✅ РЕЖИМИТЕ СА ДЕМОНСТРИРАНИ!");
    println!("{}", "=".repeat(60));

    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_execution_modes() {
        assert_eq!(ExecutionMode::Safe.name(), "safe");
        assert_eq!(ExecutionMode::Performance.name(), "performance");
        assert_eq!(ExecutionMode::System.name(), "system");
    }

    #[test]
    fn test_safe_config() {
        let config = ExecutionModeConfig::safe();
        assert_eq!(config.mode, ExecutionMode::Safe);
        assert!(config.strict_type_checks);
        assert!(config.bounds_checking);
        assert!(config.null_pointer_checks);
        assert!(config.overflow_checks);
        assert!(!config.enable_optimizations);
        assert!(config.enable_gc);
        assert!(!config.use_raii);
    }

    #[test]
    fn test_performance_config() {
        let config = ExecutionModeConfig::performance();
        assert_eq!(config.mode, ExecutionMode::Performance);
        assert!(config.strict_type_checks);
        assert!(!config.bounds_checking);
        assert!(!config.null_pointer_checks);
        assert!(!config.overflow_checks);
        assert!(config.enable_optimizations);
        assert!(config.aggressive_optimizations);
        assert!(config.enable_gc);
        assert!(config.use_raii);
    }

    #[test]
    fn test_system_config() {
        let config = ExecutionModeConfig::system();
        assert_eq!(config.mode, ExecutionMode::System);
        assert!(config.strict_type_checks);
        assert!(!config.bounds_checking);
        assert!(!config.null_pointer_checks);
        assert!(!config.overflow_checks);
        assert!(config.enable_optimizations);
        assert!(config.aggressive_optimizations);
        assert!(!config.enable_gc);
        assert!(config.use_raii);
        assert!(config.use_ownership);
    }

    #[test]
    fn test_execution_mode_manager() {
        let manager = ExecutionModeManager::new(ExecutionMode::Safe);
        assert!(manager.strict_type_checks());
        assert!(manager.bounds_checking());
        assert!(manager.gc_enabled());
        assert!(!manager.use_raii());

        let manager = ExecutionModeManager::new(ExecutionMode::Performance);
        assert!(manager.optimizations_enabled());
        assert!(manager.aggressive_optimizations());
        assert!(!manager.bounds_checking());

        let manager = ExecutionModeManager::new(ExecutionMode::System);
        assert!(!manager.gc_enabled());
        assert!(manager.use_raii());
        assert!(manager.use_ownership());
    }

    #[test]
    fn test_mode_switching() {
        let mut manager = ExecutionModeManager::new(ExecutionMode::Safe);
        assert!(manager.bounds_checking());

        manager.set_mode(ExecutionMode::Performance);
        assert!(!manager.bounds_checking());
        assert!(manager.optimizations_enabled());

        manager.set_mode(ExecutionMode::System);
        assert!(!manager.gc_enabled());
        assert!(manager.use_raii());
    }

    #[test]
    fn test_demonstrate_execution_modes() {
        demonstrate_execution_modes().unwrap();
    }
}

