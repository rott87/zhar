/**
 * ЖАР C++ Core v2 - VM Builtin Functions Implementation
 */

#include "vm_builtins.h"
#include "vm_parallel.h"
#include "vm_error.h"
#include <stdexcept>
#include <algorithm>
#include <numeric>

namespace zhar {
namespace backend {

BuiltinRegistry& BuiltinRegistry::instance() {
    static BuiltinRegistry instance;
    return instance;
}

void BuiltinRegistry::register_builtin(const std::string& name, NativeFunction func) {
    builtins_[name] = std::move(func);
}

bool BuiltinRegistry::is_builtin(const std::string& name) const {
    return builtins_.find(name) != builtins_.end();
}

Value BuiltinRegistry::call_builtin(VM& vm, const std::string& name, const std::vector<Value>& args) {
    auto it = builtins_.find(name);
    if (it == builtins_.end()) {
        throw std::runtime_error("Builtin функция '" + name + "' не е намерена");
    }
    return it->second(vm, args);
}

std::vector<std::string> BuiltinRegistry::get_builtin_names() const {
    std::vector<std::string> names;
    names.reserve(builtins_.size());
    for (const auto& pair : builtins_) {
        names.push_back(pair.first);
    }
    return names;
}

// Task handle wrapper
struct TaskHandle {
    std::shared_ptr<parallel::VoidTaskResult> void_task;
    std::shared_ptr<void> typed_task;  // For typed tasks (future<T>)
    bool is_void;
    
    TaskHandle() : is_void(true) {}
};

// Channel handle wrapper
template<typename T>
struct ChannelHandle {
    std::shared_ptr<parallel::Channel<T>> channel;
    
    ChannelHandle(size_t buffer_size = 0) 
        : channel(std::make_shared<parallel::Channel<T>>(buffer_size)) {}
};

// Storage for task and channel handles in VM
// We'll use a simple ID-based system stored in VM globals
static const std::string TASK_HANDLE_PREFIX = "__task_handle_";
static const std::string CHANNEL_HANDLE_PREFIX = "__channel_handle_";
static uint64_t next_task_id = 1;
static uint64_t next_channel_id = 1;

void initialize_builtins() {
    auto& registry = BuiltinRegistry::instance();
    
    // Parallel functions
    registry.register_builtin("spawn", builtins::spawn);
    registry.register_builtin("await", builtins::await);
    registry.register_builtin("channel", builtins::channel);
    registry.register_builtin("send", builtins::send);
    registry.register_builtin("receive", builtins::receive);
    registry.register_builtin("close_channel", builtins::close_channel);
    registry.register_builtin("wait_all", builtins::wait_all);
    registry.register_builtin("parallel_map", builtins::parallel_map);
    registry.register_builtin("parallel_reduce", builtins::parallel_reduce);
}

namespace builtins {

Value spawn(VM& vm, const std::vector<Value>& args) {
    if (args.empty()) {
        throw vm_error::argument_error("spawn() изисква поне функция за изпълнение", "spawn");
    }
    
    // For now, spawn is a placeholder - full implementation requires
    // ability to execute ЖАР functions in parallel context
    // This would require storing function references and executing them in thread pool
    
    // Check if VM is ParallelVM (using static_cast since VM now has virtual destructor)
    ParallelVM* parallel_vm = nullptr;
    try {
        parallel_vm = dynamic_cast<ParallelVM*>(&vm);
    } catch (...) {
        // Fallback if dynamic_cast fails
    }
    if (!parallel_vm) {
        throw vm_error::parallel_error("spawn() изисква ParallelVM");
    }
    
    // Create a simple task that returns a value
    // In full implementation, this would execute a ЖАР function
    std::string task_id = TASK_HANDLE_PREFIX + std::to_string(next_task_id++);
    
    // Store task handle placeholder
    vm.set_variable(task_id, Value(static_cast<double>(next_task_id - 1)));
    
    // Return task handle ID
    return Value(task_id);
}

Value await(VM& vm, const std::vector<Value>& args) {
    if (args.empty()) {
        throw vm_error::argument_error("await() изисква task handle", "await");
    }
    
    std::string task_id = args[0].as_string();
    
    // In full implementation, this would wait for task completion
    // and return its result
    
    // For now, return placeholder
    return Value(0.0);
}

Value channel(VM& vm, const std::vector<Value>& args) {
    size_t buffer_size = 0;
    if (!args.empty()) {
        buffer_size = static_cast<size_t>(args[0].as_number());
    }
    
    std::string channel_id = CHANNEL_HANDLE_PREFIX + std::to_string(next_channel_id++);
    
    // Store channel handle placeholder
    vm.set_variable(channel_id, Value(static_cast<double>(next_channel_id - 1)));
    
    return Value(channel_id);
}

Value send(VM& vm, const std::vector<Value>& args) {
    if (args.size() < 2) {
        throw vm_error::argument_error("send() изисква channel handle и стойност", "send");
    }
    
    std::string channel_id = args[0].as_string();
    // In full implementation, this would send value to channel
    
    return Value(true);
}

Value receive(VM& vm, const std::vector<Value>& args) {
    if (args.empty()) {
        throw vm_error::argument_error("receive() изисква channel handle", "receive");
    }
    
    std::string channel_id = args[0].as_string();
    // In full implementation, this would receive value from channel
    
    return Value(0.0);
}

Value close_channel(VM& vm, const std::vector<Value>& args) {
    if (args.empty()) {
        throw vm_error::argument_error("close_channel() изисква channel handle", "close_channel");
    }
    
    std::string channel_id = args[0].as_string();
    // In full implementation, this would close the channel
    
    return Value();
}

Value wait_all(VM& vm, const std::vector<Value>& args) {
    ParallelVM* parallel_vm = nullptr;
    try {
        parallel_vm = dynamic_cast<ParallelVM*>(&vm);
    } catch (...) {
        // Fallback if dynamic_cast fails
    }
    if (!parallel_vm) {
        throw vm_error::parallel_error("wait_all() изисква ParallelVM");
    }
    
    // Wait for all tasks to complete
    parallel_vm->wait_all_tasks();
    
    // Return number of completed tasks
    auto stats = parallel_vm->get_thread_pool_stats();
    return Value(static_cast<double>(stats.completed_tasks));
}

Value parallel_map(VM& vm, const std::vector<Value>& args) {
    if (args.size() < 2) {
        throw vm_error::argument_error("parallel_map() изисква масив и функция", "parallel_map");
    }
    
    // Placeholder - full implementation would:
    // 1. Extract array from args[0]
    // 2. Extract function from args[1]
    // 3. Apply function to each element in parallel
    // 4. Return new array
    
    return Value();
}

Value parallel_reduce(VM& vm, const std::vector<Value>& args) {
    if (args.size() < 3) {
        throw vm_error::argument_error("parallel_reduce() изисква масив, функция и начална стойност", "parallel_reduce");
    }
    
    // Placeholder - full implementation would:
    // 1. Extract array from args[0]
    // 2. Extract reducer function from args[1]
    // 3. Extract initial value from args[2]
    // 4. Apply reducer in parallel
    // 5. Return result
    
    return Value(0.0);
}

} // namespace builtins

} // namespace backend
} // namespace zhar

