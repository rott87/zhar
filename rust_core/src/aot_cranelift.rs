//! Cranelift интеграция за AOT код генерация
//!
//! Този модул генерира native машинен код чрез Cranelift от IR инструкции.

#[cfg(feature = "jit")]
use cranelift_codegen::{
    ir::{self, Function, InstBuilder, Signature, AbiParam, UserFuncName, types},
    settings::{self, Configurable},
    Context,
};
#[cfg(feature = "jit")]
use cranelift_frontend::{FunctionBuilder, FunctionBuilderContext};
#[cfg(feature = "jit")]
use target_lexicon::Triple;

#[cfg(feature = "jit")]
use crate::error::{ZharError, ZharResult};

/// Генерира native код чрез Cranelift
#[cfg(feature = "jit")]
pub fn generate_with_cranelift(
    instructions: &[super::aot_codegen::IRInstruction],
    optimize: bool,
) -> ZharResult<Vec<u8>> {
    // Инициализирай Cranelift settings
    let mut flag_builder = settings::builder();
    flag_builder.set("opt_level", if optimize { "speed" } else { "none" })
        .map_err(|e| ZharError::runtime(format!("Не може да се конфигурира opt_level: {}", e)))?;
    flag_builder.set("enable_verifier", "true")
        .map_err(|e| ZharError::runtime(format!("Не може да се конфигурира verifier: {}", e)))?;
    
    let flags = settings::Flags::new(flag_builder);
    
    // Определи ISA за текущата платформа
    let triple = Triple::host();
    let isa_builder = cranelift_codegen::isa::lookup(triple)
        .map_err(|e| ZharError::runtime(format!("Не може да се създаде ISA builder: {}", e)))?;
    let isa = isa_builder.finish(flags)
        .map_err(|e| ZharError::runtime(format!("Не може да се завърши ISA: {}", e)))?;
    
    // Създай Cranelift функция
    let func = create_cranelift_function(instructions)?;
    
    // Компилирай функцията
    let mut ctx = Context::new();
    ctx.func = func;
    
    // За сега връщаме празен binary
    // В бъдеще ще извлечем native код чрез JIT module или object module
    // TODO: Извлечи native код от компилираната функция
    // Това изисква или JITModule (за runtime execution) или ObjectModule (за AOT)
    let _ = isa; // Suppress unused warning
    Ok(vec![])
}

/// Създава Cranelift функция от IR инструкции
#[cfg(feature = "jit")]
fn create_cranelift_function(
    instructions: &[super::aot_codegen::IRInstruction],
) -> ZharResult<Function> {
    // Създай сигнатура: main() -> i64
    // Използвай SystemV calling convention (стандарт за Linux/macOS)
    use cranelift_codegen::ir::CallConv;
    let mut sig = Signature::new(CallConv::SystemV);
    sig.returns.push(AbiParam::new(types::I64));
    
    let mut func = Function::with_name_signature(UserFuncName::testcase("main"), sig);
    
    // Създай builder за генериране на инструкции
    let mut builder_ctx = FunctionBuilderContext::new();
    let mut builder = FunctionBuilder::new(&mut func, &mut builder_ctx);
    
    // Създай entry block
    let entry_block = builder.create_block();
    builder.append_block_params_for_function_params(entry_block);
    builder.switch_to_block(entry_block);
    builder.seal_block(entry_block);
    
    // Симулирай стек за стойности
    let mut stack: Vec<ir::Value> = Vec::new();
    
    // Генерирай инструкции
    for instr in instructions {
        match instr.op.as_str() {
            "PUSH_NUMBER" => {
                // Извлечи числото от аргумента
                if let Some(arg) = &instr.arg {
                    if let Some(num) = arg.as_f64() {
                        let val = builder.ins().iconst(types::I64, num as i64);
                        stack.push(val);
                    } else if let Some(num) = arg.as_i64() {
                        let val = builder.ins().iconst(types::I64, num);
                        stack.push(val);
                    }
                }
            }
            "ADD" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let sum = builder.ins().iadd(a, b);
                    stack.push(sum);
                }
            }
            "SUB" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let diff = builder.ins().isub(a, b);
                    stack.push(diff);
                }
            }
            "MUL" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let prod = builder.ins().imul(a, b);
                    stack.push(prod);
                }
            }
            "DIV" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let quot = builder.ins().sdiv(a, b);
                    stack.push(quot);
                }
            }
            _ => {
                // Неподдържана инструкция - пропусни за сега
            }
        }
    }
    
    // Върни резултата (ако има такъв)
    if let Some(result) = stack.pop() {
        builder.ins().return_(&[result]);
    } else {
        // Върни 0 ако няма резултат
        let zero = builder.ins().iconst(types::I64, 0);
        builder.ins().return_(&[zero]);
    }
    
    builder.finalize();
    
    Ok(func)
}
