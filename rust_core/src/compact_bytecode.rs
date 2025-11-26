//! Компактен bytecode формат за максимална производителност
//!
//! Формат: u8 opcode + u32 operand (5 байта общо)
//! - Инструкции без операнд: opcode + 0 (5 байта, но може да се оптимизира)
//! - Инструкции с операнд: opcode + operand (5 байта)
//!
//! Това позволява:
//! - Плътен bytecode без padding
//! - Бързо декодиране с минимални алокации
//! - Директно изпълнение от &[u8] buffer

use crate::instruction::Opcode;

/// Компактна инструкция - 5 байта (u8 opcode + u32 operand)
#[repr(C, packed)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct CompactInstruction {
    pub opcode: u8,
    pub operand: u32,
}

impl CompactInstruction {
    /// Създава нова инструкция
    #[inline(always)]
    pub fn new(opcode: Opcode, operand: u32) -> Self {
        Self {
            opcode: opcode.to_u8(),
            operand,
        }
    }
    
    /// Създава инструкция без операнд
    #[inline(always)]
    pub fn new_no_arg(opcode: Opcode) -> Self {
        Self {
            opcode: opcode.to_u8(),
            operand: 0,
        }
    }
    
    /// Декодира от bytecode buffer
    #[inline(always)]
    pub fn decode(bytes: &[u8], offset: usize) -> Option<Self> {
        if offset + 5 > bytes.len() {
            return None;
        }
        
        let opcode = bytes[offset];
        let operand = u32::from_le_bytes([
            bytes[offset + 1],
            bytes[offset + 2],
            bytes[offset + 3],
            bytes[offset + 4],
        ]);
        
        Some(Self { opcode, operand })
    }
    
    /// Кодира в bytecode buffer
    #[inline(always)]
    pub fn encode(&self, bytes: &mut [u8], offset: usize) {
        bytes[offset] = self.opcode;
        bytes[offset + 1..offset + 5].copy_from_slice(&self.operand.to_le_bytes());
    }
    
    /// Връща opcode като enum
    #[inline(always)]
    pub fn opcode(&self) -> Option<Opcode> {
        Opcode::from_u8(self.opcode)
    }
    
    /// Връща операнда
    #[inline(always)]
    pub fn operand(&self) -> u32 {
        self.operand
    }
    
    /// Размер в байтове (винаги 5)
    #[inline(always)]
    pub const fn size() -> usize {
        5
    }
}

/// Bytecode buffer - плътен масив от инструкции
pub struct BytecodeBuffer {
    data: Vec<u8>,
}

impl BytecodeBuffer {
    /// Създава нов празен buffer
    pub fn new() -> Self {
        Self {
            data: Vec::new(),
        }
    }
    
    /// Създава buffer с предварително заделена памет
    pub fn with_capacity(capacity: usize) -> Self {
        Self {
            data: Vec::with_capacity(capacity * CompactInstruction::size()),
        }
    }
    
    /// Добавя инструкция
    pub fn push(&mut self, instr: CompactInstruction) {
        let offset = self.data.len();
        self.data.resize(offset + CompactInstruction::size(), 0);
        instr.encode(&mut self.data, offset);
    }
    
    /// Връща reference към суровите байтове
    pub fn as_bytes(&self) -> &[u8] {
        &self.data
    }
    
    /// Брой инструкции
    pub fn len(&self) -> usize {
        self.data.len() / CompactInstruction::size()
    }
    
    /// Дали е празен
    pub fn is_empty(&self) -> bool {
        self.data.is_empty()
    }
    
    /// Декодира инструкция на даден индекс
    #[inline(always)]
    pub fn get(&self, index: usize) -> Option<CompactInstruction> {
        let offset = index * CompactInstruction::size();
        CompactInstruction::decode(&self.data, offset)
    }
    
    /// Итератор върху инструкциите
    pub fn iter(&self) -> BytecodeIterator<'_> {
        BytecodeIterator {
            data: &self.data,
            offset: 0,
        }
    }
}

impl Default for BytecodeBuffer {
    fn default() -> Self {
        Self::new()
    }
}

/// Итератор върху bytecode инструкции
pub struct BytecodeIterator<'a> {
    data: &'a [u8],
    offset: usize,
}

impl<'a> Iterator for BytecodeIterator<'a> {
    type Item = CompactInstruction;
    
    #[inline(always)]
    fn next(&mut self) -> Option<Self::Item> {
        if self.offset + CompactInstruction::size() > self.data.len() {
            return None;
        }
        
        let instr = CompactInstruction::decode(self.data, self.offset)?;
        self.offset += CompactInstruction::size();
        Some(instr)
    }
}

/// Директно декодиране от &[u8] buffer
/// 
/// Това е най-бързият начин за изпълнение - без intermedia структури
pub struct BytecodeReader<'a> {
    data: &'a [u8],
    offset: usize,
}

impl<'a> BytecodeReader<'a> {
    /// Създава reader от bytecode buffer
    #[inline(always)]
    pub fn new(data: &'a [u8]) -> Self {
        Self {
            data,
            offset: 0,
        }
    }
    
    /// Чете следващата инструкция
    #[inline(always)]
    pub fn next(&mut self) -> Option<CompactInstruction> {
        if self.offset + CompactInstruction::size() > self.data.len() {
            return None;
        }
        
        let instr = CompactInstruction::decode(self.data, self.offset)?;
        self.offset += CompactInstruction::size();
        Some(instr)
    }
    
    /// Връща текущия offset
    #[inline(always)]
    pub fn offset(&self) -> usize {
        self.offset
    }
    
    /// Задава offset (за jumps)
    #[inline(always)]
    pub fn set_offset(&mut self, offset: usize) {
        self.offset = offset;
    }
    
    /// Дали има още инструкции
    #[inline(always)]
    pub fn has_more(&self) -> bool {
        self.offset + CompactInstruction::size() <= self.data.len()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_compact_instruction() {
        let instr = CompactInstruction::new(Opcode::LoadConst, 42);
        assert_eq!(instr.opcode(), Some(Opcode::LoadConst));
        assert_eq!(instr.operand(), 42);
    }
    
    #[test]
    fn test_bytecode_buffer() {
        let mut buffer = BytecodeBuffer::new();
        buffer.push(CompactInstruction::new(Opcode::LoadConst, 1));
        buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
        
        assert_eq!(buffer.len(), 2);
        assert_eq!(buffer.get(0).unwrap().opcode(), Some(Opcode::LoadConst));
        assert_eq!(buffer.get(1).unwrap().opcode(), Some(Opcode::BinaryAdd));
    }
    
    #[test]
    fn test_bytecode_reader() {
        let mut buffer = BytecodeBuffer::new();
        buffer.push(CompactInstruction::new(Opcode::LoadConst, 1));
        buffer.push(CompactInstruction::new_no_arg(Opcode::BinaryAdd));
        
        let mut reader = BytecodeReader::new(buffer.as_bytes());
        assert_eq!(reader.next().unwrap().opcode(), Some(Opcode::LoadConst));
        assert_eq!(reader.next().unwrap().opcode(), Some(Opcode::BinaryAdd));
        assert!(reader.next().is_none());
    }
}

