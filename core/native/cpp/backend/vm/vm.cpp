/**
 * ЖАР C++ Core v2 - VM Implementation
 */

#include "vm.h"
#include <iostream>
#include <stdexcept>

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

VM::VM() : current_program(nullptr), ip(0), running(false) {
    init_dispatch_table();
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
                    if (idx < chunk.numbers.size()) {
                        push(Value(chunk.numbers[idx]));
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
            case ir::ZirOp::PRINT: {
                Value value = pop();
                std::cout << value.as_number() << std::endl;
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

void VM::init_dispatch_table() {
    // Threaded dispatch table initialization
    // Засега не се използва, но е подготвено за бъдещо разширение
}

} // namespace backend
} // namespace zhar

