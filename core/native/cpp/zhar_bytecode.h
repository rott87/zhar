#ifndef ZHAR_BYTECODE_H
#define ZHAR_BYTECODE_H

#include "zhar_types.h"
#include <vector>
#include <string>
#include <optional>
#include <algorithm>

namespace zhar {

// Bytecode instruction opcodes
enum class OpCode {
    LOAD_CONST,      // Load constant from constants table
    LOAD_NAME,       // Load variable by name
    STORE_NAME,      // Store variable by name
    
    // Binary operations
    BINARY_ADD,      // a + b
    BINARY_SUB,      // a - b
    BINARY_MUL,      // a * b
    BINARY_DIV,      // a / b
    BINARY_MOD,      // a % b
    BINARY_POW,      // a ** b
    
    // Comparison operations
    COMPARE_OP,      // Various comparison operations
    
    // Unary operations
    UNARY_NOT,       // logical not
    UNARY_MINUS,     // arithmetic negation
    
    // Control flow
    JUMP,            // Unconditional jump
    JUMP_IF_FALSE,   // Jump if top of stack is false
    JUMP_IF_TRUE,    // Jump if top of stack is true
    
    // Function operations
    MAKE_FUNCTION,   // Create function object
    CALL,            // Call function
    RETURN,          // Return from function
    
    // Collection operations
    BINARY_SUBSCR,   // obj[index]
    SLICE_SUBSCR,    // obj[start:end:step]
    BUILD_LIST,      // Build list from stack items
    BUILD_DICT,      // Build dict from stack items
    
    // Iterator operations
    GET_ITER,        // Get iterator from object
    FOR_ITER,        // Iterator step for for-loops
    
    // Stack operations
    DUP_TOP,         // Duplicate top of stack
    POP_TOP,         // Remove top of stack
    
    // I/O operations
    PRINT,           // Print value
    
    // No-op
    NOP              // No operation
};

// Comparison operation types
enum class CompareOp {
    EQ,    // ==
    NE,    // !=
    LT,    // <
    LE,    // <=
    GT,    // >
    GE     // >=
};

// Bytecode instruction
struct Instruction {
    OpCode op;
    std::optional<int32_t> arg;
    
    Instruction(OpCode op) : op(op) {}
    Instruction(OpCode op, int32_t arg) : op(op), arg(arg) {}
    
    bool has_arg() const { return arg.has_value(); }
    int32_t get_arg() const { return arg.value_or(0); }
};

// Code object containing bytecode and metadata
class Code {
private:
    std::vector<ZharValue> constants_;
    std::vector<std::string> names_;
    std::vector<Instruction> instructions_;
    std::vector<std::string> arg_names_;
    std::string name_;
    
public:
    Code(const std::string& name = "<module>") : name_(name) {}
    
    // Constants management
    size_t add_constant(const ZharValue& value) {
        constants_.push_back(value);
        return constants_.size() - 1;
    }
    
    const ZharValue& get_constant(size_t index) const {
        if (index >= constants_.size()) {
            throw ZharRuntimeError("Constant index out of range");
        }
        return constants_[index];
    }
    
    // Names management
    size_t add_name(const std::string& name) {
        auto it = std::find(names_.begin(), names_.end(), name);
        if (it != names_.end()) {
            return std::distance(names_.begin(), it);
        }
        names_.push_back(name);
        return names_.size() - 1;
    }
    
    const std::string& get_name(size_t index) const {
        if (index >= names_.size()) {
            throw ZharRuntimeError("Name index out of range");
        }
        return names_[index];
    }
    
    // Instructions management
    size_t emit(OpCode op) {
        instructions_.emplace_back(op);
        return instructions_.size() - 1;
    }
    
    size_t emit(OpCode op, int32_t arg) {
        instructions_.emplace_back(op, arg);
        return instructions_.size() - 1;
    }
    
    void patch(size_t position, int32_t arg) {
        if (position >= instructions_.size()) {
            throw ZharRuntimeError("Instruction position out of range");
        }
        instructions_[position].arg = arg;
    }
    
    // Accessors
    const std::vector<Instruction>& instructions() const { return instructions_; }
    const std::vector<ZharValue>& constants() const { return constants_; }
    const std::vector<std::string>& names() const { return names_; }
    const std::vector<std::string>& arg_names() const { return arg_names_; }
    const std::string& name() const { return name_; }
    
    void set_arg_names(const std::vector<std::string>& arg_names) {
        arg_names_ = arg_names;
    }
    
    void set_name(const std::string& name) {
        name_ = name;
    }
    
    size_t size() const { return instructions_.size(); }
    bool empty() const { return instructions_.empty(); }
    
    // Debug utilities
    std::string disassemble() const;
    void print_disassembly() const;
};

// Utility functions
std::string opcode_name(OpCode op);
std::string compare_op_name(CompareOp op);
CompareOp string_to_compare_op(const std::string& op_str);

} // namespace zhar

#endif // ZHAR_BYTECODE_H