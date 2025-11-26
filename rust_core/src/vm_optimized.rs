//! Оптимизирани версии на VM операции с намалени алокации
//! 
//! Този модул предоставя оптимизирани версии на горещите пътеки
//! които използват references вместо clone() където е възможно.

// ZharValue се импортира от types модула
use crate::types::ZharValue;
use std::collections::HashMap;

/// Оптимизирана версия на LoadConst - използва reference вместо clone
/// 
/// В production може да се използва Cow<ZharValue> или shared references
/// за да се избегне clone() в горещия път.
#[allow(dead_code)]
pub fn load_const_optimized<'a>(
    constants: &'a [ZharValue],
    const_idx: usize,
) -> Result<&'a ZharValue, String> {
    constants.get(const_idx)
        .ok_or_else(|| "Constant index out of bounds".to_string())
}

/// Оптимизирана версия на LoadGlobal - използва reference вместо clone
#[allow(dead_code)]
pub fn load_global_optimized<'a>(
    globals: &'a HashMap<String, ZharValue>,
    name: &str,
) -> Result<&'a ZharValue, String> {
    globals.get(name)
        .ok_or_else(|| format!("Undefined global variable: {}", name))
}

/// Оптимизирана версия на StoreGlobal - използва move вместо clone
#[allow(dead_code)]
pub fn store_global_optimized(
    globals: &mut HashMap<String, ZharValue>,
    name: String,  // Приема ownership вместо clone
    value: ZharValue,  // Приема ownership вместо clone
) {
    globals.insert(name, value);
}

/// Оптимизирана версия на binary operations - използва references където е възможно
#[allow(dead_code)]
pub fn binary_add_optimized(a: &ZharValue, b: &ZharValue) -> Result<ZharValue, String> {
    match (a, b) {
        (ZharValue::Int(x), ZharValue::Int(y)) => Ok(ZharValue::Int(x + y)),
        (ZharValue::Float(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x + y)),
        (ZharValue::Int(x), ZharValue::Float(y)) => Ok(ZharValue::Float(*x as f64 + y)),
        (ZharValue::Float(x), ZharValue::Int(y)) => Ok(ZharValue::Float(x + *y as f64)),
        (ZharValue::String(x), ZharValue::String(y)) => {
            // За string concatenation - използваме pre-allocated String
            let mut result = String::with_capacity(x.len() + y.len());
            result.push_str(x);
            result.push_str(y);
            Ok(ZharValue::String(result))
        },
        _ => Err("Cannot add these types".to_string()),
    }
}

/// Оптимизирана версия на binary_mul
#[allow(dead_code)]
pub fn binary_mul_optimized(a: &ZharValue, b: &ZharValue) -> Result<ZharValue, String> {
    match (a, b) {
        (ZharValue::Int(x), ZharValue::Int(y)) => Ok(ZharValue::Int(x * y)),
        (ZharValue::Float(x), ZharValue::Float(y)) => Ok(ZharValue::Float(x * y)),
        (ZharValue::Int(x), ZharValue::Float(y)) => Ok(ZharValue::Float(*x as f64 * y)),
        (ZharValue::Float(x), ZharValue::Int(y)) => Ok(ZharValue::Float(x * *y as f64)),
        _ => Err("Cannot multiply these types".to_string()),
    }
}

