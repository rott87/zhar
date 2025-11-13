//! Cranelift интеграция за AOT код генерация
//!
//! Този модул генерира native машинен код чрез Cranelift от IR инструкции.

#[cfg(feature = "jit")]
use cranelift_codegen::{
    ir::{self, Function, InstBuilder, Signature, AbiParam, UserFuncName, types},
    isa::CallConv,
    settings::{self, Configurable},
};
#[cfg(feature = "jit")]
use cranelift_frontend::{FunctionBuilder, FunctionBuilderContext, Variable};
#[cfg(feature = "jit")]
use cranelift_module::{Linkage, Module};
#[cfg(feature = "jit")]
use cranelift_object::{ObjectBuilder, ObjectModule};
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
    
    // Създай ObjectModule за AOT компилация
    let libcall_names = cranelift_module::default_libcall_names();
    let object_builder = ObjectBuilder::new(
        isa,
        "zhar_program",
        libcall_names,
    )
    .map_err(|e| ZharError::runtime(format!("Не може да се създаде ObjectBuilder: {:?}", e)))?;
    
    let mut module = ObjectModule::new(object_builder);
    let mut ctx = module.make_context();
    
    // Създай Cranelift функция
    let func = create_cranelift_function(instructions)?;
    
    // Декларирай функцията в модула
    let func_id = module.declare_function("main", Linkage::Export, &func.signature)
        .map_err(|e| ZharError::runtime(format!("Не може да се декларира функция: {:?}", e)))?;
    
    // Компилирай функцията
    ctx.func = func;
    module.define_function(func_id, &mut ctx)
        .map_err(|e| ZharError::runtime(format!("Не може да се дефинира функция: {:?}", e)))?;
    
    // Финализирай модула (ObjectModule няма finalize_definitions, директно finish)
    // Генерирай обектен файл
    let product = module.finish();
    let object_bytes = product.emit()
        .map_err(|e| ZharError::runtime(format!("Не може да се генерира обектен файл: {:?}", e)))?;
    
    // Връщаме обектния файл като native код
    // В бъдеще може да се свърже с linker за създаване на изпълним файл
    Ok(object_bytes)
}

/// Създава Cranelift функция от IR инструкции
#[cfg(feature = "jit")]
fn create_cranelift_function(
    instructions: &[super::aot_codegen::IRInstruction],
) -> ZharResult<Function> {
    // Създай сигнатура: main() -> i64
    // Използвай SystemV calling convention (стандарт за Linux/macOS)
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
    
    // Създай блокове за различни части на програмата
    // За сега използваме един основен блок, но в бъдеще ще добавим поддръжка за multiple blocks
    let mut blocks: std::collections::HashMap<usize, ir::Block> = std::collections::HashMap::new();
    blocks.insert(0, entry_block);
    
    // Симулирай стек за стойности
    let mut stack: Vec<ir::Value> = Vec::new();
    
    // Симулирай променливи (locals)
    // Използваме HashMap за mapping на имена към Cranelift locals
    let mut var_to_local: std::collections::HashMap<String, Variable> = std::collections::HashMap::new();
    let mut next_local_slot = 0;
    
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
            "MOD" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let rem = builder.ins().srem(a, b);
                    stack.push(rem);
                }
            }
            "EQ" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let eq = builder.ins().icmp(ir::condcodes::IntCC::Equal, a, b);
                    // Конвертирай boolean (i8) към i64: if eq then 1 else 0
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero = builder.ins().iconst(types::I64, 0);
                    let result = builder.ins().select(eq, one, zero);
                    stack.push(result);
                }
            }
            "NE" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let ne = builder.ins().icmp(ir::condcodes::IntCC::NotEqual, a, b);
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero = builder.ins().iconst(types::I64, 0);
                    let result = builder.ins().select(ne, one, zero);
                    stack.push(result);
                }
            }
            "LT" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let lt = builder.ins().icmp(ir::condcodes::IntCC::SignedLessThan, a, b);
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero = builder.ins().iconst(types::I64, 0);
                    let result = builder.ins().select(lt, one, zero);
                    stack.push(result);
                }
            }
            "LE" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let le = builder.ins().icmp(ir::condcodes::IntCC::SignedLessThanOrEqual, a, b);
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero = builder.ins().iconst(types::I64, 0);
                    let result = builder.ins().select(le, one, zero);
                    stack.push(result);
                }
            }
            "GT" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let gt = builder.ins().icmp(ir::condcodes::IntCC::SignedGreaterThan, a, b);
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero = builder.ins().iconst(types::I64, 0);
                    let result = builder.ins().select(gt, one, zero);
                    stack.push(result);
                }
            }
            "GE" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let ge = builder.ins().icmp(ir::condcodes::IntCC::SignedGreaterThanOrEqual, a, b);
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero = builder.ins().iconst(types::I64, 0);
                    let result = builder.ins().select(ge, one, zero);
                    stack.push(result);
                }
            }
            "PUSH_BOOLEAN" => {
                if let Some(arg) = &instr.arg {
                    if let Some(b) = arg.as_bool() {
                        let val = builder.ins().iconst(types::I64, if b { 1 } else { 0 });
                        stack.push(val);
                    }
                }
            }
            "PUSH_NULL" => {
                let null = builder.ins().iconst(types::I64, 0);
                stack.push(null);
            }
            "LOAD_VAR" => {
                // Зареди променлива от locals
                if let Some(arg) = &instr.arg {
                    if let Some(var_name) = arg.as_str() {
                        // Провери дали променливата вече има local slot
                        if let Some(&local_var) = var_to_local.get(var_name) {
                            // Зареди стойността от local slot
                            let val = builder.use_var(local_var);
                            stack.push(val);
                        } else {
                            // Променливата не е дефинирана - върни 0
                            let zero = builder.ins().iconst(types::I64, 0);
                            stack.push(zero);
                        }
                    }
                }
            }
            "STORE_VAR" => {
                // Съхрани променлива в locals
                if let Some(val) = stack.pop() {
                    if let Some(arg) = &instr.arg {
                        if let Some(var_name) = arg.as_str() {
                            // Провери дали променливата вече има local slot
                            let local_var = if let Some(&existing) = var_to_local.get(var_name) {
                                existing
                            } else {
                                // Създай нов local slot за променливата
                                // Variable се създава с from_u32
                                let new_local = Variable::from_u32(next_local_slot as u32);
                                next_local_slot += 1;
                                builder.declare_var(new_local, types::I64);
                                var_to_local.insert(var_name.to_string(), new_local);
                                new_local
                            };
                            
                            // Съхрани стойността в local slot
                            builder.def_var(local_var, val);
                        }
                    }
                }
            }
            "UNARY_MINUS" => {
                if let Some(val) = stack.pop() {
                    let zero = builder.ins().iconst(types::I64, 0);
                    let neg = builder.ins().isub(zero, val);
                    stack.push(neg);
                }
            }
            "NOT" => {
                if let Some(val) = stack.pop() {
                    let zero = builder.ins().iconst(types::I64, 0);
                    let eq = builder.ins().icmp(ir::condcodes::IntCC::Equal, val, zero);
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero_val = builder.ins().iconst(types::I64, 0);
                    let result = builder.ins().select(eq, one, zero_val);
                    stack.push(result);
                }
            }
            "AND" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let zero = builder.ins().iconst(types::I64, 0);
                    let a_nonzero = builder.ins().icmp(ir::condcodes::IntCC::NotEqual, a, zero);
                    let b_nonzero = builder.ins().icmp(ir::condcodes::IntCC::NotEqual, b, zero);
                    // Логическо AND: ако и двете са ненулеви, върни 1, иначе 0
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero_val = builder.ins().iconst(types::I64, 0);
                    let both_nonzero = builder.ins().band(a_nonzero, b_nonzero);
                    let result = builder.ins().select(both_nonzero, one, zero_val);
                    stack.push(result);
                }
            }
            "OR" => {
                if stack.len() >= 2 {
                    let b = stack.pop().unwrap();
                    let a = stack.pop().unwrap();
                    let zero = builder.ins().iconst(types::I64, 0);
                    let a_nonzero = builder.ins().icmp(ir::condcodes::IntCC::NotEqual, a, zero);
                    let b_nonzero = builder.ins().icmp(ir::condcodes::IntCC::NotEqual, b, zero);
                    // Логическо OR: ако поне едното е ненулево, върни 1, иначе 0
                    let one = builder.ins().iconst(types::I64, 1);
                    let zero_val = builder.ins().iconst(types::I64, 0);
                    let either_nonzero = builder.ins().bor(a_nonzero, b_nonzero);
                    let result = builder.ins().select(either_nonzero, one, zero_val);
                    stack.push(result);
                }
            }
            "PUSH_STRING" => {
                // За сега низовете се представят като указатели (i64)
                // В бъдеще ще се имплементира правилно string handling
                if let Some(arg) = &instr.arg {
                    if let Some(s) = arg.as_str() {
                        // За сега използваме hash на низа като placeholder
                        // TODO: Имплементирай правилно string constants
                        let hash = s.len() as i64; // Placeholder
                        let val = builder.ins().iconst(types::I64, hash);
                        stack.push(val);
                    }
                }
            }
            "POP_TOP" => {
                // Премахни най-горния елемент от стека
                if !stack.is_empty() {
                    stack.pop();
                }
            }
            "DUP_TOP" => {
                // Дублирай най-горния елемент от стека
                if let Some(top) = stack.last().copied() {
                    stack.push(top);
                }
            }
            "HALT" => {
                // Спри изпълнението - върни 0
                let zero = builder.ins().iconst(types::I64, 0);
                builder.ins().return_(&[zero]);
                return Ok(func);
            }
            "PRINT" => {
                // За сега PRINT просто премахва стойността от стека
                // В бъдеще ще се имплементира правилно I/O
                // TODO: Имплементирай правилно PRINT с runtime calls
                if !stack.is_empty() {
                    stack.pop();
                }
            }
            "LOAD_CONST" => {
                // Зареди константа от constants table
                // За сега placeholder - в бъдеще ще се имплементира правилно
                if let Some(arg) = &instr.arg {
                    if let Some(idx) = arg.as_u64() {
                        // Placeholder: върни индекса като стойност
                        let val = builder.ins().iconst(types::I64, idx as i64);
                        stack.push(val);
                    }
                }
            }
            "JUMP" => {
                // Безусловен скок към друга инструкция
                // За сега placeholder - в бъдеще ще се имплементира с blocks
                // TODO: Имплементирай правилно JUMP с Cranelift blocks
                if let Some(arg) = &instr.arg {
                    if let Some(_target_idx) = arg.as_u64() {
                        // За сега просто пропускаме останалите инструкции
                        // В бъдеще ще създадем нов блок и ще направим jump
                        break;
                    }
                }
            }
            "JUMP_IF_FALSE" => {
                // Скок ако стойността на стека е false (0)
                // За сега placeholder
                // TODO: Имплементирай правилно JUMP_IF_FALSE с conditional branches
                if let Some(condition) = stack.pop() {
                    let zero = builder.ins().iconst(types::I64, 0);
                    let is_false = builder.ins().icmp(ir::condcodes::IntCC::Equal, condition, zero);
                    
                    if let Some(arg) = &instr.arg {
                        if let Some(_target_idx) = arg.as_u64() {
                            // За сега просто пропускаме останалите инструкции ако условието е false
                            // В бъдеще ще създадем блокове и ще направим conditional jump
                            let one = builder.ins().iconst(types::I64, 1);
                            let zero_val = builder.ins().iconst(types::I64, 0);
                            let _result = builder.ins().select(is_false, zero_val, one);
                            // stack.push(result); // За сега не пушваме резултата
                            break;
                        }
                    }
                }
            }
            "JUMP_IF_TRUE" => {
                // Скок ако стойността на стека е true (ненулева)
                // За сега placeholder
                // TODO: Имплементирай правилно JUMP_IF_TRUE с conditional branches
                if let Some(condition) = stack.pop() {
                    let zero = builder.ins().iconst(types::I64, 0);
                    let is_true = builder.ins().icmp(ir::condcodes::IntCC::NotEqual, condition, zero);
                    
                    if let Some(arg) = &instr.arg {
                        if let Some(_target_idx) = arg.as_u64() {
                            // За сега просто пропускаме останалите инструкции ако условието е true
                            // В бъдеще ще създадем блокове и ще направим conditional jump
                            let one = builder.ins().iconst(types::I64, 1);
                            let zero_val = builder.ins().iconst(types::I64, 0);
                            let _result = builder.ins().select(is_true, one, zero_val);
                            // stack.push(result); // За сега не пушваме резултата
                            break;
                        }
                    }
                }
            }
            "RETURN" => {
                // Върни стойност от стека
                if let Some(result) = stack.pop() {
                    builder.ins().return_(&[result]);
                    return Ok(func);
                } else {
                    // Върни 0 ако няма резултат
                    let zero = builder.ins().iconst(types::I64, 0);
                    builder.ins().return_(&[zero]);
                    return Ok(func);
                }
            }
            "CALL" => {
                // Извикване на функция
                // За сега placeholder - в бъдеще ще се имплементира с function calls
                // TODO: Имплементирай правилно CALL с external functions или internal functions
                // За сега просто премахваме аргументите от стека и пушваме 0
                let _arg = &instr.arg; // За сега не използваме аргумента
                // Placeholder: върни 0
                let zero = builder.ins().iconst(types::I64, 0);
                stack.push(zero);
            }
            "BUILD_LIST" => {
                // Създаване на списък от стойности на стека
                // За сега placeholder - в бъдеще ще се имплементира с heap allocation
                // TODO: Имплементирай правилно BUILD_LIST с runtime calls или heap allocation
                if let Some(arg) = &instr.arg {
                    if let Some(count) = arg.as_u64() {
                        // За сега просто премахваме елементите от стека и пушваме указател (0)
                        // В бъдеще ще създадем списък в heap и ще върнем указател
                        for _ in 0..count {
                            if !stack.is_empty() {
                                stack.pop();
                            }
                        }
                        // Placeholder: върни 0 като указател към списък
                        let list_ptr = builder.ins().iconst(types::I64, 0);
                        stack.push(list_ptr);
                    }
                }
            }
            "BUILD_DICT" => {
                // Създаване на речник от ключ-стойност двойки на стека
                // За сега placeholder - в бъдеще ще се имплементира с heap allocation
                // TODO: Имплементирай правилно BUILD_DICT с runtime calls или heap allocation
                if let Some(arg) = &instr.arg {
                    if let Some(count) = arg.as_u64() {
                        // За сега просто премахваме двойките от стека и пушваме указател (0)
                        // В бъдеще ще създадем речник в heap и ще върнем указател
                        for _ in 0..(count * 2) {
                            if !stack.is_empty() {
                                stack.pop();
                            }
                        }
                        // Placeholder: върни 0 като указател към речник
                        let dict_ptr = builder.ins().iconst(types::I64, 0);
                        stack.push(dict_ptr);
                    }
                }
            }
            "GET_ITER" => {
                // Получаване на итератор от обект на стека
                // За сега placeholder
                // TODO: Имплементирай правилно GET_ITER с runtime calls
                if !stack.is_empty() {
                    // За сега просто оставяме обекта на стека (той е итератор)
                    // В бъдеще ще създадем итератор обект
                }
            }
            "FOR_ITER" => {
                // Итерация в цикъл - получаване на следващия елемент
                // За сега placeholder - нуждае от control flow
                // TODO: Имплементирай правилно FOR_ITER с conditional branches
                if !stack.is_empty() {
                    // Placeholder: върни 0 (няма повече елементи)
                    let done = builder.ins().iconst(types::I64, 0);
                    stack.push(done);
                }
            }
            _ => {
                // Неподдържана инструкция - пропусни за сега
                // TODO: Добави поддръжка за останалите инструкции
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
