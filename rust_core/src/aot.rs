//! AOT (Ahead-Of-Time) компилация за ЖАР
//!
//! Този модул предоставя функционалност за компилиране на типизиран IR
//! до native машинен код чрез Cranelift.

use anyhow::Result;
#[cfg(feature = "jit")]
use serde_json;

// Cranelift imports - за сега коментирани, ще се активират при пълна имплементация
// #[cfg(feature = "jit")]
// use cranelift_codegen::settings::{self, Configurable};
// #[cfg(feature = "jit")]
// use cranelift_jit::JITBuilder;
// #[cfg(feature = "jit")]
// use target_lexicon::Triple;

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
    // JIT builder - за сега placeholder, ще се активира при пълна имплементация
    // #[cfg(feature = "jit")]
    // jit_builder: Option<JITBuilder>,
}

impl AOTCompiler {
    /// Създава нов AOT компилатор
    pub fn new(config: AOTConfig) -> Result<Self> {
        #[cfg(feature = "jit")]
        {
            // AOT компилатор с опростена имплементация
            // 
            // Текущо състояние:
            // - Базова структура за AOT компилация е готова
            // - Използва codegen модула за генериране на native код
            // 
            // Бъдещи подобрения (v2.3.0+):
            // - Пълна интеграция с Cranelift JITBuilder за по-добра производителност
            // - Оптимизации на ниво IR преди native code generation
            // - Поддръжка за cross-compilation
            //
            // Забележка: Cranelift API е сложен и изисква правилна конфигурация.
            // Текущата имплементация използва опростен codegen път за стабилност.
            
            Ok(Self {
                config,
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
    pub fn compile(&mut self, ir_data: &[u8]) -> ZharResult<Vec<u8>> {
        #[cfg(feature = "jit")]
        {
            // Десериализирай IR от JSON
            let ir_json: serde_json::Value = serde_json::from_slice(ir_data)
                .map_err(|e| ZharError::runtime(
                    format!("Не може да се десериализира IR: {}", e)
                ))?;
            
            // Използвай codegen модула за генериране на native код
            use crate::aot_codegen::generate_native_code;
            generate_native_code(&ir_json, self.config.optimize)
        }
        
        #[cfg(not(feature = "jit"))]
        {
            Err(ZharError::runtime(
                "AOT компилацията изисква JIT feature".to_string(),
            ))
        }
    }

    /// Компилира и запазва в файл
    pub fn compile_to_file(&mut self, ir_data: &[u8]) -> ZharResult<()> {
        let native_code = self.compile(ir_data)?;
        
        if let Some(output_path) = &self.config.output_path {
            std::fs::write(output_path, native_code)
                .map_err(|e| ZharError::runtime(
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
        .map_err(|e| ZharError::runtime(format!("Не може да се създаде AOT компилатор: {}", e)))?;
    compiler.compile(ir_data)
}

/// Удобна функция за AOT компилация до файл
pub fn compile_to_file(
    ir_data: &[u8],
    config: AOTConfig,
) -> ZharResult<()> {
    let mut compiler = AOTCompiler::new(config)
        .map_err(|e| ZharError::runtime(format!("Не може да се създаде AOT компилатор: {}", e)))?;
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

