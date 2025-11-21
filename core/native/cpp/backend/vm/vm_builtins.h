/**
 * ЖАР C++ Core v2 - VM Builtin Functions
 * 
 * Builtin функции за паралелизъм и системни операции
 */

#ifndef ZHAR_VM_BUILTINS_H
#define ZHAR_VM_BUILTINS_H

#include "vm.h"
#include "../../parallel/task.h"
#include "../../parallel/channel.h"
#include <functional>
#include <memory>
#include <unordered_map>

namespace zhar {
namespace backend {

// Native function signature
using NativeFunction = std::function<Value(VM& vm, const std::vector<Value>& args)>;

/**
 * Builtin функции регистър
 * 
 * Регистрира и управлява native функции достъпни от ЖАР код
 */
class BuiltinRegistry {
public:
    static BuiltinRegistry& instance();
    
    // Register builtin function
    void register_builtin(const std::string& name, NativeFunction func);
    
    // Check if function is builtin
    bool is_builtin(const std::string& name) const;
    
    // Call builtin function
    Value call_builtin(VM& vm, const std::string& name, const std::vector<Value>& args);
    
    // Get all registered builtin names
    std::vector<std::string> get_builtin_names() const;
    
private:
    BuiltinRegistry() = default;
    ~BuiltinRegistry() = default;
    
    // Non-copyable
    BuiltinRegistry(const BuiltinRegistry&) = delete;
    BuiltinRegistry& operator=(const BuiltinRegistry&) = delete;
    
    std::unordered_map<std::string, NativeFunction> builtins_;
};

/**
 * Инициализация на всички builtin функции
 */
void initialize_builtins();

// Parallel builtin functions
namespace builtins {

// spawn(func, ...args) -> TaskHandle
Value spawn(VM& vm, const std::vector<Value>& args);

// await(task_handle) -> result
Value await(VM& vm, const std::vector<Value>& args);

// channel(buffer_size) -> ChannelHandle
Value channel(VM& vm, const std::vector<Value>& args);

// send(channel_handle, value) -> bool
Value send(VM& vm, const std::vector<Value>& args);

// receive(channel_handle) -> value
Value receive(VM& vm, const std::vector<Value>& args);

// close_channel(channel_handle)
Value close_channel(VM& vm, const std::vector<Value>& args);

// wait_all() -> void
Value wait_all(VM& vm, const std::vector<Value>& args);

// parallel_map(array, func) -> array
Value parallel_map(VM& vm, const std::vector<Value>& args);

// parallel_reduce(array, func, initial) -> value
Value parallel_reduce(VM& vm, const std::vector<Value>& args);

} // namespace builtins

} // namespace backend
} // namespace zhar

#endif // ZHAR_VM_BUILTINS_H

