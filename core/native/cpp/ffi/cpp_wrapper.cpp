/**
 * ЖАР C++ Core v2 - C++ Wrapper API Implementation
 */

#include "cpp_wrapper.h"
#include "../backend/vm/vm_builtins.h"
#include "../frontend/lexer/token.h"
#include "../frontend/parser/parser.h"
#include "../ir/zir/zir_generator.h"
#include <sstream>
#include <stdexcept>

namespace zhar {

// Value implementation
Value Value::from_vm_value(const backend::Value& vm_value) {
    switch (vm_value.type) {
        case backend::Value::NUMBER:
            return Value(vm_value.as_number());
        case backend::Value::STRING:
            return Value(vm_value.as_string());
        case backend::Value::BOOLEAN:
            return Value(vm_value.as_boolean());
        case backend::Value::NULL_VAL:
        default:
            return Value();
    }
}

backend::Value Value::to_vm_value() const {
    switch (type_) {
        case Type::Number:
            return backend::Value(number_);
        case Type::String:
            return backend::Value(string_);
        case Type::Boolean:
            return backend::Value(boolean_);
        case Type::Null:
        default:
            return backend::Value();
    }
}

// Module implementation
detail::expected<Module, std::string> Module::compile(const std::string& source) {
    try {
        // Lex
        frontend::Lexer lexer(source);
        auto tokens = lexer.tokenize();
        
        if (lexer.has_errors()) {
            std::ostringstream oss;
            for (const auto& error : lexer.get_errors()) {
                oss << error.message;
                if (error.range.is_valid()) {
                    oss << " (line " << error.range.start_line << ")";
                }
                oss << "\n";
            }
            return detail::unexpected(oss.str());
        }
        
        // Parse
        frontend::Parser parser(tokens);
        auto ast = parser.parse();
        
        if (parser.has_errors()) {
            std::ostringstream oss;
            for (const auto& error : parser.get_errors()) {
                oss << error.message;
                if (error.range.is_valid()) {
                    oss << " (line " << error.range.start_line << ")";
                }
                oss << "\n";
            }
            return detail::unexpected(oss.str());
        }
        
        // Generate ZIR
        ir::ZirGenerator generator;
        ir::ZirProgram zir = generator.generate(*ast);
        
        return Module(std::move(zir));
    } catch (const std::exception& e) {
        return detail::unexpected(std::string("Compilation error: ") + e.what());
    }
}

detail::expected<Value, std::string> Module::execute() {
    try {
        backend::VM vm;
        return execute_with(vm);
    } catch (const std::exception& e) {
        return detail::unexpected(std::string("Execution error: ") + e.what());
    }
}

detail::expected<Value, std::string> Module::execute_with(backend::VM& vm) {
    try {
        vm.execute(zir_program_);
        if (vm.has_result()) {
            return Value::from_vm_value(vm.get_result());
        }
        return Value(); // Null result
    } catch (const std::exception& e) {
        return detail::unexpected(std::string("Execution error: ") + e.what());
    }
}

// Engine implementation
Engine::Engine() {
    // Initialize builtin functions
    backend::initialize_builtins();
    
    // Create VM
    vm_ = std::make_unique<backend::VM>();
    
    // Note: Compiler is created on-demand if needed
    // For now, we compile directly in eval()
}

Engine::~Engine() = default;

detail::expected<Value, std::string> Engine::eval(const std::string& source) {
    return eval_with(source, *vm_);
}

detail::expected<Value, std::string> Engine::eval_with(const std::string& source, backend::VM& vm) {
    try {
        // Compile
        auto module_result = Module::compile(source);
        if (!module_result.has_value()) {
            return detail::unexpected(module_result.error());
        }
        
        // Execute
        return module_result->execute_with(vm);
    } catch (const std::exception& e) {
        return detail::unexpected(std::string("Error: ") + e.what());
    }
}

void Engine::set_global(const std::string& name, const Value& value) {
    vm_->set_variable(name, value.to_vm_value());
}

std::optional<Value> Engine::get_global(const std::string& name) const {
    backend::Value vm_value = vm_->get_variable(name);
    if (vm_value.type == backend::Value::NULL_VAL) {
        return std::nullopt;
    }
    return Value::from_vm_value(vm_value);
}

// ParallelEngine implementation
ParallelEngine::ParallelEngine(size_t num_workers) {
    // Initialize builtin functions
    backend::initialize_builtins();
    
    // Create ParallelVM
    vm_ = std::make_unique<backend::ParallelVM>(num_workers);
}

ParallelEngine::~ParallelEngine() = default;

} // namespace zhar

