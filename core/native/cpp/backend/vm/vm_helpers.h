/**
 * ЖАР C++ Core v2 - VM Helper Functions
 * 
 * Convenience функции за по-лесна работа с VM
 */

#ifndef ZHAR_VM_HELPERS_H
#define ZHAR_VM_HELPERS_H

#include "vm.h"
#include "vm_parallel.h"
#include "vm_utils.h"
#include "vm_error.h"
#include "vm_perf.h"
#include <expected>
#include <string>
#include <vector>
#include <memory>
#include <functional>

namespace zhar {
namespace backend {

/**
 * Helper функции за работа с VM
 */
namespace vm_helpers {

/**
 * Execute code string and return result
 */
inline std::expected<Value, std::string> eval_string(VM& vm, const std::string& code) {
    try {
        // This is a placeholder - full implementation would compile and execute
        // For now, return error
        return std::unexpected("eval_string requires full compiler integration");
    } catch (const VMException& e) {
        return std::unexpected(e.full_message());
    } catch (const std::exception& e) {
        return std::unexpected(std::string("Error: ") + e.what());
    }
}

/**
 * Execute code string with ParallelVM
 */
inline std::expected<Value, std::string> eval_string_parallel(
    ParallelVM& vm, const std::string& code) {
    return eval_string(vm, code);
}

/**
 * Set multiple variables at once
 */
inline void set_variables(VM& vm, 
                         const std::vector<std::pair<std::string, Value>>& vars) {
    for (const auto& [name, value] : vars) {
        vm.set_variable(name, value);
    }
}

/**
 * Get multiple variables at once
 */
inline std::vector<std::pair<std::string, Value>> get_variables(
    VM& vm, const std::vector<std::string>& names) {
    std::vector<std::pair<std::string, Value>> result;
    result.reserve(names.size());
    
    for (const auto& name : names) {
        Value value = vm.get_variable(name);
        result.emplace_back(name, value);
    }
    
    return result;
}

/**
 * Execute code with timeout
 */
template<typename Duration>
inline std::expected<Value, std::string> eval_with_timeout(
    VM& vm, const std::string& code, Duration timeout) {
    // Placeholder - would require async execution
    return std::unexpected("Timeout execution not yet implemented");
}

/**
 * Execute code with custom error handler
 */
inline Value eval_with_handler(VM& vm, const std::string& code,
                               std::function<void(const VMException&)> error_handler) {
    try {
        // Execute code
        return Value(); // Placeholder
    } catch (const VMException& e) {
        error_handler(e);
        throw;
    }
}

/**
 * Create VM with default configuration
 */
inline std::unique_ptr<VM> create_vm(bool debug_mode = false, 
                                     bool profiling = false) {
    auto vm = std::make_unique<VM>();
    vm->set_debug_mode(debug_mode);
    vm->enable_profiling(profiling);
    return vm;
}

/**
 * Create ParallelVM with default configuration
 */
inline std::unique_ptr<ParallelVM> create_parallel_vm(
    size_t num_workers = std::thread::hardware_concurrency(),
    bool debug_mode = false,
    bool profiling = false) {
    auto vm = std::make_unique<ParallelVM>(num_workers);
    vm->set_debug_mode(debug_mode);
    vm->enable_profiling(profiling);
    return vm;
}

/**
 * Execute code with performance profiling
 */
inline std::pair<Value, VMPerformanceStats> eval_with_profiling(
    VM& vm, const std::string& code) {
    VMPerformanceProfiler profiler;
    profiler.start();
    
    auto result = eval_string(vm, code);
    
    profiler.stop();
    
    if (result.has_value()) {
        return {result.value(), profiler.get_stats()};
    } else {
        return {Value(), profiler.get_stats()};
    }
}

/**
 * Batch execute multiple code strings
 */
inline std::vector<std::expected<Value, std::string>> batch_eval(
    VM& vm, const std::vector<std::string>& code_strings) {
    std::vector<std::expected<Value, std::string>> results;
    results.reserve(code_strings.size());
    
    for (const auto& code : code_strings) {
        results.push_back(eval_string(vm, code));
    }
    
    return results;
}

/**
 * Execute code with variable context
 */
inline std::expected<Value, std::string> eval_with_context(
    VM& vm, const std::string& code,
    const std::vector<std::pair<std::string, Value>>& context) {
    // Save current variables
    std::vector<std::pair<std::string, Value>> saved;
    for (const auto& [name, _] : context) {
        Value value = vm.get_variable(name);
        saved.emplace_back(name, value);
    }
    
    // Set context variables
    set_variables(vm, context);
    
    // Execute code
    auto result = eval_string(vm, code);
    
    // Restore saved variables
    set_variables(vm, saved);
    
    return result;
}

} // namespace vm_helpers

} // namespace backend
} // namespace zhar

#endif // ZHAR_VM_HELPERS_H

