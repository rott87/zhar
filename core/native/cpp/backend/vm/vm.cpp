/**
 * ЖАР C++ Core v2 - VM Implementation
 */

#include "vm.h"
#include "vm_builtins.h"
#include "vm_error.h"
#include <iostream>
#include <stdexcept>
#include <cmath>
#include <cstring>
#include <vector>

namespace zhar {
namespace backend {

double Value::as_number() const {
    if (type == NUMBER) {
        return std::get<double>(data);
    }
    return 0.0;
}

std::string Value::as_string() const {
    if (type == STRING) {
        return std::get<std::string>(data);
    }
    return "";
}

bool Value::as_boolean() const {
    if (type == BOOLEAN) {
        return std::get<bool>(data);
    }
    return false;
}

bool Value::is_truthy() const {
    if (type == NULL_VAL) return false;
    if (type == BOOLEAN) return as_boolean();
    if (type == NUMBER) return as_number() != 0.0;
    if (type == STRING) return !as_string().empty();
    return true;
}

VM::VM() : current_program(nullptr), ip(0), running(false), 
          debug_mode_(false), profiling_enabled_(false) {
    init_dispatch_table();
    // Pre-allocate stack for better performance
    stack.reserve(1024);
}

VM::~VM() = default;

void VM::execute(const ir::ZirProgram& program) {
    current_program = &program;
    ip = 0;
    running = true;
    stack.clear();
    
    const auto& chunk = program.main_chunk;
    
    while (running && ip < chunk.code.size()) {
        ir::ZirOp op = chunk.read_opcode(ip);
        ip++;
        
        switch (op) {
            case ir::ZirOp::LOAD_CONST: {
                if (ip + 4 <= chunk.code.size()) {
                    uint32_t idx = chunk.read_uint32(ip);
                    ip += 4;
                    
                    // Constants are indexed: [0..numbers.size-1] = numbers,
                    // [numbers.size..numbers.size+strings.size-1] = strings,
                    // [numbers.size+strings.size..numbers.size+strings.size+booleans.size-1] = booleans
                    uint32_t num_count = static_cast<uint32_t>(chunk.numbers.size());
                    uint32_t str_count = static_cast<uint32_t>(chunk.strings.size());
                    
                    if (idx < num_count) {
                        // Number constant
                        push(Value(chunk.numbers[idx]));
                    } else if (idx < num_count + str_count) {
                        // String constant
                        uint32_t str_idx = idx - num_count;
                        push(Value(chunk.strings[str_idx]));
                    } else {
                        // Boolean constant
                        uint32_t bool_idx = idx - num_count - str_count;
                        if (bool_idx < chunk.booleans.size()) {
                            push(Value(chunk.booleans[bool_idx]));
                        }
                    }
                }
                break;
            }
            case ir::ZirOp::LOAD_VAR: {
                if (ip + 4 <= chunk.code.size()) {
                    uint32_t idx = chunk.read_uint32(ip);
                    ip += 4;
                    if (idx < chunk.names.size()) {
                        push(get_variable(chunk.names[idx]));
                    }
                }
                break;
            }
            case ir::ZirOp::STORE_VAR: {
                if (ip + 4 <= chunk.code.size()) {
                    uint32_t idx = chunk.read_uint32(ip);
                    ip += 4;
                    if (idx < chunk.names.size()) {
                        Value value = pop();
                        set_variable(chunk.names[idx], value);
                    }
                }
                break;
            }
            case ir::ZirOp::ADD: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    // Type-aware операция - оптимизация за низове
                    if (a.type == Value::STRING && b.type == Value::STRING) {
                        push(Value(a.as_string() + b.as_string()));
                    } else {
                        // Числени операции
                        push(Value(a.as_number() + b.as_number()));
                    }
                }
                break;
            }
            case ir::ZirOp::SUB: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    // Проверка за деление на нула
                    double divisor = b.as_number();
                    push(Value(a.as_number() - divisor));
                }
                break;
            }
            case ir::ZirOp::MUL: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    // Type-aware операция - оптимизация за низ * число
                    if (a.type == Value::STRING && b.type == Value::NUMBER) {
                        int count = static_cast<int>(b.as_number());
                        std::string result;
                        result.reserve(a.as_string().size() * count);
                        for (int i = 0; i < count; ++i) {
                            result += a.as_string();
                        }
                        push(Value(result));
                    } else if (a.type == Value::NUMBER && b.type == Value::STRING) {
                        int count = static_cast<int>(a.as_number());
                        std::string result;
                        result.reserve(b.as_string().size() * count);
                        for (int i = 0; i < count; ++i) {
                            result += b.as_string();
                        }
                        push(Value(result));
                    } else {
                        // Числени операции
                        push(Value(a.as_number() * b.as_number()));
                    }
                }
                break;
            }
            case ir::ZirOp::DIV: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    double divisor = b.as_number();
                    if (divisor == 0.0) {
                        throw std::runtime_error("Деление на нула");
                    }
                    push(Value(a.as_number() / divisor));
                }
                break;
            }
            case ir::ZirOp::MOD: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    double divisor = b.as_number();
                    if (divisor == 0.0) {
                        throw std::runtime_error("Модуло на нула");
                    }
                    push(Value(std::fmod(a.as_number(), divisor)));
                }
                break;
            }
            case ir::ZirOp::EQ: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    bool equal = (a.type == b.type) && 
                                 ((a.type == Value::NUMBER && a.as_number() == b.as_number()) ||
                                  (a.type == Value::STRING && a.as_string() == b.as_string()) ||
                                  (a.type == Value::BOOLEAN && a.as_boolean() == b.as_boolean()) ||
                                  (a.type == Value::NULL_VAL && b.type == Value::NULL_VAL));
                    push(Value(equal));
                }
                break;
            }
            case ir::ZirOp::NE: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    bool not_equal = !((a.type == b.type) && 
                                      ((a.type == Value::NUMBER && a.as_number() == b.as_number()) ||
                                       (a.type == Value::STRING && a.as_string() == b.as_string()) ||
                                       (a.type == Value::BOOLEAN && a.as_boolean() == b.as_boolean()) ||
                                       (a.type == Value::NULL_VAL && b.type == Value::NULL_VAL)));
                    push(Value(not_equal));
                }
                break;
            }
            case ir::ZirOp::LT: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    push(Value(a.as_number() < b.as_number()));
                }
                break;
            }
            case ir::ZirOp::LE: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    push(Value(a.as_number() <= b.as_number()));
                }
                break;
            }
            case ir::ZirOp::GT: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    push(Value(a.as_number() > b.as_number()));
                }
                break;
            }
            case ir::ZirOp::GE: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    push(Value(a.as_number() >= b.as_number()));
                }
                break;
            }
            case ir::ZirOp::AND: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    push(Value(a.is_truthy() && b.is_truthy()));
                }
                break;
            }
            case ir::ZirOp::OR: {
                if (stack.size() >= 2) {
                    Value b = pop();
                    Value a = pop();
                    push(Value(a.is_truthy() || b.is_truthy()));
                }
                break;
            }
            case ir::ZirOp::NOT: {
                if (!stack.empty()) {
                    Value a = pop();
                    push(Value(!a.is_truthy()));
                }
                break;
            }
            case ir::ZirOp::JUMP: {
                if (ip + 4 <= chunk.code.size()) {
                    uint32_t offset = chunk.read_uint32(ip);
                    ip = offset;
                    continue; // Skip ip++ at end of loop
                }
                break;
            }
            case ir::ZirOp::JUMP_IF_FALSE: {
                if (ip + 4 <= chunk.code.size() && !stack.empty()) {
                    Value condition = pop();
                    uint32_t offset = chunk.read_uint32(ip);
                    ip += 4;
                    if (!condition.is_truthy()) {
                        ip = offset;
                        continue; // Skip ip++ at end of loop
                    }
                }
                break;
            }
            case ir::ZirOp::JUMP_IF_TRUE: {
                if (ip + 4 <= chunk.code.size() && !stack.empty()) {
                    Value condition = pop();
                    uint32_t offset = chunk.read_uint32(ip);
                    ip += 4;
                    if (condition.is_truthy()) {
                        ip = offset;
                        continue; // Skip ip++ at end of loop
                    }
                }
                break;
            }
            case ir::ZirOp::CALL: {
                if (ip + 4 <= chunk.code.size()) {
                    uint32_t arg_count = chunk.read_uint32(ip);
                    ip += 4;
                    handle_call(arg_count);
                }
                break;
            }
            case ir::ZirOp::RETURN: {
                // Return value is on stack (if any)
                halt();
                break;
            }
            case ir::ZirOp::PUSH_NULL: {
                push(Value());
                break;
            }
            case ir::ZirOp::PUSH_NUMBER: {
                if (ip + 8 <= chunk.code.size()) {
                    // Read double (8 bytes)
                    uint64_t bits = chunk.read_uint32(ip) | 
                                   (static_cast<uint64_t>(chunk.read_uint32(ip + 4)) << 32);
                    double value;
                    std::memcpy(&value, &bits, sizeof(double));
                    ip += 8;
                    push(Value(value));
                }
                break;
            }
            case ir::ZirOp::PUSH_STRING: {
                if (ip + 4 <= chunk.code.size()) {
                    uint32_t str_idx = chunk.read_uint32(ip);
                    ip += 4;
                    if (str_idx < chunk.strings.size()) {
                        push(Value(chunk.strings[str_idx]));
                    }
                }
                break;
            }
            case ir::ZirOp::PUSH_BOOLEAN: {
                if (ip + 1 <= chunk.code.size()) {
                    bool value = chunk.read_byte(ip) != 0;
                    ip += 1;
                    push(Value(value));
                }
                break;
            }
            case ir::ZirOp::PRINT: {
                if (!stack.empty()) {
                    Value value = pop();
                    if (value.type == Value::STRING) {
                        std::cout << value.as_string() << std::endl;
                    } else if (value.type == Value::BOOLEAN) {
                        std::cout << (value.as_boolean() ? "истина" : "лъжа") << std::endl;
                    } else if (value.type == Value::NULL_VAL) {
                        std::cout << "null" << std::endl;
                    } else {
                        std::cout << value.as_number() << std::endl;
                    }
                }
                break;
            }
            case ir::ZirOp::HALT: {
                halt();
                break;
            }
            default:
                // Unknown opcode - skip
                break;
        }
    }
}

void VM::push(const Value& value) {
    stack.push_back(value);
}

Value VM::pop() {
    if (stack.empty()) {
        if (debug_mode_) {
            throw vm_error::stack_error("Stack underflow: опит за pop от празен стек");
        }
        return Value();
    }
    Value value = stack.back();
    stack.pop_back();
    return value;
}

Value VM::peek(size_t offset) const {
    if (offset >= stack.size()) {
        return Value();
    }
    return stack[stack.size() - 1 - offset];
}

void VM::set_variable(const std::string& name, const Value& value) {
    if (debug_mode_ && name.empty()) {
        throw vm_error::variable_error("Invalid variable name: празно име");
    }
    if (locals.empty()) {
        globals[name] = value;
    } else {
        locals.back()[name] = value;
    }
}

Value VM::get_variable(const std::string& name) const {
    // Check locals first
    if (!locals.empty()) {
        auto it = locals.back().find(name);
        if (it != locals.back().end()) {
            return it->second;
        }
    }
    
    // Check globals
    auto it = globals.find(name);
    if (it != globals.end()) {
        return it->second;
    }
    
    return Value(); // Undefined variable
}

Value VM::get_result() const {
    if (stack.empty()) {
        return Value(); // Return null if stack is empty
    }
    return stack.back(); // Return top of stack
}

void VM::handle_call(uint32_t arg_count) {
    if (debug_mode_) {
        if (stack.size() < arg_count + 1) {
            throw vm_error::stack_error("Stack underflow при CALL: очаквани " + 
                                       std::to_string(arg_count + 1) + " елемента, налични " + 
                                       std::to_string(stack.size()));
        }
        if (arg_count > 255) {
            throw vm_error::argument_error("Прекалено много аргументи: " + std::to_string(arg_count));
        }
    }
    if (stack.size() < arg_count + 1) {
        throw vm_error::stack_error("Недостатъчно аргументи за извикване на функция");
    }
    
    // Get function name/value from stack (it's on top, after arguments)
    Value func_value = peek(arg_count);
    
    // Check if it's a builtin function
    // Builtin functions are identified by string name
    if (func_value.type == Value::STRING) {
        std::string func_name = func_value.as_string();
        if (call_builtin(func_name, arg_count)) {
            return; // Builtin function was called successfully
        }
    }
    
    // Check if it's a variable containing a function name
    // Try to get function name from globals/locals
    if (func_value.type == Value::STRING) {
        std::string func_name = func_value.as_string();
        // Check if this variable name corresponds to a builtin
        auto& registry = BuiltinRegistry::instance();
        if (registry.is_builtin(func_name)) {
            if (call_builtin(func_name, arg_count)) {
                return;
            }
        }
    }
    
    // TODO: Handle ЖАР function calls (дефинирани от потребителя)
    // За сега само builtin функциите са поддържани
    // В бъдеще тук ще се добави:
    // 1. Проверка дали функцията е дефинирана в current_program
    // 2. Създаване на нов call frame
    // 3. Изпълнение на function body
    // 4. Връщане на резултата
    
    if (debug_mode_) {
        std::cerr << "Warning: ЖАР функция не е намерена, използва се placeholder\n";
    }
    
    // For now, just pop arguments and function name
    for (uint32_t i = 0; i <= arg_count; ++i) {
        pop();
    }
    
    // Placeholder return value
    push(Value());
}

bool VM::call_builtin(const std::string& name, uint32_t arg_count) {
    auto& registry = BuiltinRegistry::instance();
    
    if (!registry.is_builtin(name)) {
        return false;
    }
    
    // Collect arguments from stack
    std::vector<Value> args;
    args.reserve(arg_count);
    for (uint32_t i = 0; i < arg_count; ++i) {
        args.insert(args.begin(), pop()); // Reverse order
    }
    
    // Pop function name
    pop();
    
    // Call builtin
    try {
        Value result = registry.call_builtin(*this, name, args);
        push(result);
        return true;
    } catch (const VMException& e) {
        // Re-throw VMException as-is
        throw;
    } catch (const std::exception& e) {
        throw vm_error::function_error("Грешка при извикване на builtin функция '" + name + "': " + e.what());
    }
}

void VM::init_dispatch_table() {
    // Threaded dispatch table initialization
    // Засега не се използва, но е подготвено за бъдещо разширение
}

} // namespace backend
} // namespace zhar

