//! Вътрешна Frame структура за VM
//! 
//! Оптимизирана за минимални алокации в горещия път
//! Използва компактен bytecode формат за максимална производителност

use crate::types::ZharValue;
use crate::instruction::Opcode;
use crate::compact_bytecode::{BytecodeReader, CompactInstruction};
use rustc_hash::FxHashMap;  // По-бърз hashing за locals

/// VM Frame - оптимизирана структура за изпълнение
/// 
/// Използва:
/// - Плътен bytecode buffer (&[u8]) вместо Vec<Opcode>
/// - Pre-allocated stack и locals за по-малко алокации
/// - Директно декодиране от bytecode без intermedia структури
pub struct Frame {
    /// Плътен bytecode buffer - компактни инструкции (5 байта всяка)
    bytecode: Vec<u8>,
    /// Program counter - offset в bytecode buffer
    pub pc: usize,
    /// Execution stack
    stack: Vec<ZharValue>,
    /// Local variables - използваме FxHashMap за по-бърз hashing
    locals: FxHashMap<String, ZharValue>,
}

impl Frame {
    /// Създава нов frame от bytecode buffer
    pub fn new(bytecode: Vec<u8>, locals: FxHashMap<String, ZharValue>) -> Self {
        Self {
            bytecode,
            pc: 0,
            stack: Vec::with_capacity(256),  // Pre-allocate stack
            locals,
        }
    }
    
    /// Създава frame от Vec<Opcode> (legacy compatibility)
    pub fn from_opcodes(instructions: Vec<Opcode>, locals: FxHashMap<String, ZharValue>) -> Self {
        use crate::compact_bytecode::{BytecodeBuffer, CompactInstruction};
        let mut buffer = BytecodeBuffer::with_capacity(instructions.len());
        for opcode in instructions {
            buffer.push(CompactInstruction::new_no_arg(opcode));
        }
        Self::new(buffer.as_bytes().to_vec(), locals)
    }
    
    /// Декодира текущата инструкция
    #[inline(always)]
    pub fn decode_current(&self) -> Option<CompactInstruction> {
        CompactInstruction::decode(&self.bytecode, self.pc)
    }
    
    /// Декодира и премества PC напред
    #[inline(always)]
    pub fn decode_next(&mut self) -> Option<CompactInstruction> {
        let instr = CompactInstruction::decode(&self.bytecode, self.pc)?;
        self.pc += CompactInstruction::size();
        Some(instr)
    }
    
    /// Връща bytecode reader за директно декодиране
    #[inline(always)]
    pub fn reader(&self) -> BytecodeReader {
        BytecodeReader::new(&self.bytecode)
    }
    
    /// Връща reader от текущата позиция
    #[inline(always)]
    pub fn reader_from_pc(&self) -> BytecodeReader {
        let mut reader = BytecodeReader::new(&self.bytecode);
        reader.set_offset(self.pc);
        reader
    }
    
    /// Push стойност на стека
    #[inline(always)]
    pub fn push(&mut self, value: ZharValue) {
        self.stack.push(value);
    }
    
    /// Pop стойност от стека
    #[inline(always)]
    pub fn pop(&mut self) -> Option<ZharValue> {
        self.stack.pop()
    }
    
    /// Peek на стека без премахване
    #[inline(always)]
    pub fn peek(&self) -> Option<&ZharValue> {
        self.stack.last()
    }
    
    /// Чете u8 операнд от текущата инструкция
    #[inline(always)]
    pub fn read_u8(&mut self) -> Option<u8> {
        let instr = self.decode_current()?;
        self.pc += CompactInstruction::size();
        Some(instr.operand() as u8)
    }
    
    /// Чете u16 операнд от текущата инструкция
    #[inline(always)]
    pub fn read_u16(&mut self) -> Option<u16> {
        let instr = self.decode_current()?;
        self.pc += CompactInstruction::size();
        Some(instr.operand() as u16)
    }
    
    /// Чете u32 операнд от текущата инструкция
    #[inline(always)]
    pub fn read_u32(&mut self) -> Option<u32> {
        let instr = self.decode_current()?;
        self.pc += CompactInstruction::size();
        Some(instr.operand())
    }
    
    /// Проверява дали има още инструкции
    #[inline(always)]
    pub fn has_more(&self) -> bool {
        self.pc + CompactInstruction::size() <= self.bytecode.len()
    }
    
    /// Размер на стека
    #[inline(always)]
    pub fn stack_size(&self) -> usize {
        self.stack.len()
    }
    
    /// Брой инструкции в bytecode
    #[inline(always)]
    pub fn instruction_count(&self) -> usize {
        self.bytecode.len() / CompactInstruction::size()
    }
}

