//! Компилационен Pipeline за ЖАР
//!
//! ЖАР използва pipeline подобен на Python:
//! source.zhar → bytecode .zharc → изпълнение в интерпретатор
//!
//! Компоненти:
//! - Parser - парсва source код
//! - Compiler - генерира bytecode
//! - Bytecode Writer - записва bytecode във файл
//! - Bytecode Loader - зарежда bytecode от файл
//! - VM - изпълнява bytecode

use crate::error::ZharResult;
use crate::instruction::Opcode;
use std::fs;
use std::path::{Path, PathBuf};
use std::io::{Read, Write};

/// Bytecode инструкция
#[derive(Debug, Clone, PartialEq)]
pub struct BytecodeInstruction {
    pub opcode: Opcode,
    pub operand: Option<u64>,
}

/// Bytecode модул
#[derive(Debug, Clone)]
pub struct BytecodeModule {
    pub name: String,
    pub instructions: Vec<BytecodeInstruction>,
    pub constants: Vec<u8>,  // Serialized constants
    pub metadata: BytecodeMetadata,
}

/// Metadata за bytecode модул
#[derive(Debug, Clone)]
pub struct BytecodeMetadata {
    pub source_file: Option<String>,
    pub compile_time: u64,  // Unix timestamp
    pub compiler_version: String,
    pub execution_mode: Option<String>,  // safe, performance, system
}

/// Компилатор - превръща source код в bytecode
pub struct Compiler {
    execution_mode: Option<String>,
}

impl Compiler {
    /// Създава нов компилатор
    pub fn new() -> Self {
        Self {
            execution_mode: None,
        }
    }

    /// Създава компилатор с режим на изпълнение
    pub fn with_execution_mode(mode: String) -> Self {
        Self {
            execution_mode: Some(mode),
        }
    }

    /// Компилира source код в bytecode
    pub fn compile(&self, source: &str, module_name: &str) -> ZharResult<BytecodeModule> {
        // TODO: Парсване на source код и генериране на bytecode
        // За сега връщаме примерен bytecode
        
        let instructions = vec![
            BytecodeInstruction {
                opcode: Opcode::LoadConst,
                operand: Some(0),
            },
            BytecodeInstruction {
                opcode: Opcode::Return,
                operand: None,
            },
        ];

        Ok(BytecodeModule {
            name: module_name.to_string(),
            instructions,
            constants: vec![],
            metadata: BytecodeMetadata {
                source_file: None,
                compile_time: std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH)
                    .unwrap()
                    .as_secs(),
                compiler_version: env!("CARGO_PKG_VERSION").to_string(),
                execution_mode: self.execution_mode.clone(),
            },
        })
    }
}

/// Bytecode Writer - записва bytecode във файл
pub struct BytecodeWriter;

impl BytecodeWriter {
    /// Записва bytecode модул във файл
    pub fn write(module: &BytecodeModule, path: &Path) -> ZharResult<()> {
        let mut file = fs::File::create(path)?;
        
        // Magic number за .zharc файлове
        file.write_all(b"ZHAR")?;
        
        // Version
        file.write_all(&1u32.to_le_bytes())?;
        
        // Module name
        let name_bytes = module.name.as_bytes();
        file.write_all(&(name_bytes.len() as u32).to_le_bytes())?;
        file.write_all(name_bytes)?;
        
        // Instructions
        file.write_all(&(module.instructions.len() as u32).to_le_bytes())?;
        for instr in &module.instructions {
            file.write_all(&(instr.opcode as u8).to_le_bytes())?;
            match instr.operand {
                Some(op) => {
                    file.write_all(&1u8.to_le_bytes())?;  // Has operand
                    file.write_all(&op.to_le_bytes())?;
                }
                None => {
                    file.write_all(&0u8.to_le_bytes())?;  // No operand
                }
            }
        }
        
        // Constants
        file.write_all(&(module.constants.len() as u32).to_le_bytes())?;
        file.write_all(&module.constants)?;
        
        // Metadata
        let source_file_bytes = module.metadata.source_file.as_ref()
            .map(|s| s.as_bytes())
            .unwrap_or(&[]);
        file.write_all(&(source_file_bytes.len() as u32).to_le_bytes())?;
        file.write_all(source_file_bytes)?;
        
        file.write_all(&module.metadata.compile_time.to_le_bytes())?;
        
        let compiler_version_bytes = module.metadata.compiler_version.as_bytes();
        file.write_all(&(compiler_version_bytes.len() as u32).to_le_bytes())?;
        file.write_all(compiler_version_bytes)?;
        
        let execution_mode_bytes = module.metadata.execution_mode.as_ref()
            .map(|s| s.as_bytes())
            .unwrap_or(&[]);
        file.write_all(&(execution_mode_bytes.len() as u32).to_le_bytes())?;
        file.write_all(execution_mode_bytes)?;
        
        Ok(())
    }
}

/// Bytecode Loader - зарежда bytecode от файл
pub struct BytecodeLoader;

impl BytecodeLoader {
    /// Зарежда bytecode модул от файл
    pub fn load(path: &Path) -> ZharResult<BytecodeModule> {
        let mut file = fs::File::open(path)?;
        let mut buffer = Vec::new();
        file.read_to_end(&mut buffer)?;
        
        let mut offset = 0;
        
        // Magic number
        if &buffer[offset..offset+4] != b"ZHAR" {
            return Err(crate::error::ZharError::Runtime {
                message: "Invalid bytecode file".to_string(),
            }.into());
        }
        offset += 4;
        
        // Version
        let _version = u32::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3]
        ]);
        offset += 4;
        
        // Module name
        let name_len = u32::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3]
        ]) as usize;
        offset += 4;
        let name = String::from_utf8(buffer[offset..offset+name_len].to_vec())?;
        offset += name_len;
        
        // Instructions
        let instr_count = u32::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3]
        ]) as usize;
        offset += 4;
        
        let mut instructions = Vec::new();
        for _ in 0..instr_count {
            // Safe conversion from u8 to Opcode
            let opcode_byte = buffer[offset];
            let opcode = match opcode_byte {
                0 => Opcode::Nop,
                1 => Opcode::LoadConst,
                2 => Opcode::LoadGlobal,
                3 => Opcode::StoreGlobal,
                4 => Opcode::LoadLocal,
                5 => Opcode::StoreLocal,
                6 => Opcode::Call,
                7 => Opcode::Return,
                8 => Opcode::Jump,
                9 => Opcode::JumpIfFalse,
                10 => Opcode::Add,
                11 => Opcode::Sub,
                12 => Opcode::Mul,
                13 => Opcode::Div,
                14 => Opcode::Mod,
                15 => Opcode::Eq,
                16 => Opcode::Ne,
                17 => Opcode::Lt,
                18 => Opcode::Le,
                19 => Opcode::Gt,
                20 => Opcode::Ge,
                _ => return Err(ZharError::Runtime {
                    message: format!("Invalid opcode: {}", opcode_byte),
                }.into()),
            };
            offset += 1;
            let has_operand = buffer[offset] != 0;
            offset += 1;
            let operand = if has_operand {
                let op = u64::from_le_bytes([
                    buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3],
                    buffer[offset+4], buffer[offset+5], buffer[offset+6], buffer[offset+7],
                ]);
                offset += 8;
                Some(op)
            } else {
                None
            };
            instructions.push(BytecodeInstruction { opcode, operand });
        }
        
        // Constants
        let const_len = u32::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3]
        ]) as usize;
        offset += 4;
        let constants = buffer[offset..offset+const_len].to_vec();
        offset += const_len;
        
        // Metadata
        let source_file_len = u32::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3]
        ]) as usize;
        offset += 4;
        let source_file = if source_file_len > 0 {
            Some(String::from_utf8(buffer[offset..offset+source_file_len].to_vec())?)
        } else {
            None
        };
        offset += source_file_len;
        
        let compile_time = u64::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3],
            buffer[offset+4], buffer[offset+5], buffer[offset+6], buffer[offset+7],
        ]);
        offset += 8;
        
        let compiler_version_len = u32::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3]
        ]) as usize;
        offset += 4;
        let compiler_version = String::from_utf8(buffer[offset..offset+compiler_version_len].to_vec())?;
        offset += compiler_version_len;
        
        let execution_mode_len = u32::from_le_bytes([
            buffer[offset], buffer[offset+1], buffer[offset+2], buffer[offset+3]
        ]) as usize;
        offset += 4;
        let execution_mode = if execution_mode_len > 0 {
            Some(String::from_utf8(buffer[offset..offset+execution_mode_len].to_vec())?)
        } else {
            None
        };
        
        Ok(BytecodeModule {
            name,
            instructions,
            constants,
            metadata: BytecodeMetadata {
                source_file,
                compile_time,
                compiler_version,
                execution_mode,
            },
        })
    }
}

/// Компилационен Pipeline
pub struct CompilationPipeline {
    compiler: Compiler,
    output_dir: Option<PathBuf>,
}

impl CompilationPipeline {
    /// Създава нов pipeline
    pub fn new() -> Self {
        Self {
            compiler: Compiler::new(),
            output_dir: None,
        }
    }

    /// Създава pipeline с режим на изпълнение
    pub fn with_execution_mode(mode: String) -> Self {
        Self {
            compiler: Compiler::with_execution_mode(mode),
            output_dir: None,
        }
    }

    /// Задава output директория за bytecode файлове
    pub fn with_output_dir(mut self, dir: PathBuf) -> Self {
        self.output_dir = Some(dir);
        self
    }

    /// Компилира source файл в bytecode
    pub fn compile_file(&self, source_path: &Path) -> ZharResult<PathBuf> {
        // Прочитане на source файл
        let source = fs::read_to_string(source_path)?;
        
        // Име на модула от името на файла
        let module_name = source_path
            .file_stem()
            .and_then(|s| s.to_str())
            .unwrap_or("module");
        
        // Компилиране
        let bytecode_module = self.compiler.compile(&source, module_name)?;
        
        // Определяне на output пътя
        let output_path = if let Some(ref dir) = self.output_dir {
            dir.join(format!("{}.zharc", module_name))
        } else {
            source_path.with_extension("zharc")
        };
        
        // Записване на bytecode
        BytecodeWriter::write(&bytecode_module, &output_path)?;
        
        Ok(output_path)
    }

    /// Компилира source код в bytecode (без записване)
    pub fn compile_source(&self, source: &str, module_name: &str) -> ZharResult<BytecodeModule> {
        self.compiler.compile(source, module_name)
    }
}

/// Помощни функции за работа с bytecode
impl BytecodeModule {
    /// Конвертира bytecode модул в bytecode за VM
    pub fn to_vm_bytecode(&self) -> Vec<u8> {
        let mut result = Vec::new();
        
        for instr in &self.instructions {
            result.push(instr.opcode as u8);
            if let Some(op) = instr.operand {
                result.push(1);  // Has operand
                result.extend_from_slice(&op.to_le_bytes());
            } else {
                result.push(0);  // No operand
            }
        }
        
        result
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

    #[test]
    fn test_compiler() {
        let compiler = Compiler::new();
        let module = compiler.compile("print('Hello')", "test").unwrap();
        assert_eq!(module.name, "test");
        assert!(!module.instructions.is_empty());
    }

    #[test]
    fn test_bytecode_write_load() {
        let compiler = Compiler::new();
        let module = compiler.compile("print('Hello')", "test").unwrap();
        
        let bytecode_path = std::env::temp_dir().join("test_bytecode.zharc");
        
        BytecodeWriter::write(&module, &bytecode_path).unwrap();
        assert!(bytecode_path.exists());
        
        let loaded = BytecodeLoader::load(&bytecode_path).unwrap();
        assert_eq!(loaded.name, module.name);
        assert_eq!(loaded.instructions.len(), module.instructions.len());
        
        // Cleanup
        let _ = fs::remove_file(&bytecode_path);
    }

    #[test]
    fn test_compilation_pipeline() {
        let source_path = std::env::temp_dir().join("test_source.zhar");
        fs::write(&source_path, "print('Hello')").unwrap();
        
        let pipeline = CompilationPipeline::new()
            .with_output_dir(std::env::temp_dir());
        
        let bytecode_path = pipeline.compile_file(&source_path).unwrap();
        assert!(bytecode_path.exists());
        assert_eq!(bytecode_path.extension().unwrap(), "zharc");
        
        // Cleanup
        let _ = fs::remove_file(&source_path);
        let _ = fs::remove_file(&bytecode_path);
    }
}

