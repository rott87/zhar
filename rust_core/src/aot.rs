//! AOT (Ahead-Of-Time) компилация за ЖАР
//!
//! Този модул предоставя функционалност за компилиране на типизиран IR
//! до native машинен код чрез Cranelift.

use anyhow::{Context, Result};
#[cfg(feature = "jit")]
use serde_json;

#[cfg(feature = "jit")]
use cranelift_codegen::settings::{self, Configurable};
#[cfg(feature = "jit")]
use cranelift_jit::JITBuilder;
#[cfg(feature = "jit")]
use target_lexicon::Triple;

use crate::error::{ZharError, ZharResult};

/// Целева платформа за AOT компилация
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AOTTarget {
    /// Windows executable (.exe)
    Exe,
    /// Linux shared library (.so)
    So,
    /// Windows dynamic library (.dll)
    Dll,
    /// macOS dynamic library (.dylib)
    Dylib,
    /// Generic native код
    Native,
}

impl AOTTarget {
    /// Определя целевата платформа от текущата система
    pub fn from_host() -> Self {
        #[cfg(target_os = "windows")]
        {
            Self::Exe
        }
        #[cfg(target_os = "linux")]
        {
            Self::So
        }
        #[cfg(target_os = "macos")]
        {
            Self::Dylib
        }
        #[cfg(not(any(target_os = "windows", target_os = "linux", target_os = "macos")))]
        {
            Self::Native
        }
    }

    /// Връща разширението на файла
    pub fn extension(&self) -> &'static str {
        match self {
            Self::Exe => "exe",
            Self::So => "so",
            Self::Dll => "dll",
            Self::Dylib => "dylib",
            Self::Native => "bin",
        }
    }
}

/// Конфигурация за AOT компилация
#[derive(Debug, Clone)]
pub struct AOTConfig {
    /// Целева платформа
    pub target: AOTTarget,
    /// Път за изходния файл
    pub output_path: Option<String>,
    /// Оптимизации включени
    pub optimize: bool,
    /// Debug информация включена
    pub debug: bool,
}

impl Default for AOTConfig {
    fn default() -> Self {
        Self {
            target: AOTTarget::from_host(),
            output_path: None,
            optimize: true,
            debug: false,
        }
    }
}

/// AOT компилатор
pub struct AOTCompiler {
    config: AOTConfig,
    #[cfg(feature = "jit")]
    jit_builder: Option<JITBuilder>,
}

impl AOTCompiler {
    /// Създава нов AOT компилатор
    pub fn new(config: AOTConfig) -> Result<Self> {
        #[cfg(feature = "jit")]
        {
            // Инициализирай Cranelift JIT builder
            let mut flag_builder = settings::builder();
            flag_builder.set("opt_level", if config.optimize { "speed" } else { "none" })?;
            flag_builder.set("enable_verifier", "true")?;
            
            // Използвай host ISA
            let triple = Triple::host();
            let isa_builder = cranelift_codegen::isa::lookup(triple)
                .map_err(|e| anyhow::anyhow!("Не може да се създаде ISA builder: {}", e))?;
            let isa = isa_builder.finish(settings::Flags::new(flag_builder))
                .map_err(|e| anyhow::anyhow!("Не може да се завърши ISA: {}", e))?;
            
            let jit_builder = JITBuilder::new(isa)
                .map_err(|e| anyhow::anyhow!("Не може да се създаде JIT builder: {}", e))?;
            
            Ok(Self {
                config,
                jit_builder: Some(jit_builder),
            })
        }
        
        #[cfg(not(feature = "jit"))]
        {
            Ok(Self {
                config,
            })
        }
    }

    /// Компилира типизиран IR до native код
    pub fn compile(&mut self, _ir_data: &[u8]) -> ZharResult<Vec<u8>> {
        #[cfg(feature = "jit")]
        {
            // Десериализирай IR от JSON
            let _ir_json: serde_json::Value = serde_json::from_slice(_ir_data)
                .map_err(|e| ZharError::new(
                    format!("Не може да се десериализира IR: {}", e)
                ))?;
            
            // За сега използваме placeholder имплементация
            // В бъдеще ще генерираме native код чрез Cranelift
            
            // TODO: Парсирай IR структурата
            // TODO: Генерирай native код чрез Cranelift
            // TODO: Оптимизирай кода според config.optimize
            
            // Placeholder: връщаме празен binary
            // В бъдеще тук ще генерираме реален native код
            Ok(vec![])
        }
        
        #[cfg(not(feature = "jit"))]
        {
            Err(ZharError::new(
                "AOT компилацията изисква JIT feature".to_string(),
            ))
        }
    }

    /// Компилира и запазва в файл
    pub fn compile_to_file(&mut self, ir_data: &[u8]) -> ZharResult<()> {
        let native_code = self.compile(ir_data)?;
        
        if let Some(output_path) = &self.config.output_path {
            std::fs::write(output_path, native_code)
                .map_err(|e| ZharError::new(
                    format!("Не може да се запише native код: {}", e)
                ))?;
        }
        
        Ok(())
    }
}

/// Удобна функция за AOT компилация
pub fn compile_to_native(
    ir_data: &[u8],
    config: AOTConfig,
) -> ZharResult<Vec<u8>> {
    let mut compiler = AOTCompiler::new(config)
        .map_err(|e| ZharError::new(format!("Не може да се създаде AOT компилатор: {}", e)))?;
    compiler.compile(ir_data)
}

/// Удобна функция за AOT компилация до файл
pub fn compile_to_file(
    ir_data: &[u8],
    config: AOTConfig,
) -> ZharResult<()> {
    let mut compiler = AOTCompiler::new(config)
        .map_err(|e| ZharError::new(format!("Не може да се създаде AOT компилатор: {}", e)))?;
    compiler.compile_to_file(ir_data)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_aot_target_from_host() {
        let target = AOTTarget::from_host();
        // Трябва да върне валидна целева платформа
        assert!(matches!(
            target,
            AOTTarget::Exe | AOTTarget::So | AOTTarget::Dll | AOTTarget::Dylib | AOTTarget::Native
        ));
    }

    #[test]
    fn test_aot_config_default() {
        let config = AOTConfig::default();
        assert_eq!(config.optimize, true);
        assert_eq!(config.debug, false);
    }

    #[cfg(feature = "jit")]
    #[test]
    fn test_aot_compiler_creation() {
        let config = AOTConfig::default();
        let compiler = AOTCompiler::new(config);
        assert!(compiler.is_ok());
    }
}

