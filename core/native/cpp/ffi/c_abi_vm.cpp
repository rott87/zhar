/**
 * ЖАР C++ Core - VM C ABI Implementation
 */

#include "c_abi_vm.h"
#include "../../backend/vm/vm.h"
#include "../../backend/vm/vm_builtins.h"
#include "../../ir/zir/zir.h"
#include "../../ir/zir/zir_generator.h"
#include "../../frontend/lexer/token.h"  // Contains Lexer class
#include "../../frontend/parser/parser.h"
#include <string>
#include <memory>
#include <cstring>

// Internal VM wrapper
struct ZharVM {
    zhar::backend::VM vm;
    std::string last_error;
    uint32_t error_line;
    uint32_t error_col;
    
    ZharVM() : error_line(0), error_col(0) {}
};

extern "C" {

ZharVMHandle zhar_vm_create(void) {
    try {
        // Initialize builtin functions
        zhar::backend::initialize_builtins();
        return new ZharVM();
    } catch (...) {
        return nullptr;
    }
}

void zhar_vm_destroy(ZharVMHandle vm) {
    if (vm) {
        delete vm;
    }
}

static ZharValue convert_to_c_value(const zhar::backend::Value& cpp_value) {
    ZharValue result;
    
    switch (cpp_value.type) {
        case zhar::backend::Value::NUMBER:
            result.type = ZHAR_VALUE_NUMBER;
            result.data.number = cpp_value.as_number();
            break;
        case zhar::backend::Value::STRING: {
            result.type = ZHAR_VALUE_STRING;
            // String is owned by VM, we need to store it
            // For now, return a pointer to internal storage
            // TODO: Implement proper string lifetime management
            // Проблем: string стойностите се копират, но оригиналните низове
            // могат да се унищожат след извикването на функцията
            // Решение: Използване на interned strings или copy-on-write
            // Изисква: String interning система или shared_ptr<string>
            static thread_local std::string string_storage;
            string_storage = cpp_value.as_string();
            result.data.string = string_storage.c_str();
            break;
        }
        case zhar::backend::Value::BOOLEAN:
            result.type = ZHAR_VALUE_BOOLEAN;
            result.data.boolean = cpp_value.as_boolean() ? 1 : 0;
            break;
        case zhar::backend::Value::NULL_VAL:
        default:
            result.type = ZHAR_VALUE_NULL;
            result.data.number = 0.0;
            break;
    }
    
    return result;
}

ZharVMResult zhar_vm_eval_string(ZharVMHandle vm, const char* source) {
    ZharVMResult result;
    result.success = 0;
    result.error_message = nullptr;
    result.error_line = 0;
    result.error_col = 0;
    result.value.type = ZHAR_VALUE_NULL;
    result.value.data.number = 0.0;
    
    if (!vm || !source) {
        result.error_message = "Invalid arguments";
        return result;
    }
    
    try {
        // Lex
        zhar::frontend::Lexer lexer(source);
        auto tokens = lexer.tokenize();
        
        if (!tokens.empty() && tokens.back().kind == zhar::frontend::TokenKind::ERROR_TOKEN) {
            vm->last_error = "Lexer error";
            vm->error_line = tokens.back().span.start_line;
            vm->error_col = tokens.back().span.start_col;
            result.error_message = vm->last_error.c_str();
            result.error_line = vm->error_line;
            result.error_col = vm->error_col;
            return result;
        }
        
        // Parse
        zhar::frontend::Parser parser(tokens);
        auto ast = parser.parse();
        
        // Check for parser errors
        if (parser.has_errors()) {
            const auto& errors = parser.get_errors();
            if (!errors.empty()) {
                const auto& first_error = errors[0];
                vm->last_error = first_error.message;
                vm->error_line = first_error.range.start_line;
                vm->error_col = first_error.range.start_col;
                result.error_message = vm->last_error.c_str();
                result.error_line = vm->error_line;
                result.error_col = vm->error_col;
                result.success = 0;
                return result;
            }
        }
        
        if (!ast) {
            vm->last_error = "Parser error: failed to parse";
            vm->error_line = 1;
            vm->error_col = 1;
            result.error_message = vm->last_error.c_str();
            result.error_line = vm->error_line;
            result.error_col = vm->error_col;
            result.success = 0;
            return result;
        }
        
        // Generate ZIR
        zhar::ir::ZirGenerator generator;
        zhar::ir::ZirProgram zir_program = generator.generate(*ast);
        
        // Execute
        vm->vm.execute(zir_program);
        
        // Get result from VM stack
        if (vm->vm.has_result()) {
            auto cpp_value = vm->vm.get_result();
            
            switch (cpp_value.type) {
                case zhar::backend::Value::NUMBER: {
                    result.value.type = ZHAR_VALUE_NUMBER;
                    result.value.data.number = cpp_value.as_number();
                    break;
                }
                case zhar::backend::Value::STRING: {
                    result.value.type = ZHAR_VALUE_STRING;
                    // Store string in VM's last_error temporarily (not ideal, but works)
                    // In production, use proper string storage
                    vm->last_error = cpp_value.as_string();
                    result.value.data.string = vm->last_error.c_str();
                    break;
                }
                case zhar::backend::Value::BOOLEAN: {
                    result.value.type = ZHAR_VALUE_BOOLEAN;
                    result.value.data.boolean = cpp_value.as_boolean() ? 1 : 0;
                    break;
                }
                case zhar::backend::Value::NULL_VAL:
                default: {
                    result.value.type = ZHAR_VALUE_NULL;
                    result.value.data.number = 0.0;
                    break;
                }
            }
            result.success = 1;
        } else {
            result.success = 1;
            result.value.type = ZHAR_VALUE_NULL;
            result.value.data.number = 0.0;
        }
        
    } catch (const std::exception& e) {
        vm->last_error = std::string("Exception: ") + e.what();
        result.error_message = vm->last_error.c_str();
    } catch (...) {
        vm->last_error = "Unknown error";
        result.error_message = vm->last_error.c_str();
    }
    
    return result;
}

const char* zhar_vm_get_last_error(ZharVMHandle vm) {
    if (!vm) {
        return nullptr;
    }
    return vm->last_error.empty() ? nullptr : vm->last_error.c_str();
}

int zhar_vm_set_global(ZharVMHandle vm, const char* name, const ZharValue* value) {
    if (!vm || !name || !value) {
        return 0;
    }
    
    try {
        zhar::backend::Value cpp_value;
        
        switch (value->type) {
            case ZHAR_VALUE_NUMBER:
                cpp_value = zhar::backend::Value(value->data.number);
                break;
            case ZHAR_VALUE_STRING:
                cpp_value = zhar::backend::Value(std::string(value->data.string));
                break;
            case ZHAR_VALUE_BOOLEAN:
                cpp_value = zhar::backend::Value(value->data.boolean != 0);
                break;
            case ZHAR_VALUE_NULL:
            default:
                cpp_value = zhar::backend::Value();
                break;
        }
        
        vm->vm.set_variable(name, cpp_value);
        return 1;
    } catch (...) {
        return 0;
    }
}

int zhar_vm_get_global(ZharVMHandle vm, const char* name, ZharValue* out_value) {
    if (!vm || !name || !out_value) {
        return 0;
    }
    
    try {
        auto cpp_value = vm->vm.get_variable(name);
        *out_value = convert_to_c_value(cpp_value);
        return 1;
    } catch (...) {
        return 0;
    }
}

} // extern "C"

