#include "zhar_vm.h"
#include "zhar_memory.h"
#include <iostream>
#include <cmath>
#include <limits>
#include <algorithm>
#include <iomanip>
#include <cctype>

namespace zhar {

ZharVM::ZharVM() : debug_mode_(false), trace_enabled_(false), trace_counter_(0),
                   allocator_(ZharAllocator::instance()),
                   last_gc_time_(std::chrono::steady_clock::now()),
                   gc_threshold_(1000), allocation_count_(0), auto_gc_enabled_(true) {
    setup_builtins();
}

void ZharVM::setup_builtins() {
    // Basic I/O functions
    builtins_["Печат"] = create_native_function("Печат", [this](const std::vector<ZharValue>& args) {
        return builtin_print(args);
    });
    builtins_["Print"] = builtins_["Печат"];
    builtins_["покажи"] = builtins_["Печат"];
    
    // Type conversion functions
    builtins_["Цяло"] = create_native_function("Цяло", [this](const std::vector<ZharValue>& args) {
        return builtin_int(args);
    });
    builtins_["Дробно"] = create_native_function("Дробно", [this](const std::vector<ZharValue>& args) {
        return builtin_float(args);
    });
    builtins_["Низ"] = create_native_function("Низ", [this](const std::vector<ZharValue>& args) {
        return builtin_str(args);
    });
    builtins_["Логика"] = create_native_function("Логика", [this](const std::vector<ZharValue>& args) {
        return builtin_bool(args);
    });
    
    // Collection functions
    builtins_["Дължина"] = create_native_function("Дължина", [this](const std::vector<ZharValue>& args) {
        return builtin_len(args);
    });
    
    // Type introspection
    builtins_["тип"] = create_native_function("тип", [this](const std::vector<ZharValue>& args) {
        return builtin_type(args);
    });
    
    // Math functions
    builtins_["abs"] = create_native_function("abs", [this](const std::vector<ZharValue>& args) {
        return builtin_abs(args);
    });
    builtins_["sqrt"] = create_native_function("sqrt", [this](const std::vector<ZharValue>& args) {
        return builtin_sqrt(args);
    });
    builtins_["корен"] = builtins_["sqrt"];
    
    builtins_["sin"] = create_native_function("sin", [this](const std::vector<ZharValue>& args) {
        return builtin_sin(args);
    });
    builtins_["cos"] = create_native_function("cos", [this](const std::vector<ZharValue>& args) {
        return builtin_cos(args);
    });
    builtins_["tan"] = create_native_function("tan", [this](const std::vector<ZharValue>& args) {
        return builtin_tan(args);
    });
    builtins_["log"] = create_native_function("log", [this](const std::vector<ZharValue>& args) {
        return builtin_log(args);
    });
    builtins_["exp"] = create_native_function("exp", [this](const std::vector<ZharValue>& args) {
        return builtin_exp(args);
    });
    builtins_["pow"] = create_native_function("pow", [this](const std::vector<ZharValue>& args) {
        return builtin_pow(args);
    });
    
    // Utility functions  
    builtins_["range"] = create_native_function("range", [this](const std::vector<ZharValue>& args) {
        return builtin_range(args);
    });
    builtins_["диапазон"] = builtins_["range"];
    
    builtins_["min"] = create_native_function("min", [this](const std::vector<ZharValue>& args) {
        return builtin_min(args);
    });
    builtins_["минимум"] = builtins_["min"];
    
    builtins_["max"] = create_native_function("max", [this](const std::vector<ZharValue>& args) {
        return builtin_max(args);
    });
    builtins_["максимум"] = builtins_["max"];
    
    builtins_["sum"] = create_native_function("sum", [this](const std::vector<ZharValue>& args) {
        return builtin_sum(args);
    });
    builtins_["сума"] = builtins_["sum"];
    
    builtins_["round"] = create_native_function("round", [this](const std::vector<ZharValue>& args) {
        return builtin_round(args);
    });
    builtins_["закръгли"] = builtins_["round"];
    
    // Advanced string operations
    builtins_["split"] = create_native_function("split", [this](const std::vector<ZharValue>& args) {
        return builtin_split(args);
    });
    builtins_["разделяй"] = builtins_["split"];
    
    builtins_["join"] = create_native_function("join", [this](const std::vector<ZharValue>& args) {
        return builtin_join(args);
    });
    builtins_["обединяй"] = builtins_["join"];
    
    builtins_["replace"] = create_native_function("replace", [this](const std::vector<ZharValue>& args) {
        return builtin_replace(args);
    });
    builtins_["замени"] = builtins_["replace"];
    
    builtins_["find"] = create_native_function("find", [this](const std::vector<ZharValue>& args) {
        return builtin_find(args);
    });
    builtins_["намери"] = builtins_["find"];
    
    builtins_["format"] = create_native_function("format", [this](const std::vector<ZharValue>& args) {
        return builtin_format(args);
    });
    builtins_["форматирай"] = builtins_["format"];
    
    builtins_["upper"] = create_native_function("upper", [this](const std::vector<ZharValue>& args) {
        return builtin_upper(args);
    });
    builtins_["главни"] = builtins_["upper"];
    
    builtins_["lower"] = create_native_function("lower", [this](const std::vector<ZharValue>& args) {
        return builtin_lower(args);
    });
    builtins_["малки"] = builtins_["lower"];
    
    builtins_["strip"] = create_native_function("strip", [this](const std::vector<ZharValue>& args) {
        return builtin_strip(args);
    });
    builtins_["почисти"] = builtins_["strip"];
    
    // Constants
    builtins_["истина"] = true;
    builtins_["лъжа"] = false;
    builtins_["pi"] = 3.141592653589793;
    builtins_["π"] = builtins_["pi"];
    builtins_["e"] = 2.718281828459045;
    builtins_["ℯ"] = builtins_["e"];
}

ZharValue ZharVM::run(std::shared_ptr<Code> code) {
    if (trace_enabled_) {
        trace("Започвам изпълнение на код с " + std::to_string(code->size()) + " инструкции");
    }
    
    Frame frame(code, builtins_);
    call_stack_.push_back(frame);
    
    try {
        ZharValue result = nullptr;
        
        while (call_stack_.back().ip < code->size()) {
            Frame& current_frame = call_stack_.back();
            const Instruction& instr = code->instructions()[current_frame.ip];
            
            if (trace_enabled_) {
                trace_counter_++;
                trace("IP=" + std::to_string(current_frame.ip) + " " + 
                      opcode_name(instr.op) + 
                      (instr.has_arg() ? " " + std::to_string(instr.get_arg()) : "") +
                      " stack_size=" + std::to_string(current_frame.stack_size()));
            }
            
            current_frame.ip++;
            execute_instruction(current_frame, instr);
            
            // Check for return
            if (instr.op == OpCode::RETURN) {
                result = current_frame.stack_empty() ? nullptr : current_frame.pop();
                break;
            }
        }
        
        call_stack_.pop_back();
        return result;
        
    } catch (const ZharError& e) {
        if (debug_mode_) {
            std::cerr << "Zhar error: " << e.what() << std::endl;
            if (!e.stack_trace().empty()) {
                std::cerr << "Stack trace:" << std::endl;
                for (const auto& frame : e.stack_trace()) {
                    std::cerr << "  " << frame << std::endl;
                }
            }
        }
        call_stack_.pop_back();
        throw;
    } catch (const std::exception& e) {
        ZharRuntimeError error("Неочаквана грешка: " + std::string(e.what()));
        add_stack_trace(error);
        call_stack_.pop_back();
        throw error;
    }
}

ZharValue ZharVM::run_module(std::shared_ptr<Code> code) {
    // Similar to run() but returns the final namespace
    auto result = run(code);
    
    // For modules, we want to return the globals dictionary
    // This is a simplified approach - in practice you'd want to filter exports
    auto module_dict = std::make_shared<ZharDict>();
    
    // Copy all non-builtin variables
    const Frame& frame = call_stack_.empty() ? 
        Frame(code, builtins_) : call_stack_.back();
        
    for (const auto& pair : frame.locals) {
        if (builtins_.find(pair.first) == builtins_.end()) {
            (*module_dict)[pair.first] = pair.second;
        }
    }
    
    return module_dict;
}

void ZharVM::execute_instruction(Frame& frame, const Instruction& instr) {
    switch (instr.op) {
        case OpCode::LOAD_CONST: {
            if (!instr.has_arg()) {
                throw_error("LOAD_CONST requires argument");
            }
            ZharValue value = frame.code->get_constant(instr.get_arg());
            frame.push(value);
            break;
        }
        
        case OpCode::LOAD_NAME: {
            if (!instr.has_arg()) {
                throw_error("LOAD_NAME requires argument");
            }
            std::string name = frame.code->get_name(instr.get_arg());
            ZharValue value = load_name(frame, name);
            frame.push(value);
            break;
        }
        
        case OpCode::STORE_NAME: {
            if (!instr.has_arg()) {
                throw_error("STORE_NAME requires argument");
            }
            std::string name = frame.code->get_name(instr.get_arg());
            ZharValue value = frame.pop();
            store_name(frame, name, value);
            break;
        }
        
        case OpCode::BINARY_ADD: {
            ZharValue b = frame.pop();
            ZharValue a = frame.pop();
            frame.push(binary_add(a, b));
            break;
        }
        
        case OpCode::BINARY_SUB: {
            ZharValue b = frame.pop();
            ZharValue a = frame.pop();
            frame.push(binary_sub(a, b));
            break;
        }
        
        case OpCode::BINARY_MUL: {
            ZharValue b = frame.pop();
            ZharValue a = frame.pop();
            frame.push(binary_mul(a, b));
            break;
        }
        
        case OpCode::BINARY_DIV: {
            ZharValue b = frame.pop();
            ZharValue a = frame.pop();
            frame.push(binary_div(a, b));
            break;
        }
        
        case OpCode::BINARY_MOD: {
            ZharValue b = frame.pop();
            ZharValue a = frame.pop();
            frame.push(binary_mod(a, b));
            break;
        }
        
        case OpCode::BINARY_POW: {
            ZharValue b = frame.pop();
            ZharValue a = frame.pop();
            frame.push(binary_pow(a, b));
            break;
        }
        
        case OpCode::COMPARE_OP: {
            if (!instr.has_arg()) {
                throw_error("COMPARE_OP requires argument");
            }
            ZharValue b = frame.pop();
            ZharValue a = frame.pop();
            CompareOp op = static_cast<CompareOp>(instr.get_arg());
            frame.push(compare_values(a, b, op));
            break;
        }
        
        case OpCode::UNARY_NOT: {
            ZharValue a = frame.pop();
            frame.push(!is_truthy(a));
            break;
        }
        
        case OpCode::UNARY_MINUS: {
            ZharValue a = frame.pop();
            if (std::holds_alternative<ZharInt>(a)) {
                frame.push(-std::get<ZharInt>(a));
            } else if (std::holds_alternative<ZharFloat>(a)) {
                frame.push(-std::get<ZharFloat>(a));
            } else {
                throw_error("Unary minus не се поддържа за " + type_name(a), "ZharTypeError");
            }
            break;
        }
        
        case OpCode::JUMP: {
            if (!instr.has_arg()) {
                throw_error("JUMP requires argument");
            }
            frame.ip = instr.get_arg();
            break;
        }
        
        case OpCode::JUMP_IF_FALSE: {
            if (!instr.has_arg()) {
                throw_error("JUMP_IF_FALSE requires argument");
            }
            ZharValue condition = frame.pop();
            if (!is_truthy(condition)) {
                frame.ip = instr.get_arg();
            }
            break;
        }
        
        case OpCode::JUMP_IF_TRUE: {
            if (!instr.has_arg()) {
                throw_error("JUMP_IF_TRUE requires argument");
            }
            ZharValue condition = frame.pop();
            if (is_truthy(condition)) {
                frame.ip = instr.get_arg();
            }
            break;
        }
        
        case OpCode::CALL: {
            if (!instr.has_arg()) {
                throw_error("CALL requires argument");
            }
            int32_t arg_count = instr.get_arg();
            
            std::vector<ZharValue> args;
            for (int32_t i = 0; i < arg_count; i++) {
                args.insert(args.begin(), frame.pop());
            }
            
            ZharValue func = frame.pop();
            ZharValue result = call_function(func, args);
            frame.push(result);
            break;
        }
        
        case OpCode::BINARY_SUBSCR: {
            ZharValue index = frame.pop();
            ZharValue obj = frame.pop();
            frame.push(get_subscript(obj, index));
            break;
        }
        
        case OpCode::BUILD_LIST: {
            if (!instr.has_arg()) {
                throw_error("BUILD_LIST requires argument");
            }
            int32_t count = instr.get_arg();
            
            std::vector<ZharValue> items;
            for (int32_t i = 0; i < count; i++) {
                items.insert(items.begin(), frame.pop());
            }
            
            frame.push(create_zhar_list(items));
            break;
        }
        
        case OpCode::BUILD_DICT: {
            if (!instr.has_arg()) {
                throw_error("BUILD_DICT requires argument");
            }
            int32_t count = instr.get_arg();
            
            std::unordered_map<std::string, ZharValue> items;
            for (int32_t i = 0; i < count; i++) {
                ZharValue value = frame.pop();
                ZharValue key = frame.pop();
                
                if (!std::holds_alternative<ZharString>(key)) {
                    throw_error("Dictionary keys must be strings", "ZharTypeError");
                }
                
                items[std::get<ZharString>(key)] = value;
            }
            
            frame.push(create_zhar_dict(items));
            break;
        }
        
        case OpCode::PRINT: {
            ZharValue value = frame.pop();
            std::cout << to_string(value) << std::endl;
            frame.push(nullptr); // print returns None
            break;
        }
        
        case OpCode::POP_TOP: {
            if (!frame.stack_empty()) {
                frame.pop();
            }
            break;
        }
        
        case OpCode::DUP_TOP: {
            if (frame.stack_empty()) {
                throw_error("Cannot duplicate from empty stack");
            }
            frame.push(frame.top());
            break;
        }
        
        case OpCode::RETURN: {
            // Return is handled in the main execution loop
            break;
        }
        
        case OpCode::NOP: {
            // No operation
            break;
        }
        
        default: {
            throw_error("Unknown opcode: " + opcode_name(instr.op));
        }
    }
}

// Binary operations implementation
ZharValue ZharVM::binary_add(const ZharValue& a, const ZharValue& b) {
    // Int + Int
    if (std::holds_alternative<ZharInt>(a) && std::holds_alternative<ZharInt>(b)) {
        return std::get<ZharInt>(a) + std::get<ZharInt>(b);
    }
    
    // Float operations
    if ((std::holds_alternative<ZharInt>(a) || std::holds_alternative<ZharFloat>(a)) &&
        (std::holds_alternative<ZharInt>(b) || std::holds_alternative<ZharFloat>(b))) {
        
        double val_a = std::holds_alternative<ZharInt>(a) ? 
            static_cast<double>(std::get<ZharInt>(a)) : std::get<ZharFloat>(a);
        double val_b = std::holds_alternative<ZharInt>(b) ? 
            static_cast<double>(std::get<ZharInt>(b)) : std::get<ZharFloat>(b);
        
        return val_a + val_b;
    }
    
    // String concatenation
    if (std::holds_alternative<ZharString>(a) || std::holds_alternative<ZharString>(b)) {
        return to_string(a) + to_string(b);
    }
    
    // List concatenation
    if (std::holds_alternative<std::shared_ptr<ZharList>>(a) && 
        std::holds_alternative<std::shared_ptr<ZharList>>(b)) {
        auto list_a = std::get<std::shared_ptr<ZharList>>(a);
        auto list_b = std::get<std::shared_ptr<ZharList>>(b);
        
        std::vector<ZharValue> result;
        for (const auto& item : list_a->raw()) {
            result.push_back(item);
        }
        for (const auto& item : list_b->raw()) {
            result.push_back(item);
        }
        
        return create_zhar_list(result);
    }
    
    throw_error("Неподдържана операция '+' между " + type_name(a) + " и " + type_name(b), "ZharTypeError");
    return nullptr; // unreachable but needed for compiler
}

ZharValue ZharVM::binary_sub(const ZharValue& a, const ZharValue& b) {
    check_numeric(a, "subtraction");
    check_numeric(b, "subtraction");
    
    if (std::holds_alternative<ZharInt>(a) && std::holds_alternative<ZharInt>(b)) {
        return std::get<ZharInt>(a) - std::get<ZharInt>(b);
    }
    
    double val_a = std::holds_alternative<ZharInt>(a) ? 
        static_cast<double>(std::get<ZharInt>(a)) : std::get<ZharFloat>(a);
    double val_b = std::holds_alternative<ZharInt>(b) ? 
        static_cast<double>(std::get<ZharInt>(b)) : std::get<ZharFloat>(b);
    
    return val_a - val_b;
}

ZharValue ZharVM::binary_mul(const ZharValue& a, const ZharValue& b) {
    // String repetition
    if (std::holds_alternative<ZharString>(a) && std::holds_alternative<ZharInt>(b)) {
        std::string str = std::get<ZharString>(a);
        int64_t count = std::get<ZharInt>(b);
        std::string result;
        for (int64_t i = 0; i < count; i++) {
            result += str;
        }
        return result;
    }
    
    check_numeric(a, "multiplication");
    check_numeric(b, "multiplication");
    
    if (std::holds_alternative<ZharInt>(a) && std::holds_alternative<ZharInt>(b)) {
        return std::get<ZharInt>(a) * std::get<ZharInt>(b);
    }
    
    double val_a = std::holds_alternative<ZharInt>(a) ? 
        static_cast<double>(std::get<ZharInt>(a)) : std::get<ZharFloat>(a);
    double val_b = std::holds_alternative<ZharInt>(b) ? 
        static_cast<double>(std::get<ZharInt>(b)) : std::get<ZharFloat>(b);
    
    return val_a * val_b;
}

ZharValue ZharVM::binary_div(const ZharValue& a, const ZharValue& b) {
    check_numeric(a, "division");
    check_numeric(b, "division");
    
    // Special handling for integer division
    if (std::holds_alternative<ZharInt>(a) && std::holds_alternative<ZharInt>(b)) {
        int64_t val_a = std::get<ZharInt>(a);
        int64_t val_b = std::get<ZharInt>(b);
        
        if (val_b == 0) {
            throw_error("Division by zero", "ZharArithmeticError");
        }
        
        // Return integer if exact division
        if (val_a % val_b == 0) {
            return val_a / val_b;
        }
        // Otherwise return float
        return static_cast<double>(val_a) / static_cast<double>(val_b);
    }
    
    // Float division
    double val_a = std::holds_alternative<ZharInt>(a) ? 
        static_cast<double>(std::get<ZharInt>(a)) : std::get<ZharFloat>(a);
    double val_b = std::holds_alternative<ZharInt>(b) ? 
        static_cast<double>(std::get<ZharInt>(b)) : std::get<ZharFloat>(b);
    
    if (val_b == 0.0) {
        throw_error("Division by zero", "ZharArithmeticError");
    }
    
    return val_a / val_b;
}

ZharValue ZharVM::binary_mod(const ZharValue& a, const ZharValue& b) {
    check_numeric(a, "modulo");
    check_numeric(b, "modulo");
    
    if (std::holds_alternative<ZharInt>(a) && std::holds_alternative<ZharInt>(b)) {
        int64_t val_a = std::get<ZharInt>(a);
        int64_t val_b = std::get<ZharInt>(b);
        
        if (val_b == 0) {
            throw_error("Modulo by zero", "ZharArithmeticError");
        }
        
        return val_a % val_b;
    }
    
    double val_a = std::holds_alternative<ZharInt>(a) ? 
        static_cast<double>(std::get<ZharInt>(a)) : std::get<ZharFloat>(a);
    double val_b = std::holds_alternative<ZharInt>(b) ? 
        static_cast<double>(std::get<ZharInt>(b)) : std::get<ZharFloat>(b);
    
    if (val_b == 0.0) {
        throw_error("Modulo by zero", "ZharArithmeticError");
    }
    
    return std::fmod(val_a, val_b);
}

ZharValue ZharVM::binary_pow(const ZharValue& a, const ZharValue& b) {
    check_numeric(a, "exponentiation");
    check_numeric(b, "exponentiation");
    
    // Special handling for integer exponentiation with non-negative integer exponent
    if (std::holds_alternative<ZharInt>(a) && std::holds_alternative<ZharInt>(b)) {
        int64_t base = std::get<ZharInt>(a);
        int64_t exp = std::get<ZharInt>(b);
        
        // For positive integer exponents, we can return integer result
        if (exp >= 0) {
            int64_t result = 1;
            int64_t temp_base = base;
            int64_t temp_exp = exp;
            
            // Fast exponentiation by squaring
            while (temp_exp > 0) {
                if (temp_exp % 2 == 1) {
                    result *= temp_base;
                }
                temp_base *= temp_base;
                temp_exp /= 2;
            }
            return result;
        }
    }
    
    // General case with float arithmetic
    double val_a = std::holds_alternative<ZharInt>(a) ? 
        static_cast<double>(std::get<ZharInt>(a)) : std::get<ZharFloat>(a);
    double val_b = std::holds_alternative<ZharInt>(b) ? 
        static_cast<double>(std::get<ZharInt>(b)) : std::get<ZharFloat>(b);
    
    double result = std::pow(val_a, val_b);
    
    // Return integer if result is a whole number and fits in int64_t
    if (std::floor(result) == result && result <= std::numeric_limits<int64_t>::max() 
        && result >= std::numeric_limits<int64_t>::min()) {
        return static_cast<int64_t>(result);
    }
    
    return result;
}

bool ZharVM::compare_values(const ZharValue& a, const ZharValue& b, CompareOp op) {
    // Handle equality/inequality for all types
    if (op == CompareOp::EQ || op == CompareOp::NE) {
        bool equal = false;
        
        // Same type comparison
        if (a.index() == b.index()) {
            equal = std::visit([](const auto& x, const auto& y) -> bool {
                using T = std::decay_t<decltype(x)>;
                using U = std::decay_t<decltype(y)>;
                if constexpr (std::is_same_v<T, U>) {
                    if constexpr (std::is_same_v<T, std::shared_ptr<ZharList>> ||
                                  std::is_same_v<T, std::shared_ptr<ZharDict>> ||
                                  std::is_same_v<T, std::shared_ptr<ZharObject>> ||
                                  std::is_same_v<T, std::shared_ptr<ZharFunction>> ||
                                  std::is_same_v<T, std::shared_ptr<ZharClass>>) {
                        return x == y; // pointer comparison
                    } else {
                        return x == y; // value comparison
                    }
                } else {
                    return false;
                }
            }, a, b);
        }
        
        return op == CompareOp::EQ ? equal : !equal;
    }
    
    // Numeric comparison
    if ((std::holds_alternative<ZharInt>(a) || std::holds_alternative<ZharFloat>(a)) &&
        (std::holds_alternative<ZharInt>(b) || std::holds_alternative<ZharFloat>(b))) {
        
        double val_a = std::holds_alternative<ZharInt>(a) ? 
            static_cast<double>(std::get<ZharInt>(a)) : std::get<ZharFloat>(a);
        double val_b = std::holds_alternative<ZharInt>(b) ? 
            static_cast<double>(std::get<ZharInt>(b)) : std::get<ZharFloat>(b);
        
        switch (op) {
            case CompareOp::LT: return val_a < val_b;
            case CompareOp::LE: return val_a <= val_b;
            case CompareOp::GT: return val_a > val_b;
            case CompareOp::GE: return val_a >= val_b;
            default: return false;
        }
    }
    
    // String comparison
    if (std::holds_alternative<ZharString>(a) && std::holds_alternative<ZharString>(b)) {
        const std::string& str_a = std::get<ZharString>(a);
        const std::string& str_b = std::get<ZharString>(b);
        
        switch (op) {
            case CompareOp::LT: return str_a < str_b;
            case CompareOp::LE: return str_a <= str_b;
            case CompareOp::GT: return str_a > str_b;
            case CompareOp::GE: return str_a >= str_b;
            default: return false;
        }
    }
    
    throw_error("Cannot compare " + type_name(a) + " and " + type_name(b), "ZharTypeError");
    return false; // unreachable
}

ZharValue ZharVM::get_subscript(const ZharValue& obj, const ZharValue& index) {
    if (std::holds_alternative<std::shared_ptr<ZharList>>(obj)) {
        auto list = std::get<std::shared_ptr<ZharList>>(obj);
        if (!std::holds_alternative<ZharInt>(index)) {
            throw_error("List indices must be integers", "ZharTypeError");
        }
        
        int64_t idx = std::get<ZharInt>(index);
        if (idx < 0) {
            idx += static_cast<int64_t>(list->size());
        }
        
        if (idx < 0 || idx >= static_cast<int64_t>(list->size())) {
            throw_error("List index out of range", "ZharIndexError");
        }
        
        return list->at(static_cast<size_t>(idx));
    }
    
    if (std::holds_alternative<std::shared_ptr<ZharDict>>(obj)) {
        auto dict = std::get<std::shared_ptr<ZharDict>>(obj);
        if (!std::holds_alternative<ZharString>(index)) {
            throw_error("Dictionary keys must be strings", "ZharTypeError");
        }
        
        const std::string& key = std::get<ZharString>(index);
        return dict->at(key);
    }
    
    if (std::holds_alternative<ZharString>(obj)) {
        const std::string& str = std::get<ZharString>(obj);
        if (!std::holds_alternative<ZharInt>(index)) {
            throw_error("String indices must be integers", "ZharTypeError");
        }
        
        int64_t idx = std::get<ZharInt>(index);
        if (idx < 0) {
            idx += static_cast<int64_t>(str.size());
        }
        
        if (idx < 0 || idx >= static_cast<int64_t>(str.size())) {
            throw_error("String index out of range", "ZharIndexError");
        }
        
        return std::string(1, str[static_cast<size_t>(idx)]);
    }
    
    throw_error("Object of type " + type_name(obj) + " is not subscriptable", "ZharTypeError");
    return ZharValue{}; // unreachable
}

ZharValue ZharVM::load_name(Frame& frame, const std::string& name) {
    // Check locals first
    auto local_it = frame.locals.find(name);
    if (local_it != frame.locals.end()) {
        return local_it->second;
    }
    
    // Check globals
    auto global_it = frame.globals.find(name);
    if (global_it != frame.globals.end()) {
        return global_it->second;
    }
    
    throw_error("Name '" + name + "' is not defined", "ZharNameError");
    return ZharValue{}; // unreachable
}

void ZharVM::store_name(Frame& frame, const std::string& name, const ZharValue& value) {
    frame.locals[name] = value;
}

ZharValue ZharVM::call_function(const ZharValue& func, const std::vector<ZharValue>& args) {
    if (!std::holds_alternative<std::shared_ptr<ZharFunction>>(func)) {
        throw_error("Object is not callable: " + type_name(func), "ZharTypeError");
        return ZharValue{}; // unreachable
    }
    
    auto function = std::get<std::shared_ptr<ZharFunction>>(func);
    
    if (function->is_native()) {
        return function->call_native(args);
    } else {
        // For Zhar functions, we'd need to create a new frame and execute
        // This is a simplified version - full implementation would handle closures, etc.
        throw_error("User-defined functions not yet implemented");
        return ZharValue{}; // unreachable
    }
}

void ZharVM::throw_error(const std::string& message, const std::string& type) {
    if (type == "ZharTypeError") {
        ZharTypeError error(message);
        add_stack_trace(error);
        throw error;
    } else if (type == "ZharIndexError") {
        ZharIndexError error(message);
        add_stack_trace(error);
        throw error;
    } else if (type == "ZharNameError") {
        ZharNameError error(message);
        add_stack_trace(error);
        throw error;
    } else if (type == "ZharKeyError") {
        ZharKeyError error(message);
        add_stack_trace(error);
        throw error;
    } else {
        ZharRuntimeError error(message);
        add_stack_trace(error);
        throw error;
    }
}

void ZharVM::add_stack_trace(ZharError& error) {
    for (const auto& frame : call_stack_) {
        std::string trace_line = frame.function_name + " at line " + 
                               std::to_string(frame.current_line);
        error.add_stack_frame(trace_line);
    }
}

void ZharVM::trace(const std::string& message) {
    if (trace_enabled_) {
        std::cout << "[TRACE #" << std::setfill('0') << std::setw(4) << trace_counter_ 
                  << "] " << message << std::endl;
    }
}

// Built-in function implementations
ZharValue ZharVM::builtin_print(const std::vector<ZharValue>& args) {
    for (size_t i = 0; i < args.size(); i++) {
        if (i > 0) std::cout << " ";
        std::cout << to_string(args[i]);
    }
    std::cout << std::endl;
    return nullptr;
}

ZharValue ZharVM::builtin_len(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("len() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    
    if (std::holds_alternative<ZharString>(obj)) {
        return static_cast<ZharInt>(std::get<ZharString>(obj).size());
    }
    
    if (std::holds_alternative<std::shared_ptr<ZharList>>(obj)) {
        auto list = std::get<std::shared_ptr<ZharList>>(obj);
        return static_cast<ZharInt>(list->size());
    }
    
    if (std::holds_alternative<std::shared_ptr<ZharDict>>(obj)) {
        auto dict = std::get<std::shared_ptr<ZharDict>>(obj);
        return static_cast<ZharInt>(dict->size());
    }
    
    throw_error("Object of type " + type_name(obj) + " has no len()", "ZharTypeError");
    return ZharValue{}; // unreachable
}

ZharValue ZharVM::builtin_str(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("str() takes exactly 1 argument", "ZharTypeError");
    }
    
    return to_string(args[0]);
}

ZharValue ZharVM::builtin_int(const std::vector<ZharValue>& args) {
    if (args.empty() || args.size() > 1) {
        throw_error("int() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    
    if (std::holds_alternative<ZharInt>(obj)) {
        return obj;
    }
    
    if (std::holds_alternative<ZharFloat>(obj)) {
        return static_cast<ZharInt>(std::get<ZharFloat>(obj));
    }
    
    if (std::holds_alternative<ZharString>(obj)) {
        try {
            return static_cast<ZharInt>(std::stoll(std::get<ZharString>(obj)));
        } catch (const std::exception&) {
            throw_error("Invalid literal for int()", "ZharValueError");
        }
    }
    
    if (std::holds_alternative<ZharBool>(obj)) {
        return std::get<ZharBool>(obj) ? ZharInt(1) : ZharInt(0);
    }
    
    throw_error("Cannot convert " + type_name(obj) + " to int", "ZharTypeError");
    return ZharValue{}; // unreachable
}

ZharValue ZharVM::builtin_float(const std::vector<ZharValue>& args) {
    if (args.empty() || args.size() > 1) {
        throw_error("float() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    
    if (std::holds_alternative<ZharFloat>(obj)) {
        return obj;
    }
    
    if (std::holds_alternative<ZharInt>(obj)) {
        return static_cast<ZharFloat>(std::get<ZharInt>(obj));
    }
    
    if (std::holds_alternative<ZharString>(obj)) {
        try {
            return std::stod(std::get<ZharString>(obj));
        } catch (const std::exception&) {
            throw_error("Invalid literal for float()", "ZharValueError");
        }
    }
    
    if (std::holds_alternative<ZharBool>(obj)) {
        return std::get<ZharBool>(obj) ? ZharFloat(1.0) : ZharFloat(0.0);
    }
    
    throw_error("Cannot convert " + type_name(obj) + " to float", "ZharTypeError");
    return ZharValue{}; // unreachable
}

ZharValue ZharVM::builtin_bool(const std::vector<ZharValue>& args) {
    if (args.empty()) {
        return false;
    }
    
    if (args.size() > 1) {
        throw_error("bool() takes at most 1 argument", "ZharTypeError");
    }
    
    return is_truthy(args[0]);
}

ZharValue ZharVM::builtin_type(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("type() takes exactly 1 argument", "ZharTypeError");
    }
    
    return type_name(args[0]);
}

// Math functions
ZharValue ZharVM::builtin_abs(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("abs() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    check_numeric(obj, "abs");
    
    if (std::holds_alternative<ZharInt>(obj)) {
        return std::abs(std::get<ZharInt>(obj));
    } else {
        return std::abs(std::get<ZharFloat>(obj));
    }
}

ZharValue ZharVM::builtin_sqrt(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("sqrt() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    check_numeric(obj, "sqrt");
    
    double val = std::holds_alternative<ZharInt>(obj) ? 
        static_cast<double>(std::get<ZharInt>(obj)) : std::get<ZharFloat>(obj);
    
    if (val < 0) {
        throw_error("Square root of negative number", "ZharValueError");
    }
    
    return std::sqrt(val);
}

ZharValue ZharVM::builtin_sin(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("sin() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    check_numeric(obj, "sin");
    
    double val = std::holds_alternative<ZharInt>(obj) ? 
        static_cast<double>(std::get<ZharInt>(obj)) : std::get<ZharFloat>(obj);
    
    return std::sin(val);
}

ZharValue ZharVM::builtin_cos(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("cos() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    check_numeric(obj, "cos");
    
    double val = std::holds_alternative<ZharInt>(obj) ? 
        static_cast<double>(std::get<ZharInt>(obj)) : std::get<ZharFloat>(obj);
    
    return std::cos(val);
}

ZharValue ZharVM::builtin_tan(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("tan() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    check_numeric(obj, "tan");
    
    double val = std::holds_alternative<ZharInt>(obj) ? 
        static_cast<double>(std::get<ZharInt>(obj)) : std::get<ZharFloat>(obj);
    
    return std::tan(val);
}

ZharValue ZharVM::builtin_log(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("log() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    check_numeric(obj, "log");
    
    double val = std::holds_alternative<ZharInt>(obj) ? 
        static_cast<double>(std::get<ZharInt>(obj)) : std::get<ZharFloat>(obj);
    
    if (val <= 0) {
        throw_error("Logarithm of non-positive number", "ZharValueError");
    }
    
    return std::log(val);
}

ZharValue ZharVM::builtin_exp(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw_error("exp() takes exactly 1 argument", "ZharTypeError");
    }
    
    const ZharValue& obj = args[0];
    check_numeric(obj, "exp");
    
    double val = std::holds_alternative<ZharInt>(obj) ? 
        static_cast<double>(std::get<ZharInt>(obj)) : std::get<ZharFloat>(obj);
    
    return std::exp(val);
}

ZharValue ZharVM::builtin_pow(const std::vector<ZharValue>& args) {
    if (args.size() != 2) {
        throw_error("pow() takes exactly 2 arguments", "ZharTypeError");
    }
    
    check_numeric(args[0], "pow");
    check_numeric(args[1], "pow");
    
    double base = std::holds_alternative<ZharInt>(args[0]) ? 
        static_cast<double>(std::get<ZharInt>(args[0])) : std::get<ZharFloat>(args[0]);
    double exp = std::holds_alternative<ZharInt>(args[1]) ? 
        static_cast<double>(std::get<ZharInt>(args[1])) : std::get<ZharFloat>(args[1]);
    
    return std::pow(base, exp);
}

ZharValue ZharVM::builtin_range(const std::vector<ZharValue>& args) {
    if (args.empty() || args.size() > 3) {
        throw_error("range() takes 1 to 3 arguments", "ZharTypeError");
    }
    
    int64_t start = 0, stop, step = 1;
    
    if (args.size() == 1) {
        if (!std::holds_alternative<ZharInt>(args[0])) {
            throw_error("range() arguments must be integers", "ZharTypeError");
        }
        stop = std::get<ZharInt>(args[0]);
    } else if (args.size() == 2) {
        if (!std::holds_alternative<ZharInt>(args[0]) || !std::holds_alternative<ZharInt>(args[1])) {
            throw_error("range() arguments must be integers", "ZharTypeError");
        }
        start = std::get<ZharInt>(args[0]);
        stop = std::get<ZharInt>(args[1]);
    } else { // args.size() == 3
        if (!std::holds_alternative<ZharInt>(args[0]) || 
            !std::holds_alternative<ZharInt>(args[1]) ||
            !std::holds_alternative<ZharInt>(args[2])) {
            throw_error("range() arguments must be integers", "ZharTypeError");
        }
        start = std::get<ZharInt>(args[0]);
        stop = std::get<ZharInt>(args[1]);
        step = std::get<ZharInt>(args[2]);
        
        if (step == 0) {
            throw_error("range() step argument must not be zero", "ZharValueError");
        }
    }
    
    std::vector<ZharValue> result;
    
    if (step > 0) {
        for (int64_t i = start; i < stop; i += step) {
            result.push_back(ZharValue(i));
        }
    } else {
        for (int64_t i = start; i > stop; i += step) {
            result.push_back(ZharValue(i));
        }
    }
    
    return create_zhar_list(result);
}

ZharValue ZharVM::builtin_min(const std::vector<ZharValue>& args) {
    if (args.empty()) {
        throw_error("min() expected at least 1 argument, got 0", "ZharTypeError");
    }
    
    if (args.size() == 1) {
        // If single argument is a list, find min in that list
        if (std::holds_alternative<std::shared_ptr<ZharList>>(args[0])) {
            auto list = std::get<std::shared_ptr<ZharList>>(args[0]);
            if (list->empty()) {
                throw_error("min() arg is an empty sequence", "ZharValueError");
            }
            
            ZharValue min_val = list->at(0);
            for (size_t i = 1; i < list->size(); i++) {
                if (compare_values(list->at(i), min_val, CompareOp::LT)) {
                    min_val = list->at(i);
                }
            }
            return min_val;
        }
    }
    
    // Find min among all arguments
    ZharValue min_val = args[0];
    for (size_t i = 1; i < args.size(); i++) {
        if (compare_values(args[i], min_val, CompareOp::LT)) {
            min_val = args[i];
        }
    }
    return min_val;
}

ZharValue ZharVM::builtin_max(const std::vector<ZharValue>& args) {
    if (args.empty()) {
        throw_error("max() expected at least 1 argument, got 0", "ZharTypeError");
    }
    
    if (args.size() == 1) {
        // If single argument is a list, find max in that list
        if (std::holds_alternative<std::shared_ptr<ZharList>>(args[0])) {
            auto list = std::get<std::shared_ptr<ZharList>>(args[0]);
            if (list->empty()) {
                throw_error("max() arg is an empty sequence", "ZharValueError");
            }
            
            ZharValue max_val = list->at(0);
            for (size_t i = 1; i < list->size(); i++) {
                if (compare_values(list->at(i), max_val, CompareOp::GT)) {
                    max_val = list->at(i);
                }
            }
            return max_val;
        }
    }
    
    // Find max among all arguments
    ZharValue max_val = args[0];
    for (size_t i = 1; i < args.size(); i++) {
        if (compare_values(args[i], max_val, CompareOp::GT)) {
            max_val = args[i];
        }
    }
    return max_val;
}

ZharValue ZharVM::builtin_sum(const std::vector<ZharValue>& args) {
    if (args.size() < 1 || args.size() > 2) {
        throw_error("sum() takes 1 or 2 arguments", "ZharTypeError");
    }
    
    ZharValue start_value = (args.size() == 2) ? args[1] : ZharValue(0);
    
    if (std::holds_alternative<std::shared_ptr<ZharList>>(args[0])) {
        auto list = std::get<std::shared_ptr<ZharList>>(args[0]);
        ZharValue result = start_value;
        
        for (size_t i = 0; i < list->size(); i++) {
            result = binary_add(result, list->at(i));
        }
        return result;
    } else {
        throw_error("sum() can't sum non-list", "ZharTypeError");
    }
    
    return start_value; // fallback
}

ZharValue ZharVM::builtin_round(const std::vector<ZharValue>& args) {
    if (args.size() < 1 || args.size() > 2) {
        throw_error("round() takes 1 or 2 arguments", "ZharTypeError");
    }
    
    check_numeric(args[0], "round");
    int32_t ndigits = (args.size() == 2) ? 
        (std::holds_alternative<ZharInt>(args[1]) ? static_cast<int32_t>(std::get<ZharInt>(args[1])) : 0) : 0;
    
    double value = std::holds_alternative<ZharInt>(args[0]) ? 
        static_cast<double>(std::get<ZharInt>(args[0])) : std::get<ZharFloat>(args[0]);
    
    if (ndigits == 0) {
        return static_cast<int64_t>(std::round(value));
    } else {
        double factor = std::pow(10.0, ndigits);
        return std::round(value * factor) / factor;
    }
}

// Static utility methods
void ZharVM::check_type(const ZharValue& value, ZharType expected, const std::string& operation) {
    if (get_type(value) != expected) {
        std::string msg = operation.empty() ? 
            "Expected " + std::to_string(static_cast<int>(expected)) + ", got " + type_name(value) :
            "Operation '" + operation + "' requires " + std::to_string(static_cast<int>(expected)) + 
            ", got " + type_name(value);
        throw ZharTypeError(msg);
    }
}

void ZharVM::check_numeric(const ZharValue& value, const std::string& operation) {
    if (!std::holds_alternative<ZharInt>(value) && !std::holds_alternative<ZharFloat>(value)) {
        std::string msg = operation.empty() ? 
            "Expected numeric type, got " + type_name(value) :
            "Operation '" + operation + "' requires numeric type, got " + type_name(value);
        throw ZharTypeError(msg);
    }
}

void ZharVM::check_not_null(const ZharValue& value, const std::string& operation) {
    if (std::holds_alternative<std::nullptr_t>(value)) {
        std::string msg = operation.empty() ? 
            "Unexpected null value" :
            "Operation '" + operation + "' cannot be performed on null value";
        throw ZharRuntimeError(msg);
    }
}

// Utility functions for value creation
ZharValue create_zhar_list(const std::vector<ZharValue>& items) {
    return std::make_shared<ZharList>(items);
}

ZharValue create_zhar_dict(const std::unordered_map<std::string, ZharValue>& items) {
    return std::make_shared<ZharDict>(items);
}

ZharValue create_native_function(const std::string& name, NativeFunction func) {
    return std::make_shared<ZharFunction>(name, func);
}

// ========================================
// Memory Management Implementation
// ========================================

void ZharVM::check_gc_needed() {
    if (!auto_gc_enabled_) return;
    
    allocation_count_++;
    
    // Check if GC is needed based on allocations or time
    auto now = std::chrono::steady_clock::now();
    auto time_since_gc = std::chrono::duration_cast<std::chrono::milliseconds>(now - last_gc_time_);
    
    bool allocation_threshold_reached = allocation_count_ >= gc_threshold_;
    bool time_threshold_reached = time_since_gc.count() > 5000; // 5 seconds
    
    if (allocation_threshold_reached || time_threshold_reached) {
        force_gc();
    }
}

void ZharVM::force_gc() {
    auto start_time = std::chrono::steady_clock::now();
    
    if (debug_mode_) {
        trace("Starting garbage collection...");
    }
    
    // Collect allocator garbage
    allocator_.collect_garbage();
    
    // Reset allocation counter
    allocation_count_ = 0;
    last_gc_time_ = std::chrono::steady_clock::now();
    
    // Update stats
    perf_stats_.gc_cycles++;
    auto end_time = std::chrono::steady_clock::now();
    auto gc_duration = std::chrono::duration_cast<std::chrono::nanoseconds>(end_time - start_time);
    perf_stats_.gc_time += gc_duration;
    
    if (debug_mode_) {
        trace("Garbage collection completed in " + 
              std::to_string(gc_duration.count() / 1000000.0) + "ms");
    }
}

void ZharVM::update_allocation_stats() {
    // Called after each instruction to update performance stats
    perf_stats_.total_instructions++;
}

void ZharVM::collect_garbage() {
    force_gc();
}

void ZharVM::optimize_memory_pools() {
    if (debug_mode_) {
        trace("Optimizing memory pools...");
    }
    
    allocator_.optimize_pools();
    
    if (debug_mode_) {
        trace("Memory pools optimized");
    }
}

void ZharVM::print_performance_report() const {
    std::cout << "\n========== Zhar VM Performance Report ==========" << std::endl;
    
    std::cout << "Execution Statistics:" << std::endl;
    std::cout << "  Total instructions executed: " << perf_stats_.total_instructions << std::endl;
    std::cout << "  Average instruction time: " << std::fixed << std::setprecision(3)
              << perf_stats_.avg_instruction_time() << " ns" << std::endl;
    std::cout << "  Total execution time: " << std::fixed << std::setprecision(3)
              << (perf_stats_.total_execution_time.count() / 1000000.0) << " ms" << std::endl;
    
    std::cout << "\nMemory Management:" << std::endl;
    std::cout << "  GC cycles: " << perf_stats_.gc_cycles << std::endl;
    std::cout << "  Total GC time: " << std::fixed << std::setprecision(3)
              << (perf_stats_.gc_time.count() / 1000000.0) << " ms" << std::endl;
    std::cout << "  GC overhead: " << std::fixed << std::setprecision(2);
    if (perf_stats_.total_execution_time.count() > 0) {
        double gc_percentage = (static_cast<double>(perf_stats_.gc_time.count()) / 
                               perf_stats_.total_execution_time.count()) * 100.0;
        std::cout << gc_percentage << "%";
    } else {
        std::cout << "0%";
    }
    std::cout << std::endl;
    
    std::cout << "  Auto-GC enabled: " << (auto_gc_enabled_ ? "Yes" : "No") << std::endl;
    std::cout << "  GC threshold: " << gc_threshold_ << " allocations" << std::endl;
    
    std::cout << "===============================================\n" << std::endl;
}

void ZharVM::print_memory_report() const {
    std::cout << "\n========== Zhar VM Memory Report ==========\n" << std::endl;
    allocator_.print_detailed_stats();
    std::cout << std::endl;
}

void ZharVM::reset_stats() {
    perf_stats_ = PerfStats{};
    allocation_count_ = 0;
    last_gc_time_ = std::chrono::steady_clock::now();
}

// ========================================
// Advanced String Operations
// ========================================

ZharValue ZharVM::builtin_split(const std::vector<ZharValue>& args) {
    if (args.empty() || args.size() > 2) {
        throw ZharTypeError("split() takes 1 or 2 arguments");
    }
    
    if (!std::holds_alternative<ZharString>(args[0])) {
        throw ZharTypeError("split() argument must be a string");
    }
    
    std::string text = std::get<ZharString>(args[0]);
    std::string separator = " "; // default space
    
    if (args.size() == 2) {
        if (!std::holds_alternative<ZharString>(args[1])) {
            throw ZharTypeError("split() separator must be a string");
        }
        separator = std::get<ZharString>(args[1]);
    }
    
    std::vector<ZharValue> result;
    
    if (separator.empty()) {
        // Split each character
        for (char c : text) {
            result.push_back(std::string(1, c));
        }
    } else {
        size_t start = 0;
        size_t end = text.find(separator);
        
        while (end != std::string::npos) {
            result.push_back(text.substr(start, end - start));
            start = end + separator.length();
            end = text.find(separator, start);
        }
        result.push_back(text.substr(start));
    }
    
    return std::make_shared<ZharList>(result);
}

ZharValue ZharVM::builtin_join(const std::vector<ZharValue>& args) {
    if (args.size() != 2) {
        throw ZharTypeError("join() takes exactly 2 arguments");
    }
    
    if (!std::holds_alternative<ZharString>(args[0])) {
        throw ZharTypeError("join() first argument must be a string (separator)");
    }
    
    if (!std::holds_alternative<std::shared_ptr<ZharList>>(args[1])) {
        throw ZharTypeError("join() second argument must be a list");
    }
    
    std::string separator = std::get<ZharString>(args[0]);
    auto list = std::get<std::shared_ptr<ZharList>>(args[1]);
    
    std::string result;
    const auto& items = list->items();
    
    for (size_t i = 0; i < items.size(); ++i) {
        if (i > 0) {
            result += separator;
        }
        
        // Convert item to string
        if (std::holds_alternative<ZharString>(items[i])) {
            result += std::get<ZharString>(items[i]);
        } else {
            result += to_string(items[i]);
        }
    }
    
    return result;
}

ZharValue ZharVM::builtin_replace(const std::vector<ZharValue>& args) {
    if (args.size() != 3) {
        throw ZharTypeError("replace() takes exactly 3 arguments");
    }
    
    if (!std::holds_alternative<ZharString>(args[0])) {
        throw ZharTypeError("replace() first argument must be a string");
    }
    
    if (!std::holds_alternative<ZharString>(args[1]) || 
        !std::holds_alternative<ZharString>(args[2])) {
        throw ZharTypeError("replace() old and new arguments must be strings");
    }
    
    std::string text = std::get<ZharString>(args[0]);
    std::string old_str = std::get<ZharString>(args[1]);
    std::string new_str = std::get<ZharString>(args[2]);
    
    if (old_str.empty()) {
        return text; // Can't replace empty string
    }
    
    std::string result = text;
    size_t pos = 0;
    
    while ((pos = result.find(old_str, pos)) != std::string::npos) {
        result.replace(pos, old_str.length(), new_str);
        pos += new_str.length();
    }
    
    return result;
}

ZharValue ZharVM::builtin_find(const std::vector<ZharValue>& args) {
    if (args.size() < 2 || args.size() > 3) {
        throw ZharTypeError("find() takes 2 or 3 arguments");
    }
    
    if (!std::holds_alternative<ZharString>(args[0]) || 
        !std::holds_alternative<ZharString>(args[1])) {
        throw ZharTypeError("find() string and substring must be strings");
    }
    
    std::string text = std::get<ZharString>(args[0]);
    std::string substr = std::get<ZharString>(args[1]);
    size_t start = 0;
    
    if (args.size() == 3) {
        if (!std::holds_alternative<ZharInt>(args[2])) {
            throw ZharTypeError("find() start position must be an integer");
        }
        ZharInt start_int = std::get<ZharInt>(args[2]);
        if (start_int < 0) {
            start = 0;
        } else {
            start = static_cast<size_t>(start_int);
        }
    }
    
    if (start >= text.length()) {
        return ZharInt(-1); // Not found
    }
    
    size_t pos = text.find(substr, start);
    if (pos == std::string::npos) {
        return ZharInt(-1);
    }
    
    return ZharInt(static_cast<long>(pos));
}

ZharValue ZharVM::builtin_format(const std::vector<ZharValue>& args) {
    if (args.empty()) {
        throw ZharTypeError("format() requires at least 1 argument");
    }
    
    if (!std::holds_alternative<ZharString>(args[0])) {
        throw ZharTypeError("format() first argument must be a string");
    }
    
    std::string format_str = std::get<ZharString>(args[0]);
    std::string result;
    
    size_t arg_index = 1;
    size_t pos = 0;
    
    while (pos < format_str.length()) {
        size_t brace_pos = format_str.find('{', pos);
        if (brace_pos == std::string::npos) {
            result += format_str.substr(pos);
            break;
        }
        
        result += format_str.substr(pos, brace_pos - pos);
        
        size_t close_brace = format_str.find('}', brace_pos);
        if (close_brace == std::string::npos) {
            throw ZharRuntimeError("Unclosed '{' in format string");
        }
        
        if (brace_pos + 1 == close_brace) {
            // Empty braces - use next argument
            if (arg_index >= args.size()) {
                throw ZharRuntimeError("Not enough arguments for format string");
            }
            result += to_string(args[arg_index]);
            arg_index++;
        } else {
            // Parse index in braces
            std::string index_str = format_str.substr(brace_pos + 1, close_brace - brace_pos - 1);
            try {
                size_t index = std::stoul(index_str) + 1; // +1 because format string is args[0]
                if (index >= args.size()) {
                    throw ZharRuntimeError("Format index out of range");
                }
                result += to_string(args[index]);
            } catch (const std::exception&) {
                throw ZharRuntimeError("Invalid format index: " + index_str);
            }
        }
        
        pos = close_brace + 1;
    }
    
    return result;
}

ZharValue ZharVM::builtin_upper(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw ZharTypeError("upper() takes exactly 1 argument");
    }
    
    if (!std::holds_alternative<ZharString>(args[0])) {
        throw ZharTypeError("upper() argument must be a string");
    }
    
    std::string text = std::get<ZharString>(args[0]);
    std::string result = text;
    
    std::transform(result.begin(), result.end(), result.begin(), 
                   [](unsigned char c) { return std::toupper(c); });
    
    return result;
}

ZharValue ZharVM::builtin_lower(const std::vector<ZharValue>& args) {
    if (args.size() != 1) {
        throw ZharTypeError("lower() takes exactly 1 argument");
    }
    
    if (!std::holds_alternative<ZharString>(args[0])) {
        throw ZharTypeError("lower() argument must be a string");
    }
    
    std::string text = std::get<ZharString>(args[0]);
    std::string result = text;
    
    std::transform(result.begin(), result.end(), result.begin(), 
                   [](unsigned char c) { return std::tolower(c); });
    
    return result;
}

ZharValue ZharVM::builtin_strip(const std::vector<ZharValue>& args) {
    if (args.size() > 2) {
        throw ZharTypeError("strip() takes 1 or 2 arguments");
    }
    
    if (!std::holds_alternative<ZharString>(args[0])) {
        throw ZharTypeError("strip() first argument must be a string");
    }
    
    std::string text = std::get<ZharString>(args[0]);
    std::string chars = " \t\n\r\f\v"; // default whitespace
    
    if (args.size() == 2) {
        if (!std::holds_alternative<ZharString>(args[1])) {
            throw ZharTypeError("strip() chars argument must be a string");
        }
        chars = std::get<ZharString>(args[1]);
    }
    
    // Trim from start
    text.erase(text.begin(), std::find_if(text.begin(), text.end(),
        [&chars](unsigned char ch) {
            return chars.find(ch) == std::string::npos;
        }));
    
    // Trim from end
    text.erase(std::find_if(text.rbegin(), text.rend(),
        [&chars](unsigned char ch) {
            return chars.find(ch) == std::string::npos;
        }).base(), text.end());
    
    return text;
}

} // namespace zhar