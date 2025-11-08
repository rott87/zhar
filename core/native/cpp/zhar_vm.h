#ifndef ZHAR_VM_H
#define ZHAR_VM_H

#include "zhar_types.h"
#include "zhar_bytecode.h"
#include "zhar_object.h"
#include "zhar_memory.h"
#include <stack>
#include <vector>
#include <unordered_map>
#include <memory>
#include <chrono>

namespace zhar {

// Stack frame for function calls
struct Frame {
    std::shared_ptr<Code> code;
    size_t ip;                                              // instruction pointer
    std::vector<ZharValue> stack;                          // local stack
    std::unordered_map<std::string, ZharValue> locals;    // local variables
    std::unordered_map<std::string, ZharValue> globals;   // global variables
    std::string function_name;
    size_t current_line;
    
    Frame(std::shared_ptr<Code> code, 
          const std::unordered_map<std::string, ZharValue>& globals)
        : code(code), ip(0), globals(globals), current_line(1) {
        function_name = code->name();
    }
    
    // Stack operations
    void push(const ZharValue& value) {
        stack.push_back(value);
    }
    
    ZharValue pop() {
        if (stack.empty()) {
            throw ZharRuntimeError("Stack underflow");
        }
        ZharValue value = stack.back();
        stack.pop_back();
        return value;
    }
    
    ZharValue& top() {
        if (stack.empty()) {
            throw ZharRuntimeError("Stack is empty");
        }
        return stack.back();
    }
    
    const ZharValue& top() const {
        if (stack.empty()) {
            throw ZharRuntimeError("Stack is empty");
        }
        return stack.back();
    }
    
    size_t stack_size() const {
        return stack.size();
    }
    
    bool stack_empty() const {
        return stack.empty();
    }
};

// Virtual Machine
class ZharVM {
private:
    std::vector<Frame> call_stack_;
    std::unordered_map<std::string, ZharValue> builtins_;
    bool debug_mode_;
    bool trace_enabled_;
    size_t trace_counter_;
    
    // Memory management
    ZharAllocator& allocator_;
    std::chrono::steady_clock::time_point last_gc_time_;
    size_t gc_threshold_;
    size_t allocation_count_;
    bool auto_gc_enabled_;
    
    // Performance tracking
    struct PerfStats {
        size_t total_instructions{0};
        size_t gc_cycles{0};
        std::chrono::nanoseconds total_execution_time{0};
        std::chrono::nanoseconds gc_time{0};
        double avg_instruction_time() const {
            if (total_instructions == 0) return 0.0;
            return static_cast<double>(total_execution_time.count()) / total_instructions;
        }
    } perf_stats_;
    
    // Built-in functions
    void setup_builtins();
    
    // Instruction execution
    void execute_instruction(Frame& frame, const Instruction& instr);
    
    // Operations
    ZharValue binary_add(const ZharValue& a, const ZharValue& b);
    ZharValue binary_sub(const ZharValue& a, const ZharValue& b);
    ZharValue binary_mul(const ZharValue& a, const ZharValue& b);
    ZharValue binary_div(const ZharValue& a, const ZharValue& b);
    ZharValue binary_mod(const ZharValue& a, const ZharValue& b);
    ZharValue binary_pow(const ZharValue& a, const ZharValue& b);
    
    bool compare_values(const ZharValue& a, const ZharValue& b, CompareOp op);
    
    ZharValue get_subscript(const ZharValue& obj, const ZharValue& index);
    ZharValue slice_subscript(const ZharValue& obj, const ZharValue& start, 
                            const ZharValue& end, const ZharValue& step);
    
    // Variable management
    ZharValue load_name(Frame& frame, const std::string& name);
    void store_name(Frame& frame, const std::string& name, const ZharValue& value);
    
    // Function calls
    ZharValue call_function(const ZharValue& func, const std::vector<ZharValue>& args);
    
    // Built-in function implementations
    ZharValue builtin_print(const std::vector<ZharValue>& args);
    ZharValue builtin_len(const std::vector<ZharValue>& args);
    ZharValue builtin_str(const std::vector<ZharValue>& args);
    ZharValue builtin_int(const std::vector<ZharValue>& args);
    ZharValue builtin_float(const std::vector<ZharValue>& args);
    ZharValue builtin_bool(const std::vector<ZharValue>& args);
    ZharValue builtin_type(const std::vector<ZharValue>& args);
    
    // Math functions
    ZharValue builtin_abs(const std::vector<ZharValue>& args);
    ZharValue builtin_sqrt(const std::vector<ZharValue>& args);
    ZharValue builtin_sin(const std::vector<ZharValue>& args);
    ZharValue builtin_cos(const std::vector<ZharValue>& args);
    ZharValue builtin_tan(const std::vector<ZharValue>& args);
    ZharValue builtin_log(const std::vector<ZharValue>& args);
    ZharValue builtin_exp(const std::vector<ZharValue>& args);
    ZharValue builtin_pow(const std::vector<ZharValue>& args);
    
    // Utility functions
    ZharValue builtin_range(const std::vector<ZharValue>& args);
    ZharValue builtin_min(const std::vector<ZharValue>& args);
    ZharValue builtin_max(const std::vector<ZharValue>& args);
    ZharValue builtin_sum(const std::vector<ZharValue>& args);
    ZharValue builtin_round(const std::vector<ZharValue>& args);
    
    // Advanced string operations
    ZharValue builtin_split(const std::vector<ZharValue>& args);
    ZharValue builtin_join(const std::vector<ZharValue>& args);
    ZharValue builtin_replace(const std::vector<ZharValue>& args);
    ZharValue builtin_find(const std::vector<ZharValue>& args);
    ZharValue builtin_format(const std::vector<ZharValue>& args);
    ZharValue builtin_upper(const std::vector<ZharValue>& args);
    ZharValue builtin_lower(const std::vector<ZharValue>& args);
    ZharValue builtin_strip(const std::vector<ZharValue>& args);
    
    // Error handling
    void throw_error(const std::string& message, const std::string& type = "ZharRuntimeError");
    void add_stack_trace(ZharError& error);
    
    // Debug/trace utilities
    void trace(const std::string& message);
    
    // Memory management helpers
    void check_gc_needed();
    void force_gc();
    void update_allocation_stats();
    
public:
    ZharVM();
    ~ZharVM() = default;
    
    // Execution
    ZharValue run(std::shared_ptr<Code> code);
    ZharValue run_module(std::shared_ptr<Code> code);
    
    // Configuration
    void set_debug_mode(bool enabled) { debug_mode_ = enabled; }
    bool debug_mode() const { return debug_mode_; }
    
    void set_trace_enabled(bool enabled) { 
        trace_enabled_ = enabled; 
        if (enabled) trace_counter_ = 0;
    }
    bool trace_enabled() const { return trace_enabled_; }
    
    // Memory management
    void enable_auto_gc(bool enabled = true) { auto_gc_enabled_ = enabled; }
    void set_gc_threshold(size_t threshold) { gc_threshold_ = threshold; }
    void collect_garbage();
    void optimize_memory_pools();
    
    // Statistics
    PerfStats get_performance_stats() const { return perf_stats_; }
    ZharAllocator::AllocatorStats get_memory_stats() const { 
        return allocator_.get_stats(); 
    }
    void print_performance_report() const;
    void print_memory_report() const;
    void reset_stats();
    
    // Built-ins access
    const std::unordered_map<std::string, ZharValue>& builtins() const { return builtins_; }
    void add_builtin(const std::string& name, const ZharValue& value) {
        builtins_[name] = value;
    }
    
    // Stack inspection (for debugging)
    const std::vector<Frame>& call_stack() const { return call_stack_; }
    
    // Type checking utilities
    static void check_type(const ZharValue& value, ZharType expected, const std::string& operation = "");
    static void check_numeric(const ZharValue& value, const std::string& operation = "");
    static void check_not_null(const ZharValue& value, const std::string& operation = "");
};

// Utility functions for value operations
ZharValue create_zhar_list(const std::vector<ZharValue>& items);
ZharValue create_zhar_dict(const std::unordered_map<std::string, ZharValue>& items);
ZharValue create_native_function(const std::string& name, NativeFunction func);

} // namespace zhar

#endif // ZHAR_VM_H