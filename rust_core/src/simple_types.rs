use pyo3::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::fmt;

/// ЖАР стойности представени ефективно в Rust
#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum ZharValue {
    Null,
    Bool(bool),
    Int(i64),
    Float(f64),
    String(String),
    List(Vec<ZharValue>),
    Dict(HashMap<String, ZharValue>),
    Function(ZharFunction),
}

impl fmt::Display for ZharValue {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ZharValue::Null => write!(f, "null"),
            ZharValue::Bool(b) => write!(f, "{}", b),
            ZharValue::Int(i) => write!(f, "{}", i),
            ZharValue::Float(fl) => write!(f, "{}", fl),
            ZharValue::String(s) => write!(f, "{}", s),
            ZharValue::List(items) => {
                let strs: Vec<String> = items.iter().map(|v| format!("{}", v)).collect();
                write!(f, "[{}]", strs.join(", "))
            },
            ZharValue::Dict(dict) => {
                let strs: Vec<String> = dict.iter().map(|(k, v)| format!("{}: {}", k, v)).collect();
                write!(f, "{{{}}}", strs.join(", "))
            },
            ZharValue::Function(func) => {
                write!(f, "function {}({})", func.name, func.args.join(", "))
            }
        }
    }
}

impl ZharValue {
    /// Type checking
    pub fn type_name(&self) -> &'static str {
        match self {
            ZharValue::Null => "null",
            ZharValue::Bool(_) => "bool",
            ZharValue::Int(_) => "int",
            ZharValue::Float(_) => "float",
            ZharValue::String(_) => "string",
            ZharValue::List(_) => "list",
            ZharValue::Dict(_) => "dict",
            ZharValue::Function(_) => "function",
        }
    }
    
    /// Truth testing (за условни конструкции)
    pub fn is_truthy(&self) -> bool {
        match self {
            ZharValue::Null => false,
            ZharValue::Bool(b) => *b,
            ZharValue::Int(i) => *i != 0,
            ZharValue::Float(f) => *f != 0.0,
            ZharValue::String(s) => !s.is_empty(),
            ZharValue::List(l) => !l.is_empty(),
            ZharValue::Dict(d) => !d.is_empty(),
            ZharValue::Function(_) => true,
        }
    }
}

/// ЖАР функция
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ZharFunction {
    pub name: String,
    pub args: Vec<String>,
    pub code: Vec<u8>,  // Bytecode
    pub is_native: bool,
}

/// ЖАР обект с metadata
#[pyclass]
#[derive(Debug, Clone)]
pub struct ZharObject {
    #[pyo3(get, set)]
    pub value: String,  // JSON serialized ZharValue
    #[pyo3(get, set)]
    pub type_name: String,
    #[pyo3(get, set)]
    pub metadata: HashMap<String, String>,
}

#[pymethods]
impl ZharObject {
    #[new]
    pub fn new(value: &str, type_name: &str) -> Self {
        Self {
            value: value.to_string(),
            type_name: type_name.to_string(),
            metadata: HashMap::new(),
        }
    }
    
    /// Размер на обекта в байтове (приблизително)
    pub fn size_bytes(&self) -> usize {
        self.value.len() + self.type_name.len() + 
        self.metadata.iter().map(|(k, v)| k.len() + v.len()).sum::<usize>()
    }

    /// String представяне
    pub fn __str__(&self) -> String {
        format!("ZharObject(type={}, value={})", self.type_name, self.value)
    }
}