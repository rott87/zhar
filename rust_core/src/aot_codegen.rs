//! Code generation за AOT компилация чрез Cranelift
//!
//! Този модул генерира native машинен код от типизиран IR.

#[cfg(feature = "jit")]
use serde_json::Value as JsonValue;

use crate::error::{ZharError, ZharResult};

/// Генерира native код от IR данни
#[cfg(feature = "jit")]
pub fn generate_native_code(
    ir_json: &JsonValue,
    optimize: bool,
) -> ZharResult<Vec<u8>> {
    // Парсирай IR структурата
    let _main_chunk = ir_json.get("main_chunk")
        .and_then(|v| v.as_array())
        .ok_or_else(|| ZharError::runtime("Липсва main_chunk в IR".to_string()))?;
    
    // Парсирай IR инструкции
    let instructions = parse_ir_instructions(ir_json)?;
    
    // Използвай Cranelift за генериране на native код
    use crate::aot_cranelift::generate_with_cranelift;
    generate_with_cranelift(&instructions, optimize)
}

/// Парсира IR инструкции от JSON
#[cfg(feature = "jit")]
fn parse_ir_instructions(ir_json: &JsonValue) -> ZharResult<Vec<IRInstruction>> {
    let main_chunk = ir_json.get("main_chunk")
        .and_then(|v| v.as_array())
        .ok_or_else(|| ZharError::runtime("Липсва main_chunk в IR".to_string()))?;
    
    let mut instructions = Vec::new();
    
    for instr_json in main_chunk {
        if let Some(instr_obj) = instr_json.as_object() {
            let op = instr_obj.get("op")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            
            let arg = instr_obj.get("arg").cloned();
            let line = instr_obj.get("line")
                .and_then(|v| v.as_u64())
                .map(|v| v as usize);
            
            instructions.push(IRInstruction { op, arg, line });
        }
    }
    
    Ok(instructions)
}

/// IR инструкция (опростена версия)
#[cfg(feature = "jit")]
#[derive(Debug, Clone)]
pub(crate) struct IRInstruction {
    pub op: String,
    pub arg: Option<JsonValue>,
    #[allow(dead_code)] // Използва се в JIT компилацията
    pub line: Option<usize>,
}

