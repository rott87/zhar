use pyo3::prelude::*;
use crate::types::ZharValue;
use crate::instruction::{Instruction, Opcode};
use crate::memory::MemoryPool;
use std::collections::HashMap;

/// ЖАР Frame с оптимизации в Rust
#[pyclass]
pub struct RustFrame {
    // Bytecode и константи
    #[pyo3(get)]
    pub instructions: Vec<Instruction>,
    #[pyo3(get)]
    pub constants: Vec<String>,  // JSON serialized values
    #[pyo3(get)]
    pub names: Vec<String>,
    
    // Execution state
    #[pyo3(get, set)]
    pub ip: usize,  // Instruction pointer
    
    // Stack с предалокиран размер
    stack: Vec<ZharValue>,
    
    // Variables
    locals: HashMap<String, ZharValue>,
    globals: HashMap<String, ZharValue>,
    
    // Source info
    #[pyo3(get, set)]
    pub source_file: String,
    #[pyo3(get, set)]
    pub current_line: u32,
    
    // Performance tracking
    instructions_executed: usize,
    memory_pool: Option<Box<MemoryPool>>,
}

#[pymethods]
impl RustFrame {
    #[new]
    pub fn new(
        instructions: Vec<Instruction>,
        constants: Vec<String>,
        names: Vec<String>,
    ) -> Self {
        Self {
            instructions,
            constants,
            names,
            ip: 0,
            stack: Vec::with_capacity(256), // Pre-allocate stack
            locals: HashMap::new(),
            globals: HashMap::new(),
            source_file: "<unknown>".to_string(),
            current_line: 1,
            instructions_executed: 0,
            memory_pool: Some(Box::new(MemoryPool::new())),
        }
    }
    
    /// Добавя стойност на стека
    pub fn push(&mut self, value: &PyAny) -> PyResult<()> {
        let zhar_value = ZharValue::from_python(value)?;
        self.stack.push(zhar_value);
        Ok(())
    }
    
    /// Взима стойност от стека
    pub fn pop(&mut self, py: Python) -> PyResult<PyObject> {
        if let Some(value) = self.stack.pop() {
            value.to_python(py)
        } else {
            Err(PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
                "Stack underflow"
            ))
        }
    }
    
    /// Размер на стека
    pub fn stack_size(&self) -> usize {
        self.stack.len()
    }
    
    /// Peek на стека без премахване
    pub fn peek(&self, py: Python) -> PyResult<PyObject> {
        if let Some(value) = self.stack.last() {
            value.to_python(py)
        } else {
            Err(PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(
                "Stack is empty"
            ))
        }
    }
    
    /// Зарежда локална променлива
    pub fn load_local(&mut self, name: &str, py: Python) -> PyResult<PyObject> {
        if let Some(value) = self.locals.get(name) {
            value.to_python(py)
        } else {
            Err(PyErr::new::<pyo3::exceptions::PyNameError, _>(
                format!("Local variable '{}' not found", name)
            ))
        }
    }
    
    /// Съхранява локална променлива
    pub fn store_local(&mut self, name: &str, value: &PyAny) -> PyResult<()> {
        let zhar_value = ZharValue::from_python(value)?;
        self.locals.insert(name.to_string(), zhar_value);
        Ok(())
    }
    
    /// Зарежда глобална променлива
    pub fn load_global(&mut self, name: &str, py: Python) -> PyResult<PyObject> {
        if let Some(value) = self.globals.get(name) {
            value.to_python(py)
        } else {
            Err(PyErr::new::<pyo3::exceptions::PyNameError, _>(
                format!("Global variable '{}' not found", name)
            ))
        }
    }
    
    /// Съхранява глобална променлива
    pub fn store_global(&mut self, name: &str, value: &PyAny) -> PyResult<()> {
        let zhar_value = ZharValue::from_python(value)?;
        self.globals.insert(name.to_string(), zhar_value);
        Ok(())
    }
    
    /// Изпълнява една инструкция (за debugging)
    pub fn step(&mut self) -> PyResult<bool> {
        if self.ip >= self.instructions.len() {
            return Ok(false); // End of execution
        }
        
        let instruction = &self.instructions[self.ip].clone();
        self.ip += 1;
        self.instructions_executed += 1;
        
        let opcode = instruction.to_opcode()?;
        
        match opcode {
            Opcode::LoadConst => {
                if let Some(arg) = instruction.arg {
                    if let Some(const_json) = self.constants.get(arg as usize) {
                        let value: serde_json::Value = serde_json::from_str(const_json)
                            .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(
                                format!("Invalid constant: {}", e)
                            ))?;
                        
                        let zhar_value = json_to_zhar_value(&value)?;
                        self.stack.push(zhar_value);
                    }
                }
            },
            
            Opcode::LoadName => {
                if let Some(arg) = instruction.arg {
                    if let Some(name) = self.names.get(arg as usize) {
                        // Търсим в locals, след това в globals
                        if let Some(value) = self.locals.get(name).cloned() {
                            self.stack.push(value);
                        } else if let Some(value) = self.globals.get(name).cloned() {
                            self.stack.push(value);
                        } else {
                            return Err(PyErr::new::<pyo3::exceptions::PyNameError, _>(
                                format!("Name '{}' is not defined", name)
                            ));
                        }
                    }
                }
            },
            
            Opcode::StoreName => {
                if let Some(arg) = instruction.arg {
                    if let Some(name) = self.names.get(arg as usize) {
                        if let Some(value) = self.stack.pop() {
                            self.locals.insert(name.clone(), value);
                        }
                    }
                }
            },
            
            Opcode::BinaryAdd => {
                if let (Some(b), Some(a)) = (self.stack.pop(), self.stack.pop()) {
                    let result = self.binary_add(a, b)?;
                    self.stack.push(result);
                }
            },
            
            Opcode::BinarySub => {
                if let (Some(b), Some(a)) = (self.stack.pop(), self.stack.pop()) {
                    let result = self.binary_sub(a, b)?;
                    self.stack.push(result);
                }
            },
            
            _ => {
                return Err(PyErr::new::<pyo3::exceptions::PyNotImplementedError, _>(
                    format!("Opcode {:?} not implemented in Rust frame", opcode)
                ));
            }
        }
        
        Ok(true) // Continue execution
    }
    
    /// Статистики на frame-а
    pub fn stats(&self) -> HashMap<String, usize> {
        let mut stats = HashMap::new();
        stats.insert("instructions_executed".to_string(), self.instructions_executed);
        stats.insert("stack_size".to_string(), self.stack.len());
        stats.insert("locals_count".to_string(), self.locals.len());
        stats.insert("globals_count".to_string(), self.globals.len());
        
        if let Some(ref pool) = self.memory_pool {
            stats.extend(pool.stats());
        }
        
        stats
    }
    
    /// Reset на frame-а
    pub fn reset(&mut self) {
        self.ip = 0;
        self.stack.clear();
        self.locals.clear();
        // Note: не изчистваме globals - те са споделени
        self.instructions_executed = 0;
        self.current_line = 1;
        
        if let Some(ref mut pool) = self.memory_pool {
            pool.clear_temp();
        }
    }
}

impl RustFrame {
    /// Оптимизирано събиране
    fn binary_add(&self, a: ZharValue, b: ZharValue) -> PyResult<ZharValue> {
        match (a, b) {
            (ZharValue::Int(a), ZharValue::Int(b)) => {
                Ok(ZharValue::Int(a.saturating_add(b)))
            },
            (ZharValue::Float(a), ZharValue::Float(b)) => {
                Ok(ZharValue::Float(a + b))
            },
            (ZharValue::Int(a), ZharValue::Float(b)) => {
                Ok(ZharValue::Float(a as f64 + b))
            },
            (ZharValue::Float(a), ZharValue::Int(b)) => {
                Ok(ZharValue::Float(a + b as f64))
            },
            (ZharValue::String(a), ZharValue::String(b)) => {
                Ok(ZharValue::String(a + &b))
            },
            (ZharValue::List(mut a), ZharValue::List(b)) => {
                a.extend(b);
                Ok(ZharValue::List(a))
            },
            _ => Err(PyErr::new::<pyo3::exceptions::PyTypeError, _>(
                format!("Cannot add {:?} and {:?}", a.type_name(), b.type_name())
            ))
        }
    }
    
    /// Оптимизирано изваждане
    fn binary_sub(&self, a: ZharValue, b: ZharValue) -> PyResult<ZharValue> {
        match (a, b) {
            (ZharValue::Int(a), ZharValue::Int(b)) => {
                Ok(ZharValue::Int(a.saturating_sub(b)))
            },
            (ZharValue::Float(a), ZharValue::Float(b)) => {
                Ok(ZharValue::Float(a - b))
            },
            (ZharValue::Int(a), ZharValue::Float(b)) => {
                Ok(ZharValue::Float(a as f64 - b))
            },
            (ZharValue::Float(a), ZharValue::Int(b)) => {
                Ok(ZharValue::Float(a - b as f64))
            },
            _ => Err(PyErr::new::<pyo3::exceptions::PyTypeError, _>(
                format!("Cannot subtract {:?} from {:?}", b.type_name(), a.type_name())
            ))
        }
    }
}

// Helper function
fn json_to_zhar_value(json: &serde_json::Value) -> PyResult<ZharValue> {
    match json {
        serde_json::Value::Null => Ok(ZharValue::Null),
        serde_json::Value::Bool(b) => Ok(ZharValue::Bool(*b)),
        serde_json::Value::Number(n) => {
            if let Some(i) = n.as_i64() {
                Ok(ZharValue::Int(i))
            } else if let Some(f) = n.as_f64() {
                Ok(ZharValue::Float(f))
            } else {
                Ok(ZharValue::String(n.to_string()))
            }
        },
        serde_json::Value::String(s) => Ok(ZharValue::String(s.clone())),
        serde_json::Value::Array(arr) => {
            let mut items = Vec::new();
            for item in arr {
                items.push(json_to_zhar_value(item)?);
            }
            Ok(ZharValue::List(items))
        },
        serde_json::Value::Object(obj) => {
            let mut map = HashMap::new();
            for (key, value) in obj {
                map.insert(key.clone(), json_to_zhar_value(value)?);
            }
            Ok(ZharValue::Dict(map))
        }
    }
}