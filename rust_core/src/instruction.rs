use pyo3::prelude::*;
use serde::{Deserialize, Serialize};
use std::fmt;

/// ЖАР bytecode инструкция
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum Opcode {
    // Stack операции
    LoadConst,
    LoadName,
    StoreName,
    LoadGlobal,
    StoreGlobal,
    
    // Аритметични операции
    BinaryAdd,
    BinarySub,
    BinaryMul,
    BinaryDiv,
    BinaryMod,
    BinaryPow,
    
    // Сравнения
    CompareOp,
    UnaryNot,
    
    // Control flow
    Jump,
    JumpIfFalse,
    
    // Функции
    MakeFunction,
    Call,
    CallFunction,
    Return,
    
    // I/O
    Print,
    
    // Списъци и речници
    BuildList,
    BuildDict,
    BinarySubscr,
    SliceSubscr,
    
    // Итератори
    GetIter,
    ForIter,
    
    // Stack manipulation
    DupTop,
    PopTop,
    
    // Rust-специфични оптимизации
    FastAdd,
    FastMul,
    FastCompare,
}

impl Opcode {
    /// Дали инструкцията има аргумент
    pub fn has_arg(&self) -> bool {
        match self {
            Opcode::LoadConst | Opcode::LoadName | Opcode::StoreName |
            Opcode::LoadGlobal | Opcode::StoreGlobal |
            Opcode::Jump | Opcode::JumpIfFalse | Opcode::MakeFunction |
            Opcode::Call | Opcode::CallFunction | Opcode::BuildList | Opcode::BuildDict |
            Opcode::ForIter => true,
            _ => false,
        }
    }
    
    /// Конвертира от u8 към Opcode
    pub fn from_u8(value: u8) -> Option<Self> {
        match value {
            0 => Some(Opcode::LoadConst),
            1 => Some(Opcode::LoadName),
            2 => Some(Opcode::StoreName),
            3 => Some(Opcode::LoadGlobal),
            4 => Some(Opcode::StoreGlobal),
            10 => Some(Opcode::BinaryAdd),
            11 => Some(Opcode::BinarySub),
            12 => Some(Opcode::BinaryMul),
            13 => Some(Opcode::BinaryDiv),
            14 => Some(Opcode::BinaryMod),
            15 => Some(Opcode::BinaryPow),
            20 => Some(Opcode::CompareOp),
            21 => Some(Opcode::UnaryNot),
            30 => Some(Opcode::Jump),
            31 => Some(Opcode::JumpIfFalse),
            40 => Some(Opcode::MakeFunction),
            41 => Some(Opcode::Call),
            42 => Some(Opcode::CallFunction),
            43 => Some(Opcode::Return),
            50 => Some(Opcode::Print),
            60 => Some(Opcode::BuildList),
            61 => Some(Opcode::BuildDict),
            62 => Some(Opcode::BinarySubscr),
            63 => Some(Opcode::SliceSubscr),
            70 => Some(Opcode::GetIter),
            71 => Some(Opcode::ForIter),
            80 => Some(Opcode::DupTop),
            81 => Some(Opcode::PopTop),
            90 => Some(Opcode::FastAdd),
            91 => Some(Opcode::FastMul),
            92 => Some(Opcode::FastCompare),
            _ => None,
        }
    }

    /// Конвертира към u8
    pub fn to_u8(&self) -> u8 {
        match self {
            Opcode::LoadConst => 0,
            Opcode::LoadName => 1,
            Opcode::StoreName => 2,
            Opcode::LoadGlobal => 3,
            Opcode::StoreGlobal => 4,
            Opcode::BinaryAdd => 10,
            Opcode::BinarySub => 11,
            Opcode::BinaryMul => 12,
            Opcode::BinaryDiv => 13,
            Opcode::BinaryMod => 14,
            Opcode::BinaryPow => 15,
            Opcode::CompareOp => 20,
            Opcode::UnaryNot => 21,
            Opcode::Jump => 30,
            Opcode::JumpIfFalse => 31,
            Opcode::MakeFunction => 40,
            Opcode::Call => 41,
            Opcode::CallFunction => 42,
            Opcode::Return => 43,
            Opcode::Print => 50,
            Opcode::BuildList => 60,
            Opcode::BuildDict => 61,
            Opcode::BinarySubscr => 62,
            Opcode::SliceSubscr => 63,
            Opcode::GetIter => 70,
            Opcode::ForIter => 71,
            Opcode::DupTop => 80,
            Opcode::PopTop => 81,
            Opcode::FastAdd => 90,
            Opcode::FastMul => 91,
            Opcode::FastCompare => 92,
        }
    }

    /// Конвертира от string (за compatibility с Python)
    pub fn from_str(s: &str) -> Option<Self> {
        match s {
            "LOAD_CONST" => Some(Opcode::LoadConst),
            "LOAD_NAME" => Some(Opcode::LoadName),
            "STORE_NAME" => Some(Opcode::StoreName),
            "LOAD_GLOBAL" => Some(Opcode::LoadGlobal),
            "STORE_GLOBAL" => Some(Opcode::StoreGlobal),
            "BINARY_ADD" => Some(Opcode::BinaryAdd),
            "BINARY_SUB" => Some(Opcode::BinarySub),
            "BINARY_MUL" => Some(Opcode::BinaryMul),
            "BINARY_DIV" => Some(Opcode::BinaryDiv),
            "BINARY_MOD" => Some(Opcode::BinaryMod),
            "BINARY_POW" => Some(Opcode::BinaryPow),
            "COMPARE_OP" => Some(Opcode::CompareOp),
            "UNARY_NOT" => Some(Opcode::UnaryNot),
            "JUMP" => Some(Opcode::Jump),
            "JUMP_IF_FALSE" => Some(Opcode::JumpIfFalse),
            "MAKE_FUNCTION" => Some(Opcode::MakeFunction),
            "CALL" => Some(Opcode::Call),
            "CALL_FUNCTION" => Some(Opcode::CallFunction),
            "RETURN" => Some(Opcode::Return),
            "PRINT" => Some(Opcode::Print),
            "BUILD_LIST" => Some(Opcode::BuildList),
            "BUILD_DICT" => Some(Opcode::BuildDict),
            "BINARY_SUBSCR" => Some(Opcode::BinarySubscr),
            "SLICE_SUBSCR" => Some(Opcode::SliceSubscr),
            "GET_ITER" => Some(Opcode::GetIter),
            "FOR_ITER" => Some(Opcode::ForIter),
            "DUP_TOP" => Some(Opcode::DupTop),
            "POP_TOP" => Some(Opcode::PopTop),
            "FAST_ADD" => Some(Opcode::FastAdd),
            "FAST_MUL" => Some(Opcode::FastMul),
            "FAST_COMPARE" => Some(Opcode::FastCompare),
            _ => None,
        }
    }

    /// Конвертира към string
    pub fn to_str(&self) -> &'static str {
        match self {
            Opcode::LoadConst => "LOAD_CONST",
            Opcode::LoadName => "LOAD_NAME",
            Opcode::StoreName => "STORE_NAME",
            Opcode::LoadGlobal => "LOAD_GLOBAL",
            Opcode::StoreGlobal => "STORE_GLOBAL",
            Opcode::BinaryAdd => "BINARY_ADD",
            Opcode::BinarySub => "BINARY_SUB",
            Opcode::BinaryMul => "BINARY_MUL",
            Opcode::BinaryDiv => "BINARY_DIV",
            Opcode::BinaryMod => "BINARY_MOD",
            Opcode::BinaryPow => "BINARY_POW",
            Opcode::CompareOp => "COMPARE_OP",
            Opcode::UnaryNot => "UNARY_NOT",
            Opcode::Jump => "JUMP",
            Opcode::JumpIfFalse => "JUMP_IF_FALSE",
            Opcode::MakeFunction => "MAKE_FUNCTION",
            Opcode::Call => "CALL",
            Opcode::CallFunction => "CALL_FUNCTION",
            Opcode::Return => "RETURN",
            Opcode::Print => "PRINT",
            Opcode::BuildList => "BUILD_LIST",
            Opcode::BuildDict => "BUILD_DICT",
            Opcode::BinarySubscr => "BINARY_SUBSCR",
            Opcode::SliceSubscr => "SLICE_SUBSCR",
            Opcode::GetIter => "GET_ITER",
            Opcode::ForIter => "FOR_ITER",
            Opcode::DupTop => "DUP_TOP",
            Opcode::PopTop => "POP_TOP",
            Opcode::FastAdd => "FAST_ADD",
            Opcode::FastMul => "FAST_MUL",
            Opcode::FastCompare => "FAST_COMPARE",
        }
    }
}

impl fmt::Display for Opcode {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.to_str())
    }
}

/// Инструкция с opcode и евентуален аргумент
#[pyclass]
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Instruction {
    #[pyo3(get, set)]
    pub opcode: String,  // String за compatibility с Python
    #[pyo3(get, set)]
    pub arg: Option<i32>,
    #[pyo3(get, set)]
    pub line: usize,
}

#[pymethods]
impl Instruction {
    #[new]
    #[pyo3(signature = (opcode, arg=None))]
    pub fn new(opcode: &str, arg: Option<i32>) -> Self {
        Self {
            opcode: opcode.to_string(),
            arg,
            line: 0,
        }
    }

    /// Връща string представяне
    pub fn __str__(&self) -> String {
        if let Some(arg) = self.arg {
            format!("{}({})", self.opcode, arg)
        } else {
            self.opcode.clone()
        }
    }

    /// Сериализира в байтове
    pub fn to_bytes(&self) -> Vec<u8> {
        let mut bytes = Vec::new();
        if let Some(opcode) = Opcode::from_str(&self.opcode) {
            bytes.push(opcode.to_u8());
            if let Some(arg) = self.arg {
                bytes.extend_from_slice(&arg.to_le_bytes());
            }
        }
        bytes
    }

    /// Десериализира от байтове
    #[staticmethod]
    pub fn from_bytes(bytes: Vec<u8>) -> Option<Self> {
        if bytes.is_empty() {
            return None;
        }

        let opcode = Opcode::from_u8(bytes[0])?;
        
        let arg = if bytes.len() >= 5 {
            let arg_bytes = [bytes[1], bytes[2], bytes[3], bytes[4]];
            Some(i32::from_le_bytes(arg_bytes))
        } else {
            None
        };

        Some(Self {
            opcode: opcode.to_str().to_string(),
            arg,
            line: 0,
        })
    }

    /// Проверява дали има аргумент
    pub fn has_arg(&self) -> bool {
        self.arg.is_some()
    }

    /// Размер в байтове
    pub fn size(&self) -> usize {
        if self.has_arg() { 5 } else { 1 }
    }
}

impl fmt::Display for Instruction {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if let Some(arg) = self.arg {
            write!(f, "{}({})", self.opcode, arg)
        } else {
            write!(f, "{}", self.opcode)
        }
    }
}