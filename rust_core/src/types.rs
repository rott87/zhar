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
    
    /// Конвертира към Python обект
    pub fn to_python(&self, py: Python) -> PyResult<PyObject> {
        let json_value: serde_json::Value = serde_json::from_str(&self.value)
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(
                format!("JSON parse error: {}", e)
            ))?;
        
        // Конвертираме JSON към Python обект
        json_to_python(py, &json_value)
    }
    
    /// Създава от Python обект
    #[staticmethod]
    pub fn from_python(obj: &PyAny) -> PyResult<Self> {
        let json_value = python_to_json(obj)?;
        let value = serde_json::to_string(&json_value)
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(
                format!("JSON serialize error: {}", e)
            ))?;
        
        let type_name = obj.get_type().name()?.to_string();
        
        Ok(Self::new(&value, &type_name))
    }
    
    /// Размер на обекта в байтове (приблизително)
    pub fn size_bytes(&self) -> usize {
        self.value.len() + self.type_name.len() + 
        self.metadata.iter().map(|(k, v)| k.len() + v.len()).sum::<usize>()
    }
}

impl ZharValue {
    /// Конвертира към Python обект
    pub fn to_python(&self, py: Python) -> PyResult<PyObject> {
        match self {
            ZharValue::Null => Ok(py.None()),
            ZharValue::Bool(b) => Ok(b.to_object(py)),
            ZharValue::Int(i) => Ok(i.to_object(py)),
            ZharValue::Float(f) => Ok(f.to_object(py)),
            ZharValue::String(s) => Ok(s.to_object(py)),
            ZharValue::List(items) => {
                let py_list = pyo3::types::PyList::empty(py);
                for item in items {
                    py_list.append(item.to_python(py)?)?;
                }
                Ok(py_list.to_object(py))
            },
            ZharValue::Dict(dict) => {
                let py_dict = pyo3::types::PyDict::new(py);
                for (key, value) in dict {
                    py_dict.set_item(key, value.to_python(py)?)?;
                }
                Ok(py_dict.to_object(py))
            },
            ZharValue::Function(_) => {
                // За функции връщаме placeholder
                Ok(format!("<ZharFunction>").to_object(py))
            }
        }
    }
    
    /// Създава от Python обект
    pub fn from_python(obj: &PyAny) -> PyResult<Self> {
        if obj.is_none() {
            Ok(ZharValue::Null)
        } else if let Ok(b) = obj.extract::<bool>() {
            Ok(ZharValue::Bool(b))
        } else if let Ok(i) = obj.extract::<i64>() {
            Ok(ZharValue::Int(i))
        } else if let Ok(f) = obj.extract::<f64>() {
            Ok(ZharValue::Float(f))
        } else if let Ok(s) = obj.extract::<String>() {
            Ok(ZharValue::String(s))
        } else if let Ok(list) = obj.downcast::<pyo3::types::PyList>() {
            let mut items = Vec::new();
            for item in list.iter() {
                items.push(ZharValue::from_python(item)?);
            }
            Ok(ZharValue::List(items))
        } else if let Ok(dict) = obj.downcast::<pyo3::types::PyDict>() {
            let mut map = HashMap::new();
            for (key, value) in dict.iter() {
                let key_str = key.extract::<String>()?;
                map.insert(key_str, ZharValue::from_python(value)?);
            }
            Ok(ZharValue::Dict(map))
        } else {
            // Fallback - конвертираме към string
            Ok(ZharValue::String(format!("{}", obj)))
        }
    }
    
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

// Helper functions за JSON конверсии
fn json_to_python(py: Python, json: &serde_json::Value) -> PyResult<PyObject> {
    match json {
        serde_json::Value::Null => Ok(py.None()),
        serde_json::Value::Bool(b) => Ok(b.to_object(py)),
        serde_json::Value::Number(n) => {
            if let Some(i) = n.as_i64() {
                Ok(i.to_object(py))
            } else if let Some(f) = n.as_f64() {
                Ok(f.to_object(py))
            } else {
                Ok(n.to_string().to_object(py))
            }
        },
        serde_json::Value::String(s) => Ok(s.to_object(py)),
        serde_json::Value::Array(arr) => {
            let py_list = pyo3::types::PyList::empty(py);
            for item in arr {
                py_list.append(json_to_python(py, item)?)?;
            }
            Ok(py_list.to_object(py))
        },
        serde_json::Value::Object(obj) => {
            let py_dict = pyo3::types::PyDict::new(py);
            for (key, value) in obj {
                py_dict.set_item(key, json_to_python(py, value)?)?;
            }
            Ok(py_dict.to_object(py))
        }
    }
}

fn python_to_json(obj: &PyAny) -> PyResult<serde_json::Value> {
    if obj.is_none() {
        Ok(serde_json::Value::Null)
    } else if let Ok(b) = obj.extract::<bool>() {
        Ok(serde_json::Value::Bool(b))
    } else if let Ok(i) = obj.extract::<i64>() {
        Ok(serde_json::Value::Number(serde_json::Number::from(i)))
    } else if let Ok(f) = obj.extract::<f64>() {
        Ok(serde_json::Number::from_f64(f)
            .map(serde_json::Value::Number)
            .unwrap_or(serde_json::Value::Null))
    } else if let Ok(s) = obj.extract::<String>() {
        Ok(serde_json::Value::String(s))
    } else if let Ok(list) = obj.downcast::<pyo3::types::PyList>() {
        let mut arr = Vec::new();
        for item in list.iter() {
            arr.push(python_to_json(item)?);
        }
        Ok(serde_json::Value::Array(arr))
    } else if let Ok(dict) = obj.downcast::<pyo3::types::PyDict>() {
        let mut map = serde_json::Map::new();
        for (key, value) in dict.iter() {
            let key_str = key.extract::<String>()?;
            map.insert(key_str, python_to_json(value)?);
        }
        Ok(serde_json::Value::Object(map))
    } else {
        // Fallback - конвертираме към string
        Ok(serde_json::Value::String(format!("{}", obj)))
    }
}