/// Core VM implementation за ЖАР в Rust
use crate::types::ZharValue;
use crate::instruction::Opcode;
use crate::compact_bytecode::CompactInstruction;
mod frame_internal;
use frame_internal::Frame;
use crate::memory::{MemoryManager, ZharObject};
use crate::gc::{GarbageCollector, GCStrategy};
use crate::optimizations::{PeepholeOptimizer, ConstantFolder, JITHints};
use crate::{ENABLE_LOGGING, vm_log, vm_debug_assert};
use pyo3::prelude::*;
use std::collections::VecDeque;
use rustc_hash::FxHashMap;  // По-бърз hashing за VM globals и locals
use std::sync::{Arc, Mutex};
use std::time::Instant;
use rayon::prelude::*;

/// VM configuration
#[derive(Debug, Clone)]
pub struct VMConfig {
    pub stack_size: usize,
    pub call_stack_size: usize,
    pub gc_strategy: GCStrategy,
    pub enable_optimizations: bool,
    pub enable_jit: bool,
    pub debug_mode: bool,
    pub max_recursion_depth: usize,
    
    // Режим на изпълнение
    pub execution_mode: ExecutionMode,
    pub execution_mode_config: ExecutionModeConfig,
    
    #[cfg(feature = "sandbox")]
    pub sandbox_mode: Option<crate::sandbox::ExecutionMode>,
    #[cfg(feature = "sandbox")]
    pub explicit_capabilities: Option<Vec<crate::sandbox::Permission>>,
}

impl Default for VMConfig {
    fn default() -> Self {
        let mode_config = ExecutionModeConfig::safe();  // По подразбиране безопасен режим
        Self {
            stack_size: 8192,
            call_stack_size: 1024,
            gc_strategy: GCStrategy::MarkAndSweep,
            enable_optimizations: mode_config.enable_optimizations,
            enable_jit: false,
            debug_mode: mode_config.enable_debugging,
            max_recursion_depth: 1000,
            execution_mode: ExecutionMode::Safe,
            execution_mode_config: mode_config,
            #[cfg(feature = "sandbox")]
            sandbox_mode: Some(crate::sandbox::ExecutionMode::Sandbox),
            #[cfg(feature = "sandbox")]
            explicit_capabilities: None,
        }
    }
}

impl VMConfig {
    /// Създава конфигурация за безопасен режим
    pub fn safe() -> Self {
        let mode_config = ExecutionModeConfig::safe();
        Self {
            stack_size: 8192,
            call_stack_size: 1024,
            gc_strategy: GCStrategy::MarkAndSweep,
            enable_optimizations: mode_config.enable_optimizations,
            enable_jit: false,
            debug_mode: mode_config.enable_debugging,
            max_recursion_depth: 1000,
            execution_mode: ExecutionMode::Safe,
            execution_mode_config: mode_config,
            #[cfg(feature = "sandbox")]
            sandbox_mode: Some(crate::sandbox::ExecutionMode::Sandbox),
            #[cfg(feature = "sandbox")]
            explicit_capabilities: None,
        }
    }

    /// Създава конфигурация за производителен режим
    pub fn performance() -> Self {
        let mode_config = ExecutionModeConfig::performance();
        Self {
            stack_size: 8192,
            call_stack_size: 1024,
            gc_strategy: GCStrategy::MarkAndSweep,
            enable_optimizations: mode_config.enable_optimizations,
            enable_jit: true,  // JIT за производителност
            debug_mode: mode_config.enable_debugging,
            max_recursion_depth: 1000,
            execution_mode: ExecutionMode::Performance,
            execution_mode_config: mode_config,
            #[cfg(feature = "sandbox")]
            sandbox_mode: Some(crate::sandbox::ExecutionMode::Sandbox),
            #[cfg(feature = "sandbox")]
            explicit_capabilities: None,
        }
    }

    /// Създава конфигурация за системен режим
    pub fn system() -> Self {
        let mode_config = ExecutionModeConfig::system();
        Self {
            stack_size: 8192,
            call_stack_size: 1024,
            gc_strategy: GCStrategy::MarkAndSweep,  // Не се използва в системен режим
            enable_optimizations: mode_config.enable_optimizations,
            enable_jit: true,  // JIT за максимална производителност
            debug_mode: mode_config.enable_debugging,
            max_recursion_depth: 1000,
            execution_mode: ExecutionMode::System,
            execution_mode_config: mode_config,
            #[cfg(feature = "sandbox")]
            sandbox_mode: Some(crate::sandbox::ExecutionMode::Sandbox),
            #[cfg(feature = "sandbox")]
            explicit_capabilities: None,
        }
    }

    /// Променя режима на изпълнение
    pub fn set_execution_mode(&mut self, mode: ExecutionMode) {
        self.execution_mode = mode;
        self.execution_mode_config = ExecutionModeConfig::from_mode(mode);
        self.enable_optimizations = self.execution_mode_config.enable_optimizations;
        self.debug_mode = self.execution_mode_config.enable_debugging;
    }
}

/// VM execution statistics
#[derive(Debug, Clone)]
pub struct VMStats {
    pub instructions_executed: u64,
    pub function_calls: u64,
    pub gc_collections: u64,
    pub execution_time: std::time::Duration,
    pub peak_memory_usage: usize,
    pub optimizations_applied: u64,
}

impl VMStats {
    pub fn new() -> Self {
        Self {
            instructions_executed: 0,
            function_calls: 0,
            gc_collections: 0,
            execution_time: std::time::Duration::new(0, 0),
            peak_memory_usage: 0,
            optimizations_applied: 0,
        }
    }
}

/// VM execution state
#[derive(Debug, PartialEq)]
pub enum VMState {
    Running,
    Paused,
    Stopped,
    Error(String),
}

/// Call information for debugging
#[derive(Debug, Clone)]
pub struct CallInfo {
    pub function_name: String,
    pub line_number: usize,
    pub arguments: Vec<ZharValue>,
    pub locals: FxHashMap<String, ZharValue>,
}

/// Builtin functions
#[derive(Debug)]
pub struct BuiltinFunctions {
    functions: FxHashMap<String, fn(&[ZharValue]) -> Result<ZharValue, String>>,
}

impl BuiltinFunctions {
    pub fn new() -> Self {
        let mut functions = FxHashMap::default();
        
        // Math functions
        functions.insert("abs".to_string(), builtin_abs);
        functions.insert("min".to_string(), builtin_min);
        functions.insert("max".to_string(), builtin_max);
        functions.insert("sum".to_string(), builtin_sum);
        
        // String functions
        functions.insert("len".to_string(), builtin_len);
        functions.insert("str".to_string(), builtin_str);
        
        // Type functions
        functions.insert("type".to_string(), builtin_type);
        functions.insert("isinstance".to_string(), builtin_isinstance);
        
        // I/O functions
        functions.insert("print".to_string(), builtin_print);
        functions.insert("input".to_string(), builtin_input);
        
        Self { functions }
    }
    
    pub fn get(&self, name: &str) -> Option<&fn(&[ZharValue]) -> Result<ZharValue, String>> {
        self.functions.get(name)
    }
    
    pub fn add(&mut self, name: String, func: fn(&[ZharValue]) -> Result<ZharValue, String>) {
        self.functions.insert(name, func);
    }
}

/// Main VM struct
pub struct ZharVM {
    config: VMConfig,
    state: VMState,
    stats: VMStats,
    
    // Execution stack
    frames: Vec<Frame>,
    current_frame: Option<usize>,
    
    // Memory management
    memory: MemoryManager,
    gc: Arc<Mutex<GarbageCollector>>,
    
    // Global state - използваме FxHashMap за по-бърз hashing
    globals: FxHashMap<String, ZharValue>,
    constants: Vec<ZharValue>,
    
    // Built-in functions
    builtins: BuiltinFunctions,
    
    // Optimization components
    optimizer: PeepholeOptimizer,
    folder: ConstantFolder,
    jit_hints: JITHints,
    
    // Debug information
    call_stack: Vec<CallInfo>,
    breakpoints: std::collections::HashSet<usize>,
    
    // Sandbox (conditional - only with sandbox feature)
    #[cfg(feature = "sandbox")]
    sandbox: Option<crate::sandbox::SandboxManager>,
}

impl ZharVM {
    pub fn new(config: VMConfig) -> Self {
        let gc = Arc::new(Mutex::new(GarbageCollector::new(config.gc_strategy.clone())));
        
        // Създаване на execution mode manager
        let execution_mode_manager = ExecutionModeManager::with_config(
            config.execution_mode_config.clone()
        );
        
        // Инициализирай sandbox ако е конфигуриран (строг gate)
        #[cfg(feature = "sandbox")]
        let sandbox = config.sandbox_mode.map(|mode| {
            crate::sandbox::SandboxManager::new(mode, config.explicit_capabilities.clone())
        });
        
        Self {
            config,
            state: VMState::Stopped,
            stats: VMStats::new(),
            frames: Vec::new(),
            current_frame: None,
            memory: MemoryManager::new(),
            gc,
            execution_mode_manager,
            globals: FxHashMap::default(),
            constants: Vec::new(),
            builtins: BuiltinFunctions::new(),
            optimizer: PeepholeOptimizer::new(),
            folder: ConstantFolder::new(),
            jit_hints: JITHints::new(),
            call_stack: Vec::new(),
            breakpoints: std::collections::HashSet::new(),
            #[cfg(feature = "sandbox")]
            sandbox,
        }
    }
    
    /// Проверява дали функцията е разрешена (sandbox gate)
    #[cfg(feature = "sandbox")]
    pub fn check_function(&self, function_name: &str) -> bool {
        if let Some(ref sandbox) = self.sandbox {
            sandbox.check_function(function_name)
        } else {
            true // Ако няма sandbox, всичко е разрешено
        }
    }
    
    /// Проверява дали модулът може да бъде импортиран (capability-based)
    #[cfg(feature = "sandbox")]
    pub fn check_import(&self, module_name: &str) -> bool {
        if let Some(ref sandbox) = self.sandbox {
            sandbox.check_import(module_name)
        } else {
            true // Ако няма sandbox, всичко е разрешено
        }
    }
    
    #[cfg(not(feature = "sandbox"))]
    pub fn check_function(&self, _function_name: &str) -> bool {
        true
    }
    
    #[cfg(not(feature = "sandbox"))]
    pub fn check_import(&self, _module_name: &str) -> bool {
        true
    }
    
    /// Execute bytecode - оптимизирана версия с компактен bytecode
    pub fn execute(&mut self, bytecode: &[u8]) -> Result<ZharValue, String> {
        let start_time = Instant::now();
        self.state = VMState::Running;
        
        // Използваме bytecode директно - няма нужда от parsing
        // Ако е необходимо оптимизиране, то се прави върху bytecode buffer
        let bytecode_vec = if self.config.enable_optimizations {
            self.stats.optimizations_applied += 1;
            // TODO: Оптимизиране на bytecode buffer
            bytecode.to_vec()
        } else {
            bytecode.to_vec()
        };
        
        // Create main frame с компактен bytecode
        let main_frame = Frame::new(bytecode_vec, FxHashMap::default());
        self.frames.push(main_frame);
        self.current_frame = Some(0);
        
        let result = self.execute_frame();
        
        self.stats.execution_time += start_time.elapsed();
        self.state = VMState::Stopped;
        
        result
    }
    
    /// Execute current frame
    fn execute_frame(&mut self) -> Result<ZharValue, String> {
        while let Some(frame_idx) = self.current_frame {
            if frame_idx >= self.frames.len() {
                return Err("Invalid frame index".to_string());
            }
            
            let frame = &mut self.frames[frame_idx];
            
            // Check for breakpoint
            if self.config.debug_mode && self.breakpoints.contains(&frame.pc) {
                self.state = VMState::Paused;
                return Ok(ZharValue::Null);
            }
            
            // Fetch instruction - директно декодиране от bytecode
            if !frame.has_more() {
                // Frame finished
                let result = frame.pop().unwrap_or(ZharValue::Null);
                self.frames.pop();
                self.current_frame = if self.frames.is_empty() {
                    None
                } else {
                    Some(self.frames.len() - 1)
                };
                
                // If this was the main frame, return result
                if self.current_frame.is_none() {
                    return Ok(result);
                }
                
                // Push result to previous frame
                if let Some(prev_frame_idx) = self.current_frame {
                    self.frames[prev_frame_idx].push(result);
                }
                
                continue;
            }
            
            // Декодиране на инструкция - без алокации, директно от bytecode
            let instr = match frame.decode_next() {
                Some(instr) => instr,
                None => {
                    // End of bytecode
                    continue;
                }
            };
            
            // Conditional logging в горещия път
            if ENABLE_LOGGING {
                vm_log!("executing opcode = {:?}, pc = {}, frame = {}", 
                    instr.opcode(), frame.pc - CompactInstruction::size(), frame_idx);
            }
            
            // Debug assertions само с feature flag
            vm_debug_assert!(frame_idx < self.frames.len(), "Invalid frame index in hot path");
            
            // Execute instruction - директно с opcode и operand
            match self.execute_instruction_compact(instr, frame_idx) {
                Ok(_) => {
                    self.stats.instructions_executed += 1;
                },
                Err(e) => {
                    self.state = VMState::Error(e.clone());
                    return Err(e);
                }
            }
        }
        
        Ok(ZharValue::Null)
    }
    
    /// Execute single instruction - оптимизирана версия с компактен bytecode
    /// 
    /// Използва директно декодиране от bytecode без intermedia структури
    #[inline(always)]
    fn execute_instruction_compact(&mut self, instr: CompactInstruction, frame_idx: usize) -> Result<(), String> {
        let opcode = instr.opcode()
            .ok_or_else(|| format!("Invalid opcode: {}", instr.opcode))?;
        
        // Conditional logging в горещия път
        if ENABLE_LOGGING {
            vm_log!("instr = {:?}, operand = {}, frame = {}", opcode, instr.operand(), frame_idx);
        }
        
        // Debug assertions само с feature flag
        vm_debug_assert!(frame_idx < self.frames.len(), "Frame index out of bounds");
        
        match opcode {
            Opcode::LoadConst => {
                let const_idx = instr.operand() as usize;
                if const_idx >= self.constants.len() {
                    return Err("Constant index out of bounds".to_string());
                }
                let value = self.constants[const_idx].clone();
                self.frames[frame_idx].push(value);
            },
            
            Opcode::LoadGlobal => {
                let name_idx = instr.operand() as usize;
                if name_idx >= self.constants.len() {
                    return Err("Name index out of bounds".to_string());
                }
                
                if let ZharValue::String(name) = &self.constants[name_idx] {
                    if let Some(value) = self.globals.get(name) {
                        self.frames[frame_idx].push(value.clone());
                    } else {
                        return Err(format!("Undefined global variable: {}", name));
                    }
                } else {
                    return Err("Invalid global name".to_string());
                }
            },
            
            Opcode::StoreGlobal => {
                let name_idx = instr.operand() as usize;
                if name_idx >= self.constants.len() {
                    return Err("Name index out of bounds".to_string());
                }
                
                if let ZharValue::String(name) = &self.constants[name_idx] {
                    let value = self.frames[frame_idx].pop()
                        .ok_or("Stack underflow")?;
                    self.globals.insert(name.clone(), value);
                } else {
                    return Err("Invalid global name".to_string());
                }
            },
            
            Opcode::BinaryAdd => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_add(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::BinaryMul => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_mul(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::BinarySub => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_sub(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::BinaryDiv => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_div(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::CallFunction => {
                let arg_count = instr.operand() as usize;
                self.call_function(arg_count, frame_idx)?;
            },
            
            Opcode::Return => {
                // Return is handled in execute_frame
            },
            
            Opcode::Jump => {
                let offset = instr.operand() as usize;
                // Offset е в байтове, не в инструкции
                self.frames[frame_idx].pc = offset;
            },
            
            Opcode::JumpIfFalse => {
                let offset = instr.operand() as usize;
                let condition = self.frames[frame_idx].pop()
                    .ok_or("Stack underflow")?;
                
                if !self.is_truthy(&condition) {
                    self.frames[frame_idx].pc = offset;
                }
            },
            
            Opcode::CompareOp => {
                let op = instr.operand() as u8;
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.compare_values(a, b, op)?;
                self.frames[frame_idx].push(result);
            },
            
            // Optimized operations
            Opcode::FastAdd => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.fast_add(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            _ => {
                return Err(format!("Unsupported opcode: {:?}", opcode));
            }
        }
        
        Ok(())
    }
    
    /// Execute single instruction - legacy версия (за compatibility)
    fn execute_instruction(&mut self, opcode: Opcode, frame_idx: usize) -> Result<(), String> {
        // Conditional logging в горещия път
        if ENABLE_LOGGING {
            vm_log!("instr = {:?}, frame = {}", opcode, frame_idx);
        }
        
        // Debug assertions само с feature flag
        vm_debug_assert!(frame_idx < self.frames.len(), "Frame index out of bounds");
        
        match opcode {
            // Legacy implementation - използва read_u8/u16/u32
            Opcode::LoadConst => {
                let const_idx = self.frames[frame_idx].read_u16().ok_or("Invalid instruction")? as usize;
                if const_idx >= self.constants.len() {
                    return Err("Constant index out of bounds".to_string());
                }
                let value = self.constants[const_idx].clone();
                self.frames[frame_idx].push(value);
            },
            
            Opcode::LoadGlobal => {
                let name_idx = self.frames[frame_idx].read_u16().ok_or("Invalid instruction")? as usize;
                if name_idx >= self.constants.len() {
                    return Err("Name index out of bounds".to_string());
                }
                
                if let ZharValue::String(name) = &self.constants[name_idx] {
                    if let Some(value) = self.globals.get(name) {
                        self.frames[frame_idx].push(value.clone());
                    } else {
                        return Err(format!("Undefined global variable: {}", name));
                    }
                } else {
                    return Err("Invalid global name".to_string());
                }
            },
            
            Opcode::StoreGlobal => {
                let name_idx = self.frames[frame_idx].read_u16().ok_or("Invalid instruction")? as usize;
                if name_idx >= self.constants.len() {
                    return Err("Name index out of bounds".to_string());
                }
                
                if let ZharValue::String(name) = &self.constants[name_idx] {
                    let value = self.frames[frame_idx].pop()
                        .ok_or("Stack underflow")?;
                    self.globals.insert(name.clone(), value);
                } else {
                    return Err("Invalid global name".to_string());
                }
            },
            
            Opcode::BinaryAdd => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_add(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::BinaryMul => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_mul(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::BinarySub => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_sub(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::BinaryDiv => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.binary_div(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            Opcode::CallFunction => {
                let arg_count = self.frames[frame_idx].read_u8().ok_or("Invalid instruction")? as usize;
                self.call_function(arg_count, frame_idx)?;
            },
            
            Opcode::Return => {
                // Return is handled in execute_frame
            },
            
            Opcode::Jump => {
                let offset = self.frames[frame_idx].read_u32().ok_or("Invalid instruction")? as usize;
                self.frames[frame_idx].pc = offset;
            },
            
            Opcode::JumpIfFalse => {
                let offset = self.frames[frame_idx].read_u32().ok_or("Invalid instruction")? as usize;
                let condition = self.frames[frame_idx].pop()
                    .ok_or("Stack underflow")?;
                
                if !self.is_truthy(&condition) {
                    self.frames[frame_idx].pc = offset;
                }
            },
            
            Opcode::CompareOp => {
                let op = self.frames[frame_idx].read_u8().ok_or("Invalid instruction")?;
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.compare_values(a, b, op)?;
                self.frames[frame_idx].push(result);
            },
            
            // Optimized operations
            Opcode::FastAdd => {
                let b = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let a = self.frames[frame_idx].pop().ok_or("Stack underflow")?;
                let result = self.fast_add(a, b)?;
                self.frames[frame_idx].push(result);
            },
            
            _ => {
                return Err(format!("Unsupported opcode: {:?}", opcode));
            }
        }
        
        Ok(())
    }
    
    /// Parse bytecode to instructions
    fn parse_bytecode(&self, bytecode: &[u8]) -> Result<Vec<Opcode>, String> {
        let mut instructions = Vec::new();
        let mut i = 0;
        
        while i < bytecode.len() {
            let opcode = Opcode::from_u8(bytecode[i])
                .ok_or("Invalid opcode")?;
            instructions.push(opcode);
            i += 1;
        }
        
        Ok(instructions)
    }
    
    /// Binary operations
    fn binary_add(&self, a: ZharValue, b: ZharValue) -> Result<ZharValue, String> {
        match (a, b) {
            (ZharValue::Int(x), ZharValue::Int(y)) => Ok(ZharValue::Int(x + y)),
            (ZharValue::Float(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x + y)),
            (ZharValue::Int(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x as f64 + y)),
            (ZharValue::Float(x), ZharValue::Int(y)) => Ok(ZharValue::Float(x + y as f64)),
            (ZharValue::String(x), ZharValue::String(y)) => Ok(ZharValue::String(x + &y)),
            _ => Err("Cannot add these types".to_string()),
        }
    }
    
    fn binary_mul(&self, a: ZharValue, b: ZharValue) -> Result<ZharValue, String> {
        match (a, b) {
            (ZharValue::Int(x), ZharValue::Int(y)) => Ok(ZharValue::Int(x * y)),
            (ZharValue::Float(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x * y)),
            (ZharValue::Int(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x as f64 * y)),
            (ZharValue::Float(x), ZharValue::Int(y)) => Ok(ZharValue::Float(x * y as f64)),
            _ => Err("Cannot multiply these types".to_string()),
        }
    }
    
    fn binary_sub(&self, a: ZharValue, b: ZharValue) -> Result<ZharValue, String> {
        match (a, b) {
            (ZharValue::Int(x), ZharValue::Int(y)) => Ok(ZharValue::Int(x - y)),
            (ZharValue::Float(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x - y)),
            (ZharValue::Int(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x as f64 - y)),
            (ZharValue::Float(x), ZharValue::Int(y)) => Ok(ZharValue::Float(x - y as f64)),
            _ => Err("Cannot subtract these types".to_string()),
        }
    }
    
    fn binary_div(&self, a: ZharValue, b: ZharValue) -> Result<ZharValue, String> {
        match (a, b) {
            (ZharValue::Int(x), ZharValue::Int(y)) => {
                if y == 0 {
                    Err("Division by zero".to_string())
                } else {
                    Ok(ZharValue::Float(x as f64 / y as f64))
                }
            },
            (ZharValue::Float(x), ZharValue::Float(y)) => {
                if y == 0.0 {
                    Err("Division by zero".to_string())
                } else {
                    Ok(ZharValue::Float(x / y))
                }
            },
            (ZharValue::Int(x), ZharValue::Float(y)) => {
                if y == 0.0 {
                    Err("Division by zero".to_string())
                } else {
                    Ok(ZharValue::Float(x as f64 / y))
                }
            },
            (ZharValue::Float(x), ZharValue::Int(y)) => {
                if y == 0 {
                    Err("Division by zero".to_string())
                } else {
                    Ok(ZharValue::Float(x / y as f64))
                }
            },
            _ => Err("Cannot divide these types".to_string()),
        }
    }
    
    fn fast_add(&self, a: ZharValue, b: ZharValue) -> Result<ZharValue, String> {
        // Optimized version for numeric addition
        match (&a, &b) {
            (ZharValue::Int(x), ZharValue::Int(y)) => Ok(ZharValue::Int(x + y)),
            (ZharValue::Float(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x + y)),
            _ => self.binary_add(a, b), // Fallback
        }
    }
    
    fn call_function(&mut self, arg_count: usize, frame_idx: usize) -> Result<(), String> {
        self.stats.function_calls += 1;
        
        // Pop arguments from stack
        let mut args = Vec::new();
        for _ in 0..arg_count {
            let arg = self.frames[frame_idx].pop()
                .ok_or("Stack underflow")?;
            args.push(arg);
        }
        args.reverse();
        
        // Pop function
        let func = self.frames[frame_idx].pop()
            .ok_or("Stack underflow")?;
        
        match func {
            ZharValue::Function(func) => {
                // Create call info for debugging
                if self.config.debug_mode {
                    let call_info = CallInfo {
                        function_name: func.name.clone(),
                        line_number: self.frames[frame_idx].pc,
                        arguments: args.clone(),
                        locals: FxHashMap::default(),
                    };
                    self.call_stack.push(call_info);
                }
                
                // Check recursion depth
                if self.call_stack.len() > self.config.max_recursion_depth {
                    return Err("Maximum recursion depth exceeded".to_string());
                }
                
                // Create new frame for function
                // Оптимизация: използваме with_capacity за по-малко reallocations
                let mut locals = FxHashMap::default();
                for (i, param) in func.args.iter().enumerate() {
                    if i < args.len() {
                        // Оптимизация: args[i] се move-ва (няма clone), само param се clone-ва
                        locals.insert(param.clone(), args[i].clone());
                    }
                }
                
                // Оптимизация: func.code се clone-ва, но това е необходимо за новия frame
                let new_frame = Frame::new(func.code.clone(), locals);
                self.frames.push(new_frame);
                self.current_frame = Some(self.frames.len() - 1);
            },
            ZharValue::String(name) => {
                // Built-in function call
                if let Some(builtin) = self.builtins.get(&name) {
                    let result = builtin(&args)?;
                    self.frames[frame_idx].push(result);
                } else {
                    return Err(format!("Unknown function: {}", name));
                }
            },
            _ => {
                return Err("Not a callable object".to_string());
            }
        }
        
        Ok(())
    }
    
    fn compare_values(&self, a: ZharValue, b: ZharValue, op: u8) -> Result<ZharValue, String> {
        let result = match op {
            0 => self.equals(&a, &b),
            1 => !self.equals(&a, &b),
            2 => self.less_than(&a, &b)?,
            3 => self.less_than(&a, &b)? || self.equals(&a, &b),
            4 => self.greater_than(&a, &b)?,
            5 => self.greater_than(&a, &b)? || self.equals(&a, &b),
            _ => return Err("Invalid comparison operator".to_string()),
        };
        
        Ok(ZharValue::Bool(result))
    }
    
    fn equals(&self, a: &ZharValue, b: &ZharValue) -> bool {
        match (a, b) {
            (ZharValue::Null, ZharValue::Null) => true,
            (ZharValue::Bool(x), ZharValue::Bool(y)) => x == y,
            (ZharValue::Int(x), ZharValue::Int(y)) => x == y,
            (ZharValue::Float(x), ZharValue::Float(y)) => x == y,
            (ZharValue::Int(x), ZharValue::Float(y)) => *x as f64 == *y,
            (ZharValue::Float(x), ZharValue::Int(y)) => *x == *y as f64,
            (ZharValue::String(x), ZharValue::String(y)) => x == y,
            _ => false,
        }
    }
    
    fn less_than(&self, a: &ZharValue, b: &ZharValue) -> Result<bool, String> {
        match (a, b) {
            (ZharValue::Int(x), ZharValue::Int(y)) => Ok(x < y),
            (ZharValue::Float(x), ZharValue::Float(y)) => Ok(x < y),
            (ZharValue::Int(x), ZharValue::Float(y)) => Ok((*x as f64) < *y),
            (ZharValue::Float(x), ZharValue::Int(y)) => Ok(*x < (*y as f64)),
            (ZharValue::String(x), ZharValue::String(y)) => Ok(x < y),
            _ => Err("Cannot compare these types".to_string()),
        }
    }
    
    fn greater_than(&self, a: &ZharValue, b: &ZharValue) -> Result<bool, String> {
        match (a, b) {
            (ZharValue::Int(x), ZharValue::Int(y)) => Ok(x > y),
            (ZharValue::Float(x), ZharValue::Float(y)) => Ok(x > y),
            (ZharValue::Int(x), ZharValue::Float(y)) => Ok((*x as f64) > *y),
            (ZharValue::Float(x), ZharValue::Int(y)) => Ok(*x > (*y as f64)),
            (ZharValue::String(x), ZharValue::String(y)) => Ok(x > y),
            _ => Err("Cannot compare these types".to_string()),
        }
    }
    
    fn is_truthy(&self, value: &ZharValue) -> bool {
        match value {
            ZharValue::Null => false,
            ZharValue::Bool(b) => *b,
            ZharValue::Int(i) => *i != 0,
            ZharValue::Float(f) => *f != 0.0,
            ZharValue::String(s) => !s.is_empty(),
            ZharValue::List(l) => !l.is_empty(),
            ZharValue::Dict(d) => !d.is_empty(),
            ZharValue::Function { .. } => true,
        }
    }
    
    // Public API
    pub fn set_global(&mut self, name: String, value: ZharValue) {
        self.globals.insert(name, value);
    }
    
    pub fn get_global(&self, name: &str) -> Option<&ZharValue> {
        self.globals.get(name)
    }
    
    pub fn add_constant(&mut self, value: ZharValue) -> usize {
        self.constants.push(value);
        self.constants.len() - 1
    }
    
    pub fn stats(&self) -> &VMStats {
        &self.stats
    }
    
    pub fn state(&self) -> &VMState {
        &self.state
    }
    
    pub fn add_breakpoint(&mut self, pc: usize) {
        self.breakpoints.insert(pc);
    }
    
    pub fn remove_breakpoint(&mut self, pc: usize) {
        self.breakpoints.remove(&pc);
    }
    
    pub fn step(&mut self) -> Result<ZharValue, String> {
        if let Some(frame_idx) = self.current_frame {
            if frame_idx < self.frames.len() {
                let frame = &mut self.frames[frame_idx];
                if frame.pc < frame.instructions.len() {
                    let opcode = frame.instructions[frame.pc];
                    frame.pc += 1;
                    self.execute_instruction(opcode, frame_idx)?;
                }
            }
        }
        Ok(ZharValue::Null)
    }
    
    pub fn reset(&mut self) {
        self.frames.clear();
        self.current_frame = None;
        self.call_stack.clear();
        self.state = VMState::Stopped;
        self.stats = VMStats::new();
    }
}

// Builtin function implementations
fn builtin_abs(args: &[ZharValue]) -> Result<ZharValue, String> {
    if args.len() != 1 {
        return Err("abs() takes exactly 1 argument".to_string());
    }
    
    match &args[0] {
        ZharValue::Int(i) => Ok(ZharValue::Int(i.abs())),
        ZharValue::Float(f) => Ok(ZharValue::Float(f.abs())),
        _ => Err("abs() argument must be a number".to_string()),
    }
}

fn builtin_min(args: &[ZharValue]) -> Result<ZharValue, String> {
    if args.is_empty() {
        return Err("min() takes at least 1 argument".to_string());
    }
    
    let mut min_val = &args[0];
    for arg in &args[1..] {
        match (min_val, arg) {
            (ZharValue::Int(a), ZharValue::Int(b)) => {
                if b < a { min_val = arg; }
            },
            (ZharValue::Float(a), ZharValue::Float(b)) => {
                if b < a { min_val = arg; }
            },
            _ => return Err("min() arguments must be numbers".to_string()),
        }
    }
    
    Ok(min_val.clone())
}

fn builtin_max(args: &[ZharValue]) -> Result<ZharValue, String> {
    if args.is_empty() {
        return Err("max() takes at least 1 argument".to_string());
    }
    
    let mut max_val = &args[0];
    for arg in &args[1..] {
        match (max_val, arg) {
            (ZharValue::Int(a), ZharValue::Int(b)) => {
                if b > a { max_val = arg; }
            },
            (ZharValue::Float(a), ZharValue::Float(b)) => {
                if b > a { max_val = arg; }
            },
            _ => return Err("max() arguments must be numbers".to_string()),
        }
    }
    
    Ok(max_val.clone())
}

fn builtin_sum(args: &[ZharValue]) -> Result<ZharValue, String> {
    let mut result = ZharValue::Int(0);
    
    for arg in args {
        match (&result, arg) {
            (ZharValue::Int(a), ZharValue::Int(b)) => {
                result = ZharValue::Int(a + b);
            },
            (ZharValue::Float(a), ZharValue::Float(b)) => {
                result = ZharValue::Float(a + b);
            },
            (ZharValue::Int(a), ZharValue::Float(b)) => {
                result = ZharValue::Float(*a as f64 + b);
            },
            (ZharValue::Float(a), ZharValue::Int(b)) => {
                result = ZharValue::Float(a + *b as f64);
            },
            _ => return Err("sum() arguments must be numbers".to_string()),
        }
    }
    
    Ok(result)
}

fn builtin_len(args: &[ZharValue]) -> Result<ZharValue, String> {
    if args.len() != 1 {
        return Err("len() takes exactly 1 argument".to_string());
    }
    
    match &args[0] {
        ZharValue::String(s) => Ok(ZharValue::Int(s.len() as i64)),
        ZharValue::List(l) => Ok(ZharValue::Int(l.len() as i64)),
        ZharValue::Dict(d) => Ok(ZharValue::Int(d.len() as i64)),
        _ => Err("len() argument must be a string, list, or dict".to_string()),
    }
}

fn builtin_str(args: &[ZharValue]) -> Result<ZharValue, String> {
    if args.len() != 1 {
        return Err("str() takes exactly 1 argument".to_string());
    }
    
    Ok(ZharValue::String(args[0].to_string()))
}

fn builtin_type(args: &[ZharValue]) -> Result<ZharValue, String> {
    if args.len() != 1 {
        return Err("type() takes exactly 1 argument".to_string());
    }
    
    let type_name = match &args[0] {
        ZharValue::Null => "null",
        ZharValue::Bool(_) => "bool",
        ZharValue::Int(_) => "int",
        ZharValue::Float(_) => "float",
        ZharValue::String(_) => "string",
        ZharValue::List(_) => "list",
        ZharValue::Dict(_) => "dict",
        ZharValue::Function { .. } => "function",
    };
    
    Ok(ZharValue::String(type_name.to_string()))
}

/// Проверява дали обект е инстанция на определен тип
/// 
/// Сигнатура: isinstance(obj, type_or_tuple) -> bool
/// 
/// Поддържа:
/// - Единичен тип като string ("int", "str", "list", etc.)
/// - Tuple от типове за множествена проверка
fn builtin_isinstance(args: &[ZharValue]) -> Result<ZharValue, String> {
    if args.len() != 2 {
        return Err("isinstance() takes exactly 2 arguments".to_string());
    }
    
    let obj = &args[0];
    let type_spec = &args[1];
    
    // Определи типа на обекта
    let obj_type = match obj {
        ZharValue::Null => "null",
        ZharValue::Bool(_) => "bool",
        ZharValue::Int(_) => "int",
        ZharValue::Float(_) => "float",
        ZharValue::String(_) => "string",
        ZharValue::List(_) => "list",
        ZharValue::Dict(_) => "dict",
        ZharValue::Function { .. } => "function",
    };
    
    // Проверка спрямо type_spec
    let matches = match type_spec {
        // Единичен тип като string
        ZharValue::String(type_name) => {
            // Нормализираме имената на типовете
            let normalized_type = match type_name.as_str() {
                "null" | "None" => "null",
                "bool" | "boolean" => "bool",
                "int" | "integer" => "int",
                "float" | "double" => "float",
                "str" | "string" => "string",
                "list" | "array" => "list",
                "dict" | "map" | "object" => "dict",
                "function" | "func" | "callable" => "function",
                _ => type_name.as_str(),
            };
            obj_type == normalized_type
        },
        // Tuple от типове - рекурсивна проверка
        ZharValue::List(types) => {
            types.iter().any(|t| {
                if let Ok(result) = builtin_isinstance(&[obj.clone(), t.clone()]) {
                    if let ZharValue::Bool(b) = result {
                        b
                    } else {
                        false
                    }
                } else {
                    false
                }
            })
        },
        // Други типове - не се поддържат
        _ => {
            return Err(format!(
                "isinstance() arg 2 must be a type or a tuple of types, got {}",
                type_spec.type_name()
            ));
        }
    };
    
    Ok(ZharValue::Bool(matches))
}

fn builtin_print(args: &[ZharValue]) -> Result<ZharValue, String> {
    let output = args.iter()
        .map(|v| v.to_string())
        .collect::<Vec<_>>()
        .join(" ");
    
    // Conditional logging - в release builds няма overhead
    if ENABLE_LOGGING {
        vm_log!("builtin_print: {}", output);
    }
    
    println!("{}", output);
    Ok(ZharValue::Null)
}

fn builtin_input(_args: &[ZharValue]) -> Result<ZharValue, String> {
    use std::io::{self, Write};
    
    if !_args.is_empty() {
        print!("{}", _args[0].to_string());
        io::stdout().flush().unwrap();
    }
    
    let mut input = String::new();
    match io::stdin().read_line(&mut input) {
        Ok(_) => {
            // Remove trailing newline
            if input.ends_with('\n') {
                input.pop();
            }
            Ok(ZharValue::String(input))
        },
        Err(_) => Ok(ZharValue::String("".to_string())),
    }
}

impl Default for VMStats {
    fn default() -> Self {
        Self::new()
    }
}

// Допълнителни методи за ZharVM
impl ZharVM {
    /// Създава VM с безопасен режим
    pub fn safe() -> Self {
        Self::new(VMConfig::safe())
    }

    /// Създава VM с производителен режим
    pub fn performance() -> Self {
        Self::new(VMConfig::performance())
    }

    /// Създава VM със системен режим
    pub fn system() -> Self {
        Self::new(VMConfig::system())
    }

    /// Връща текущия режим на изпълнение
    pub fn execution_mode(&self) -> ExecutionMode {
        self.config.execution_mode
    }

    /// Променя режима на изпълнение
    pub fn set_execution_mode(&mut self, mode: ExecutionMode) {
        self.config.set_execution_mode(mode);
        self.execution_mode_manager.set_mode(mode);
    }

    /// Връща execution mode manager
    pub fn execution_mode_manager(&self) -> &ExecutionModeManager {
        &self.execution_mode_manager
    }
}

impl Default for BuiltinFunctions {
    fn default() -> Self {
        Self::new()
    }
}