/**
 * ЖАР C++ Core v2 - VM (Threaded Interpreter)
 * 
 * Direct threaded dispatch за високопроизводителност
 */

#ifndef ZHAR_VM_H
#define ZHAR_VM_H

#include "../../ir/zir/zir.h"
#include <cstdint>
#include <vector>
#include <stack>
#include <unordered_map>
#include <memory>

// Export for shared library
#ifdef _WIN32
    #define ZHAR_EXPORT __declspec(dllexport)
#else
    #define ZHAR_EXPORT __attribute__((visibility("default")))
#endif

namespace zhar {
namespace backend {

// Value representation
struct Value {
    enum Type {
        NUMBER,
        STRING,
        BOOLEAN,
        NULL_VAL
    };
    
    Type type;
    std::variant<double, std::string, bool> data;
    
    Value() : type(NULL_VAL), data(false) {}
    explicit Value(double n) : type(NUMBER), data(n) {}
    explicit Value(const std::string& s) : type(STRING), data(s) {}
    explicit Value(bool b) : type(BOOLEAN), data(b) {}
    
    double as_number() const;
    std::string as_string() const;
    bool as_boolean() const;
    bool is_truthy() const;
};

// VM (Threaded Interpreter)
class ZHAR_EXPORT VM {
public:
    VM();
    virtual ~VM();  // Virtual деструктор за dynamic_cast поддръжка
    
    // Execute ZIR program
    void execute(const ir::ZirProgram& program);
    
    // Stack operations
    void push(const Value& value);
    Value pop();
    Value peek(size_t offset = 0) const;
    
    // Variable operations
    void set_variable(const std::string& name, const Value& value);
    Value get_variable(const std::string& name) const;
    
    // Execution state
    bool is_running() const { return running; }
    void halt() { running = false; }
    
    // Debug mode
    void set_debug_mode(bool enabled) { debug_mode_ = enabled; }
    bool is_debug_mode() const { return debug_mode_; }
    
    // Result extraction (for C API)
    Value get_result() const;  // Get top of stack (result value)
    bool has_result() const { return !stack.empty(); }
    
    // Performance profiling (optional)
    void enable_profiling(bool enabled) { profiling_enabled_ = enabled; }
    bool is_profiling_enabled() const { return profiling_enabled_; }
    
private:
    std::vector<Value> stack;
    std::unordered_map<std::string, Value> globals;
    std::vector<std::unordered_map<std::string, Value>> locals;  // Call stack frames
    
    const ir::ZirProgram* current_program;
    size_t ip;  // Instruction pointer
    bool running;
    bool debug_mode_;  // Debug mode with additional checks
    bool profiling_enabled_;  // Performance profiling enabled
    
    // Threaded dispatch (labels for computed goto)
    void* dispatch_table[256];  // Up to 256 opcodes
    
    // Instruction handlers
    void handle_push_number(double value);
    void handle_push_string(const std::string& value);
    void handle_push_boolean(bool value);
    void handle_load_var(const std::string& name);
    void handle_store_var(const std::string& name);
    void handle_add();
    void handle_sub();
    void handle_mul();
    void handle_div();
    void handle_print();
    void handle_jump(uint32_t offset);
    void handle_jump_if_false(uint32_t offset);
    void handle_call(uint32_t arg_count);
    void handle_return();
    
    // Builtin functions support
    bool call_builtin(const std::string& name, uint32_t arg_count);
    
    // Helper
    void init_dispatch_table();
};

// JIT Hook interface (за бъдещо разширение)
class JitHook {
public:
    virtual ~JitHook() = default;
    virtual void on_hot_path(const ir::ZirProgram& program, size_t start_ip, size_t end_ip) = 0;
    virtual bool should_jit_compile(const ir::ZirProgram& program, size_t ip) = 0;
};

} // namespace backend
} // namespace zhar

#endif // ZHAR_VM_H

